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
local MAX_LINE_CHARS = 45

local function townJunction(sep : string) : string
	if sep ~= "·" then return " " .. sep .. " " end
	return SEP
end

local function routeJunction(sep : string) : string
	if sep ~= "·" then return " " .. sep .. " " end
	return ": "
end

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

local QUOTES = { "«", "»", "“", "”", "„", "\"" }
local STATION_PREFIXES = { "Станция ", "станция ", "Station ", "station " }
local NUMBERED_STOPS : {string : boolean} = {
	["Bus Stop"] = true, Stop = true, Station = true, ["Road Stop"] = true, ["Road Station"] = true,
	["Автобусная остановка"] = true, ["Остановка"] = true, ["Станция"] = true, ["Дорожная остановка"] = true,
}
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

local function splitFirst(s : string) : (string, string)
	local bestA, bestB : integer, integer = nil, nil
	for __, sep in ipairs(SEPARATORS) do
		local a, b = s:find(sep, 1, true)
		if a and (not bestA or a < bestA) then bestA, bestB = a, b end
	end
	if not bestA then return nil, nil end
	return s:sub(1, bestA - 1), s:sub(bestB + 1)
end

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

local function customStopName(raw : string, town : string) : string
	local name = cleanName(raw, town)
	if not name or name == town or name:match("^%d+$") then return nil end
	local numbered = name:match("^(.+) #%d+$") or name:match("^(.+) №%d+$")
	local base = numbered or name:match("^(.+) %d+$")
	if base and NUMBERED_STOPS[base] then return nil end
	if town and (numbered == town or (numbered or name) == town .. " Station") then return nil end
	if name:match("^#%d+$") or name:match("^№%d+$") then return nil end
	return name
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

local function withVia(name : string, via : string, suffix : string) : string
	local candidate = name .. " " .. _("via") .. " " .. via
	if utf8Len(candidate .. (suffix or "")) <= MAX_LINE_CHARS then return candidate end
	return nil
end

local LANDMARK_ORDER = {"RailStation", "Airport", "BusStation", "Port", "Center", "IndustrialZone"}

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

local function landmarks(stops : {Stop}, base : string, priority : {string : integer}, intercity : boolean) : {string : integer}
	local ranks : {string : integer} = {}
	for i = 2, #stops - 1 do
		local label = stationLabel(stops[i])
		if intercity then label = stops[i].town end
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

local function localEnds(first : Stop, last : Stop, industry : Stop) : (string, boolean)
	local a, b = stationLabel(first), stationLabel(last)
	if not a or not b or a == b then
		local da, db = directionEnds(first, last)
		if da and db and da ~= db then return pair(da, db), false end
	end
	local shown = industry ~= nil and a ~= b and
		((first == industry and a == first.name) or (last == industry and b == last.name))
	return pair(a, b), shown
end

local function intercityRoute(first : Stop, last : Stop, order : {Stop}, counts : {Engine.Entity : integer}) : (string, string)
	local origin = first.town and first or order[1]
	local destination = last
	if not last.town or last.townEntity == origin.townEntity then
		destination = busiestTown(order, counts, origin.townEntity, nil)
	end
	local via = busiestTown(order, counts, origin.townEntity, destination.townEntity)
	return origin.town .. DASH .. destination.town, via and via.town or nil
end

local function turnaround(stops : {Stop}, intercity : boolean) : (Stop, Stop)
	local n = #stops
	if stops[1].sg == stops[n].sg then n = n - 1 end
	if n < 2 or n % 2 ~= 0 then return nil, nil end
	local half = n // 2
	for start = 1, half do
		local a, b = stops[start], stops[start + half]
		local symmetric = a.sg ~= b.sg and (not intercity or
			(a.townEntity ~= nil and b.townEntity ~= nil and a.townEntity ~= b.townEntity))
		if symmetric then
			for offset = 1, half - 1 do
				if stops[start + offset].sg ~= stops[(start - offset - 1) % n + 1].sg then
					symmetric = false
					break
				end
			end
		end
		if symmetric then
			if start > 1 and (intercity and a.town or a.name or "") > (intercity and b.town or b.name or "") then
				return b, a
			end
			return a, b
		end
	end
	return nil, nil
end

local function cargoSuffix(cargo : string) : string
	return cargo and (" (" .. cargo .. ")") or ""
end

local function formatRoute(group : string, vehicle : string, route : string, via : string, sep : string, industryShown : boolean) : (string, string, string, boolean)
	local head = group and (group .. townJunction(sep) .. vehicle) or vehicle
	return head, route and (routeJunction(sep) .. route) or "", via, industryShown
end

local function freightEnd(stop : Stop, intercity : boolean) : string
	if intercity and not stop.industry and stop.town then return stop.town end
	return stationLabel(stop) or stop.town
end

local function freightRoute(first : Stop, last : Stop, source : integer, intercity : boolean) : (string, boolean)
	if source == 2 then first, last = last, first end
	local from, to = freightEnd(first, intercity), freightEnd(last, intercity)
	if not from or not to or from == to then return nil, false end
	return from .. " → " .. to, from == first.name
end

local function loopLabel(stops : {Stop}, originTown : string) : string
	if #stops < 3 then return nil end
	local direction = geography.loopDirection(stops)
	if not direction and stops[1].sg ~= stops[#stops].sg then return nil end
	local loop = _("Loop")
	if direction then loop = loop .. " " .. direction end
	if originTown then return originTown .. " (" .. loop .. ")" end
	for __, key in ipairs(LANDMARK_ORDER) do
		local label = _(key)
		for _, stop in ipairs(stops) do
			if stop.name == label then return label .. " " .. loop end
		end
	end
	return loop
end

local function baseName(vehicle : string, stops : {Stop}, order : {Stop}, counts : {Engine.Entity : integer}, source : integer, sep : string, industry : Stop) : (string, string, string, boolean)
	local first, last = stops[1], stops[#stops]
	local intercity = #order >= 2
	local group = intercity and _("Intercity") or (order[1] and order[1].town)
	if source then
		local route, sourceShown = freightRoute(first, last, source, intercity)
		if route then return formatRoute(group, vehicle, route, nil, sep, industry ~= nil and sourceShown) end
	end

	local origin, turn = turnaround(stops, intercity)
	if turn then
		first, last = origin, turn
	else
		local loop = loopLabel(stops, intercity and order[1].town or nil)
		if loop then return formatRoute(group or stationLabel(first), vehicle, loop, nil, sep, false) end
	end
	if intercity then
		local route, via = intercityRoute(first, last, order, counts)
		return formatRoute(group, vehicle, route, via, sep, false)
	end
	if group then
		local route, shown = localEnds(first, last, industry)
		return formatRoute(group, vehicle, route, nil, sep, shown)
	end
	local place, other = stationLabel(first), last.town or stationLabel(last)
	local head = place and (place .. townJunction(sep) .. vehicle) or vehicle
	local shown = last == industry and other ~= place and other == last.name
	return head, other and other ~= place and (DASH .. other) or "", nil, shown
end

return {
	cleanName = cleanName, customStopName = customStopName, baseName = baseName, withVia = withVia, cargoSuffix = cargoSuffix,
	landmarkPriority = landmarkPriority, landmarks = landmarks, languageKey = languageKey,
}
