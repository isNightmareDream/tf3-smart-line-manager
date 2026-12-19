--   Gukovo · Bus: Center — North        line inside one town
--   Gukovo · Bus: Loop                  circular line
--   Intercity · Train: Gukovo — Chekalin via Orel  line between towns
--   Gukovo · Truck: Mine — Plant (Coal) freight (cargo in parentheses)

local record TownData
	name : string
	x : number
	y : number
	missingCenter : boolean
end

local record Stop
	sg : Engine.Entity
	townData : TownData
	positionChecked : boolean
	name : string
	town : string
	townEntity : Engine.Entity
	industry : string
	x : number
	y : number
end

local record Geography
	stopPosition : function(Stop) : (number, number)
	centerRadius : function(number) : number
	direction : function(number, number) : string
	loopDirection : function({Stop}) : string
end
local geography = ug_require "/gui/slm_geography.lua" as Geography

local DASH = " — "
local SEP = " · "
-- What the line list and the auto-rename dialog show without cutting (from screenshots).
local MAX_LINE_CHARS = 45

-- A non-default separator replaces both name junctions; "·" keeps the classic look.
local function townJunction(sep : string) : string
	if sep ~= "·" then return " " .. sep .. " " end
	return SEP
end

local function routeJunction(sep : string) : string
	if sep ~= "·" then return " " .. sep .. " " end
	return ": "
end

-- Number of characters (not bytes) in a UTF-8 string.
local function utf8Len(s : string) : integer
	local n = 0
	for i = 1, #s do
		local b = s:byte(i)
		if b < 0x80 or b >= 0xC0 then n = n + 1 end
	end
	return n
end

local function trim(s : string) : string
	s = s:gsub("^%s+", "")
	s = s:gsub("%s+$", "")
	return s
end

-- Lua patterns work on bytes, so non-ASCII text («, —, Cyrillic) must never go into
-- a character class: "[«»]" would delete single bytes shared with Cyrillic letters.
-- All matching below is done with plain substring search instead.
local QUOTES = { "«", "»", "“", "”", "„", "\"" }
local STATION_PREFIXES = { "Станция ", "станция ", "Station ", "station " }
-- Only dashes with spaces around: "Town — Place", but not "Zheleznogorsk-Ilimsky".
local SEPARATORS = { " — ", " – ", " - " }

