local geography = ug_require "/gui/slm_geography.lua"
local naming = ug_require "/gui/slm_naming.tl"
local logger = ug_require "/gui/slm_log.lua"
local report, read = logger.report, logger.read
local INDUSTRIAL_SHARE = 0.75

local M = {}

local function tr(key)
	if _ then
		local v = read("Station translation", _, key)
		if type(v) == "string" and v ~= "" then return v end
	end
	return key
end

local function industryName(station)
	local id = station.industryKey
	local key = "ind_" .. id
	local short = tr(key)
	if short ~= key then
		station.hasModLabel = true
		return short
	end
	local vkey = "INDUSTRIES_" .. id:upper() .. "_NAME"
	local full = tr(vkey)
	if full ~= vkey then return full end
	return nil
end

local function comp(e, ct)
	return read("Station component", api.engine.getComponent, e, ct)
end

local function valid(e)
	if not e or e == -1 then return false end
	return read("Entity existence", api.engine.entityExists, e)
end

local function singleOutput(_, industries)
	local product
	for _, id in ipairs(industries) do
		local industry = api.engine.getComponent(id, api.type.ComponentType.INDUSTRY)
		if not industry or not valid(industry.stockList) then return nil end
		local outputs = api.engine.util.stock.getInputsOutputsFromRules(industry.stockList)[2]
		if not outputs or #outputs == 0 then return nil end
		for _, cargo in ipairs(outputs) do
			if product and product ~= cargo then return nil end
			product = cargo
		end
	end
	return product
end

local function constructionFor(st, constructions)
	return (constructions and constructions[st])
		or read("Station construction", api.engine.system.streetConnectorSystem.getConstructionEntityForStation, st)
end

local function stationSource(info, st)
	local industries = info.industries
	if st ~= info.members[1] then
		local con = constructionFor(st, info.constructions)
		local construction = valid(con) and comp(con, api.type.ComponentType.CONSTRUCTION)
		industries = construction and construction.industries
	end
	if not industries or #industries == 0 then return {} end
	local station = comp(st, api.type.ComponentType.STATION)
	if not station or not station.terminals or #station.terminals == 0 then return {} end
	return {
		terminals = #station.terminals,
		product = read("Industry outputs", singleOutput, st, industries),
	}
end

function M.confirmsCargo(info, stop, cargo)
	if not info or not info.hasModLabel or not info.members then return false end
	info.sources = info.sources or {}
	local function matches(station, terminal)
		if station < 0 or station >= #info.members then return false end
		local st = info.members[station + 1]
		local source = info.sources[st]
		if not source then
			source = stationSource(info, st)
			info.sources[st] = source
		end
		return source.product == cargo and terminal >= -1 and terminal < source.terminals
	end
	local station, terminal = stop.station or -1, stop.terminal or -1
	if station == -1 then
		for i = 0, #info.members - 1 do
			if not matches(i, terminal) then return false end
		end
	elseif not matches(station, terminal) then
		return false
	end
	for _, alt in ipairs(stop.alternativeTerminals or {}) do
		if not matches(alt.station, alt.terminal) then return false end
	end
	return true
end

local function carriers(sg)
	local set = {}
	local r = read("Station carriers", api.engine.system.stationGroupSystem.getCarriers, sg, -1, -1)
	if r and r[1] then
		for _, c in ipairs(r[1]) do set[c] = true end
	end
	return set
end

local function districtCenter(town, landUse)
	return read("District center", api.engine.util.town.getTownDistrictCenter, town, api.type["enum"].LandUseType[landUse])
end

local function classify(sg, st, con, station2town, towns)
	local info = { sg = sg }
	local construction = valid(con) and comp(con, api.type.ComponentType.CONSTRUCTION)
	local file = construction and construction.fileName and tostring(construction.fileName)
	info.industryKey = file and file:match("^::/industries/([%w_]+)/") or nil
	info.industry = info.industryKey
	if construction and construction.industries and #construction.industries > 0 then
		info.industries = construction.industries
		info.industry = info.industryKey or file or tostring(con)
	end

	local town
	if info.industry then
		town = read("Closest town", api.engine.system.streetConnectorSystem.getConstructionClosestTown, con)
	end
	if not valid(town) then town = station2town[st] end
	if not valid(town) and valid(con) then
		town = read("Closest town", api.engine.system.streetConnectorSystem.getConstructionClosestTown, con)
	end
	if valid(town) then info.town = town end
	if not towns then return info end
	if info.town and not towns[town] then towns[town] = { name = api.engine.util.getEntityName(town) } end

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
	table.sort(stations, function(a, b) return a.sg < b.sg end)
	local radius = townRadius(stations, center)
	local mainRail = closestStation(stations, center, "rail")
	local mainTerminal = closestStation(stations, center, "terminal")
	local labels = {}
	for _, station in ipairs(stations) do
		local name = naming.customStopName(api.engine.util.getEntityName(station.sg), data.name)
		if name then
			station.label = name
			labels[name] = (labels[name] or 0) + 1
		end
	end

	local function place(station)
		if station.kind == "industry" then
			local name = station.industryKey and industryName(station) or station.fallback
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

local function classifyGroup(sg, station2town, constructions, towns)
	local group = comp(sg, api.type.ComponentType.STATION_GROUP)
	local st = group and group.stations and group.stations[1]
	if not valid(st) then return {} end
	local con = constructionFor(st, constructions)
	local info = classify(sg, st, con, station2town, towns)
	if info.industries or #group.stations > 1 then
		info.members, info.constructions = group.stations, constructions
	end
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
