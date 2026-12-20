-- Compute station labels for line names without renaming stations in the game.
--
-- Place, by priority:
--   industry stop           -> short industry name, e.g. Coal Mine
--   distinct station name   -> keep the name without its town prefix
--   airport / port          -> Airport / Port
--   nearest rail station    -> Railway Station (others: by location)
--   nearest bus terminal    -> Bus Station (others: by location)
--   near the town center    -> Center
--   near the industrial zone-> Industrial Zone
--   otherwise               -> one of eight directions from the center
--   same place twice        -> numbered by entity id: North, North 2
-- Industry stops belong to the closest town (like vanilla names do), other stations
-- to their own town.

local geography = ug_require "/gui/slm_geography.lua"
local naming = ug_require "/gui/slm_naming.tl"
local report = ug_require("/gui/slm_log.lua").report
local INDUSTRIAL_SHARE = 0.75  -- industrial zone radius relative to the center radius

local M = {}

local function tr(key)
	if _ then
		local ok, v = pcall(_, key)
		if ok and type(v) == "string" and v ~= "" then return v end
	end
	return key
end

-- Industries that produce exactly one cargo: the cargo is obvious from the name.
local SINGLE_OUTPUT = {
	coal_mine = true, iron_ore_mine = true, quarry = true, sand_pit = true,
	sand_excavator = true, clay_pit = true, forest = true, oil_well = true,
	oil_platform = true, fishing_grounds = true,
}

function M.isSingleOutputIndustry(id)
	return id ~= nil and SINGLE_OUTPUT[id] == true
end

-- Short name from strings.json ("ind_coal_mine"), else the game's own full name.
local function industryName(id)
	local key = "ind_" .. id
	local short = tr(key)
	if short ~= key then return short end
	local vkey = "INDUSTRIES_" .. id:upper() .. "_NAME"
	local full = tr(vkey)
	if full ~= vkey then return full end
	return nil
end

local function comp(e, ct)
	local ok, c = pcall(api.engine.getComponent, e, ct)
	if ok then return c end
	return nil
end

local function valid(e)
	if not e or e == -1 then return false end
	local ok, exists = pcall(api.engine.entityExists, e)
	return ok and exists
end

local function constructionFile(con)
	if not valid(con) then return nil end
	local c = comp(con, api.type.ComponentType.CONSTRUCTION)
	return c and c.fileName and tostring(c.fileName) or nil
end

local function carriers(sg)
	local set = {}
	local ok, r = pcall(api.engine.system.stationGroupSystem.getCarriers, sg, -1, -1)
	if ok and r and r[1] then
		for _, c in ipairs(r[1]) do set[c] = true end
	end
	return set
end

local function districtCenter(town, landUse)
	local ok, v = pcall(api.engine.util.town.getTownDistrictCenter, town, api.type["enum"].LandUseType[landUse])
	if ok and v then return v end
	return nil
end