local function removeAll(s : string, sub : string) : string
	local parts : {string} = {}
	local i = 1
	while true do
		local a, b = s:find(sub, i, true)
		if not a then break end
		parts[#parts + 1] = s:sub(i, a - 1)
		i = b + 1
	end
	parts[#parts + 1] = s:sub(i)
	return table.concat(parts)
end

local function startsWith(s : string, prefix : string) : boolean
	return s:sub(1, #prefix) == prefix
end

-- Splits "Town — Place" at the first separator; nil when there is none.
local function splitFirst(s : string) : (string, string)
	local bestA, bestB : integer, integer = nil, nil
	for __, sep in ipairs(SEPARATORS) do
		local a, b = s:find(sep, 1, true)
		if a and (not bestA or a < bestA) then bestA, bestB = a, b end
	end
	if not bestA then return nil, nil end
	return s:sub(1, bestA - 1), s:sub(bestB + 1)
end

-- "Station «York» — East" -> "East"; "Station «York»" -> "York".
local function cleanName(s : string, town : string) : string
	if not s then return nil end
	for __, q in ipairs(QUOTES) do s = removeAll(s, q) end
	s = trim(s)
	for __, p in ipairs(STATION_PREFIXES) do
		if startsWith(s, p) then
			s = trim(s:sub(#p + 1))
			break
		end
	end
	if town then
		local prefix, rest = splitFirst(s)
		if prefix and rest and trim(prefix) == town then s = rest end
	end
	s = trim(s)
	if s == "" then return nil end
	return s
end

local function directionName(dx : number, dy : number, radius : number) : string
	if math.sqrt(dx * dx + dy * dy) < radius then return _("Center") end
	return _(geography.direction(dx, dy))
end

local function directionEnds(first : Stop, last : Stop) : (string, string)
	if not first.townEntity then return nil, nil end
	local center = first.townData
	if not center.x then
		local point = api.engine.util.town.getTownDistrictCenter(first.townEntity, api.type["enum"].LandUseType.COMMERCIAL)
		if not point then
			center.missingCenter = true
			return nil, nil
		end
		center.x, center.y = point.x, point.y
	end
	local fx, fy = geography.stopPosition(first)
	local lx, ly = geography.stopPosition(last)
	if not fx or not lx then return nil, nil end
	local fdx, fdy, ldx, ldy = fx - center.x, fy - center.y, lx - center.x, ly - center.y
	local far = math.max(math.sqrt(fdx * fdx + fdy * fdy), math.sqrt(ldx * ldx + ldy * ldy))
	local radius = geography.centerRadius(far)
	return directionName(fdx, fdy, radius), directionName(ldx, ldy, radius)
end

local function stationLabel(stop : Stop) : string
	if stop.name and stop.town and stop.name == stop.town then return _("MainStation") end
	return stop.name
end

local function withVia(name : string, via : string) : string
	local candidate = name .. " " .. _("via") .. " " .. via
	if utf8Len(candidate) <= MAX_LINE_CHARS then return candidate end
	return nil
end

local LANDMARK_ORDER = {"RailStation", "Airport", "BusStation", "Port", "Center", "IndustrialZone"}

-- A language switch can change route text even when vehicle codes stay Latin.
local function languageKey() : string
	local labels = {_("MainStation"), _("via"), _("Loop"), _("Intercity"),
		_("East"), _("West"), _("North"), _("South"),
		_("Northeast"), _("Northwest"), _("Southeast"), _("Southwest")}
	for __, key in ipairs(LANDMARK_ORDER) do labels[#labels + 1] = _(key) end
	return table.concat(labels, "\0")
end

local function landmarkPriority() : {string : integer}
	local priority : {string : integer} = {}
	for i, key in ipairs(LANDMARK_ORDER) do
		priority[_(key)] = i
	end
	return priority
end

local function landmarks(stops : {Stop}, base : string, priority : {string : integer}) : {string : integer}
	local ranks : {string : integer} = {}
	for i = 2, #stops - 1 do
		local label = stationLabel(stops[i])
		if label and not ranks[label] and not base:find(label, 1, true) then
			local priorityClass = priority[label] or (#LANDMARK_ORDER + 1)
			ranks[label] = priorityClass * #stops + i
		end
	end
	return ranks
end

local function pair(a : string, b : string) : string
	if a and b and a ~= b then return a .. DASH .. b end
	return a or b
end

local function busiestTown(order : {Stop}, counts : {Engine.Entity : integer}, skipA : Engine.Entity, skipB : Engine.Entity) : Stop
	local best : Stop = nil
	for __, stop in ipairs(order) do
		local id = stop.townEntity
		if id ~= skipA and id ~= skipB and (not best or counts[id] > counts[best.townEntity]) then best = stop end
	end
	return best
end

-- Ends of a line that stays inside one town: station names, or directions
-- from the town center when the station names do not tell them apart.
local function localEnds(first : Stop, last : Stop) : string
	local a, b = stationLabel(first), stationLabel(last)
	if not a or not b or a == b then
		local da, db = directionEnds(first, last)
		if da and db and da ~= db then return pair(da, db) end
	end
	return pair(a, b)
end

local function intercityRoute(last : Stop, order : {Stop}, counts : {Engine.Entity : integer}) : (string, string)
	-- Unassigned stops may precede the first known town.
	local origin = order[1]
	local destination = last
	if not last.town or last.townEntity == origin.townEntity then
		destination = busiestTown(order, counts, origin.townEntity, nil)
	end
	local via = busiestTown(order, counts, origin.townEntity, destination.townEntity)
	return origin.town .. DASH .. destination.town, via and via.town or nil
end

-- Recognize a return journey even if the final visit to the origin is
-- implicit. A-B-C-B and A-B-C-B-A both turn around at C.
local function turnaround(stops : {Stop}, intercity : boolean) : Stop
	local n = #stops
	if stops[1].sg == stops[n].sg then n = n - 1 end
	if n < 2 or n % 2 ~= 0 or (intercity and not stops[1].townEntity) then return nil end
	for i = 2, n // 2 do
		local a, b = stops[i], stops[n + 2 - i]
		if a.sg ~= b.sg and (not intercity or not a.townEntity or a.townEntity ~= b.townEntity) then return nil end
	end
	local middle = stops[n // 2 + 1]
	if not intercity and middle.sg ~= stops[1].sg then return middle end
	if middle.townEntity and middle.townEntity ~= stops[1].townEntity then return middle end
	return nil
end

local function cargoSuffix(cargo : string) : string
	return cargo and (" (" .. cargo .. ")") or ""
end

-- Keep both ends readable even when the town or vehicle prefix has to go.
local function formatRoute(group : string, vehicle : string, route : string, via : string, cargo : string, sep : string) : string
	local head = group and (group .. townJunction(sep) .. vehicle) or vehicle
	local suffix = cargoSuffix(cargo)
	if not route then return head .. suffix end
	local name = head .. routeJunction(sep) .. route
	if via then
		local detail = withVia(name, via)
		if detail and utf8Len(detail .. suffix) <= MAX_LINE_CHARS then return detail .. suffix end
	end
	if utf8Len(name .. suffix) <= MAX_LINE_CHARS then return name .. suffix end
	local compact = vehicle .. routeJunction(sep) .. route .. suffix
	if utf8Len(compact) <= MAX_LINE_CHARS then return compact end
	return route .. suffix
end

local function freightEnd(stop : Stop, intercity : boolean) : string
	if intercity and not stop.industry and stop.town then return stop.town end
	return stationLabel(stop) or stop.town
end

local function freightRoute(first : Stop, last : Stop, source : integer, intercity : boolean) : string
	if source == 2 then first, last = last, first end
	local from, to = freightEnd(first, intercity), freightEnd(last, intercity)
	if not from or not to or from == to then return nil end
	return from .. " → " .. to
end

local function loopLabel(stops : {Stop}, originTown : string) : string
	if #stops < 3 then return nil end
	local direction = geography.loopDirection(stops)
	if not direction and stops[1].sg ~= stops[#stops].sg then return nil end
	local loop = _("Loop")
	if direction then loop = loop .. " " .. direction end
	if originTown then return originTown .. " (" .. loop .. ")" end
	return loop
end

local function baseName(vehicle : string, stops : {Stop}, order : {Stop}, counts : {Engine.Entity : integer}, cargo : string, source : integer, sep : string) : string
	local first, last = stops[1], stops[#stops]
	local intercity = #order >= 2
	local group = intercity and _("Intercity") or first.town
	if source then
		local route = freightRoute(first, last, source, intercity)
		if route then return formatRoute(group, vehicle, route, nil, cargo, sep) end
	end

	local turn = turnaround(stops, intercity)
	if turn then
		last = turn
	else
		local loop = loopLabel(stops, intercity and order[1].town or nil)
		if loop then return formatRoute(group or stationLabel(first), vehicle, loop, nil, cargo, sep) end
	end
	if intercity then
		local route, via = intercityRoute(last, order, counts)
		return formatRoute(group, vehicle, route, via, cargo, sep)
	end
	if group then
		return formatRoute(group, vehicle, localEnds(first, last), nil, cargo, sep)
	end
	local origin, other = stationLabel(first), last.town or stationLabel(last)
	local head = origin and (origin .. townJunction(sep) .. vehicle) or vehicle
	if other and other ~= origin then head = head .. DASH .. other end
	return head .. cargoSuffix(cargo)
end

return {
	cleanName = cleanName, baseName = baseName, withVia = withVia,
	landmarkPriority = landmarkPriority, landmarks = landmarks, languageKey = languageKey,
}