-- What a station group is, before the town-wide decisions (main station, numbering).
local function classify(sg, st, con, station2town, towns)
	local info = { sg = sg }
	local file = constructionFile(con)
	info.industry = file and file:match("^::/industries/([%w_]+)/") or nil

	local town
	if info.industry then
		local ok, t = pcall(api.engine.system.streetConnectorSystem.getConstructionClosestTown, con)
		if ok then town = t end
	end
	if not valid(town) then town = station2town[st] end
	if not valid(town) and valid(con) then
		local ok, t = pcall(api.engine.system.streetConnectorSystem.getConstructionClosestTown, con)
		if ok then town = t end
	end
	if valid(town) then info.town = town end
	if not towns then return info end
	if info.town and not towns[town] then towns[town] = { name = api.engine.util.getEntityName(town) } end

	-- Unknown (modded) industry: keep its current name without the "Town — " prefix.
	if info.industry then
		local cur = api.engine.util.getEntityName(sg)
		local townName = info.town and towns[town].name
		if cur and townName then
			local prefix = townName .. " — "
			if cur:sub(1, #prefix) == prefix then cur = cur:sub(#prefix + 1) end
		end
		info.fallback = (cur and cur ~= "") and cur or nil
	end

	local E = api.type["enum"].Carrier
	local cs = carriers(sg)
	if info.industry then
		info.kind = "industry"
	elseif cs[E.AIR] then
		info.kind = "air"
	elseif cs[E.WATER] then
		info.kind = "water"
	elseif file and file:find("/stations/rail/", 1, true) then
		info.kind = "rail"
	elseif file and file:find("modular_terminal", 1, true) then
		info.kind = "terminal"
	else
		info.kind = "stop"
	end
	info.x, info.y = geography.position(sg)
	info.positionChecked = true
	return info
end

local function distanceSquared(station, center)
	return (station.x - center.x) ^ 2 + (station.y - center.y) ^ 2
end

local function townRadius(stations, center)
	if not center then return nil end
	local farthest = 0
	for _, station in ipairs(stations) do
		if station.kind ~= "industry" and station.x then
			farthest = math.max(farthest, distanceSquared(station, center))
		end
	end
	return geography.centerRadius(math.sqrt(farthest))
end

local function closestStation(stations, center, kind)
	local best, bestDistance = nil, math.huge
	for _, station in ipairs(stations) do
		if station.kind == kind then
			local distance = center and station.x and distanceSquared(station, center) or math.huge
			if not best or distance < bestDistance then best, bestDistance = station, distance end
		end
	end
	return best
end

local function numberPlaces(list)
	-- Reserve existing labels such as "North 2" before numbering duplicates.
	local count = {}
	for _, s in ipairs(list) do
		if s.place then count[s.place] = 0 end
	end
	for _, s in ipairs(list) do
		local base = s.place
		if base then
			local n = count[base] + 1
			if n > 1 then
				while count[base .. " " .. n] do n = n + 1 end
				s.place = base .. " " .. n
			end
			count[base] = n
		end
	end
end

local function decideTown(town, stations, data)
	local center = districtCenter(town, "COMMERCIAL")
	if center then data.x, data.y = center.x, center.y end
	local industrial = districtCenter(town, "INDUSTRIAL")
	-- Entity order breaks distance ties and keeps duplicate numbers stable.
	table.sort(stations, function(a, b) return a.sg < b.sg end)
	local radius = townRadius(stations, center)
	local mainRail = closestStation(stations, center, "rail")
	local mainTerminal = closestStation(stations, center, "terminal")
	local labels = {}
	for _, station in ipairs(stations) do
		local name = naming.cleanName(api.engine.util.getEntityName(station.sg), data.name)
		if name and name ~= data.name and not name:match("^Bus Stop %d+$") and not name:match("^Stop %d+$")
			and not name:match("^Station %d+$") and not name:match("^%d+$") then
			station.label = name
			labels[name] = (labels[name] or 0) + 1
		end
	end

	local function place(station)
		if station.kind == "industry" then
			local name = industryName(station.industry) or station.fallback
			if name then return name end
		end
		if station.label and labels[station.label] == 1 then return station.label end
		if station.kind == "air" then return tr("Airport") end
		if station.kind == "water" then return tr("Port") end
		if station == mainRail then return tr("RailStation") end
		if station == mainTerminal then return tr("BusStation") end
		if not station.x or not center then return nil end
		if station.kind == "rail" then
			return tr(geography.direction(station.x - center.x, station.y - center.y)) .. " " .. tr("MainStation")
		end
		if math.sqrt(distanceSquared(station, center)) < radius then return tr("Center") end
		if industrial and math.sqrt(distanceSquared(station, industrial)) < radius * INDUSTRIAL_SHARE then
			return tr("IndustrialZone")
		end
		return tr(geography.direction(station.x - center.x, station.y - center.y))
	end

	for _, station in ipairs(stations) do station.place = place(station) end
	numberPlaces(stations)
end

-- Use the same representative station regardless of construction map order.
local function classifyGroup(sg, station2town, constructions, towns)
	local group = comp(sg, api.type.ComponentType.STATION_GROUP)
	local st = group and group.stations and group.stations[1]
	if not valid(st) then return {} end
	local con = constructions and constructions[st]
	if not con then
		local ok, entity = pcall(api.engine.system.streetConnectorSystem.getConstructionEntityForStation, st)
		if ok then con = entity end
	end
	local info = classify(sg, st, con, station2town, towns)
	if not info.town then
		for i = 2, #group.stations do
			local other = group.stations[i]
			if valid(station2town[other]) then
				info.town = station2town[other]
				if towns and not towns[info.town] then
					towns[info.town] = {name = api.engine.util.getEntityName(info.town)}
				end
				break
			end
		end
	end
	return info
end

function M.groupTown(sg, station2town)
	return classifyGroup(sg, station2town, nil)
end

-- Groups absent from this map use the same on-demand lookup as grouping.
function M.build(s2t, towns)
	local byGroup, byTown = {}, {}
	local okA, s2c = pcall(api.engine.system.streetConnectorSystem.getStation2ConstructionMap)
	report("Station construction map", okA and s2c ~= nil, s2c or "missing construction map")
	if not okA or not s2c then return byGroup end
	local groupFailure, townFailure
	for st in pairs(s2c) do
		local ok, sg = pcall(api.engine.system.stationGroupSystem.getStationGroup, st)
		if not ok then
			groupFailure = groupFailure or "station " .. tostring(st) .. ": " .. tostring(sg)
		elseif valid(sg) and not byGroup[sg] then
			local okC, info = pcall(classifyGroup, sg, s2t, s2c, towns)
			if not okC then
				groupFailure = groupFailure or "group " .. tostring(sg) .. ": " .. tostring(info)
			elseif info then
				byGroup[sg] = info
				if info.town then
					byTown[info.town] = byTown[info.town] or {}
					table.insert(byTown[info.town], info)
				end
			end
		end
	end
	if next(s2c) then report("Station groups", groupFailure == nil, groupFailure) end
	for town, list in pairs(byTown) do
		local ok, err = pcall(decideTown, town, list, towns[town])
		if not ok then townFailure = townFailure or "town " .. tostring(town) .. ": " .. tostring(err) end
	end
	if next(byTown) then report("Town labels", townFailure == nil, townFailure) end
	return byGroup
end

return M
