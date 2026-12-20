-- Classify a route using a station index shared by one network snapshot.
local record Options
	names : boolean
	cargo : boolean
	separator : string
	codes : boolean
end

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

local record LineInfo
	pax : boolean
	intercity : boolean
	carrier : Carrier
	town : Engine.Entity
	vehicle : string
	townName : string
	head : string
	tail : string
	via : string
	route : {Stop}
	label : string
	source : integer
	cargo : string
end

local record Naming
	cleanName : function(string, string) : string
	baseName : function(string, {Stop}, {Stop}, {Engine.Entity : integer}, integer, string) : (string, string, string)
end
local naming = ug_require "/gui/slm_naming.tl" as Naming

local record StationInfo
	town : Engine.Entity
	positionChecked : boolean
	place : string
	industry : string
	x : number
	y : number
end

local record Stations
	groupTown : function(Engine.Entity, {Engine.Entity : Engine.Entity}) : StationInfo
	build : function({Engine.Entity : Engine.Entity}, {Engine.Entity : TownData}) : {Engine.Entity : StationInfo}
	isSingleOutputIndustry : function(string) : boolean
end

-- If the module fails to load, fall back to naming lines from the current station names.
local stations : Stations = nil
local record Logger
	report : function(string, boolean, any)
end
local logger = ug_require "/gui/slm_log.lua" as Logger
local stationsOk, stationsMod = pcall(ug_require, "/gui/slm_stations.lua")
logger.report("Station module", stationsOk, stationsMod)
if stationsOk then
	stations = stationsMod as Stations
end

local record StationIndex
	options : Options
	passengerSlot : integer
	byGroup : {Engine.Entity : StationInfo}
	stops : {Engine.Entity : Stop}
	towns : {Engine.Entity : TownData}
	byStation : {Engine.Entity : Engine.Entity}
	fleets : {Engine.Entity : {Engine.Entity}}
	modelKinds : {integer : string}
end

-- Short vehicle codes are language-independent and always Latin.
local VEHICLE_CODES : {string : string} = {
	Bus = "BU", ["Electric bus"] = "EB", Truck = "TK", Tram = "TM",
	Train = "TN", Ship = "SH", Plane = "PL", Helicopter = "HE",
	["Air transport"] = "AI", Line = "LI",
}

local function stationIndex(options : Options) : StationIndex
	local map = api.engine.system.stationSystem.getStation2TownMap()
	local index : StationIndex = {
		byGroup = {}, byStation = map, modelKinds = {}, options = options, stops = {}, towns = {},
		passengerSlot = api.res.cargoTypeRep.getPassengerCargoTypeId() + 1,
	}
	if options.names then
		local ok, fleets = pcall(api.engine.system.transportVehicleSystem.getLine2VehicleMap) as (boolean, any)
		logger.report("Naming fleets", ok and fleets ~= nil, fleets or "missing vehicle map")
		if ok then index.fleets = fleets as {Engine.Entity : {Engine.Entity}} end
	end
	if options.names and stations then
		local ok, data = pcall(stations.build, map, index.towns)
		logger.report("Station index", ok, data)
		if ok then index.byGroup = data as {Engine.Entity : StationInfo} end
	end
	return index
end

-- Only geography is shared. Loading rules belong to each line's stop config.
local function resolveStop(sg : Engine.Entity, index : StationIndex) : Stop
	local stop : Stop = { sg = sg }
	local info = index.byGroup[sg]
	if stations and not info then info = stations.groupTown(sg, index.byStation) end
	if info then
		stop.townEntity = info.town
		stop.name = info.place
		stop.industry = info.industry
		stop.x, stop.y = info.x, info.y
		stop.positionChecked = info.positionChecked
	end
	if not stop.townEntity then
		local comp = api.engine.getComponent(sg, api.type.ComponentType.STATION_GROUP) as Engine.Component.StationGroup
		if comp and comp.stations and #comp.stations > 0 then
			for _, station in ipairs(comp.stations) do
				local te = index.byStation[station]
				if te and api.engine.entityExists(te) then
					stop.townEntity = te
					break
				end
			end
		end
	end
	local town = stop.townEntity
	if town then
		if not index.towns[town] then index.towns[town] = { name = api.engine.util.getEntityName(town) } end
		stop.townData = index.towns[town]
		stop.town = stop.townData.name
	end
	if index.options.names and not stop.name then
		stop.name = naming.cleanName(api.engine.util.getEntityName(sg), stop.town)
	end
	index.stops[sg] = stop
	return stop
end

local function collectStops(line : Engine.Component.Line, index : StationIndex) : {Stop}
	local stops : {Stop} = {}
	for __, ls in ipairs(line.stops) do
		local sg = ls.stationGroup
		local stop = index.stops[sg] or resolveStop(sg, index)
		stops[#stops + 1] = stop
	end
	return stops
end

local function canLoad(config : Engine.Component.Line.StopConfig, slot : integer) : boolean
	if not config or not config.load or not config.load[slot] then return false end
	return not config.maxLoad or config.maxLoad[slot] ~= 0
end

local function isPassengerLine(line : Engine.Component.Line, passengerSlot : integer) : boolean
	for __, stop in ipairs(line.stops) do
		if canLoad(stop.stopConfig, passengerSlot) then return true end
	end
	return false
end

-- Count each loading stop once, even when it accepts several products.
local function cargoStats(line : Engine.Component.Line, passengerSlot : integer) : (integer, integer, {integer})
	local counts : {integer : integer} = {}
	local loadingStops : {integer} = {}
	for i, stop in ipairs(line.stops) do
		local config = stop.stopConfig
		local slots = config and config.load and #config.load or 0
		local loadsHere = false
		for slot = 1, slots do
			if slot ~= passengerSlot and canLoad(config, slot) then
				loadsHere = true
				counts[slot] = (counts[slot] or 0) + 1
			end
		end
		if loadsHere then loadingStops[#loadingStops + 1] = i end
	end
	-- The lowest cargo slot wins ties regardless of iteration order.
	local primary, highest, distinct : integer, integer, integer = nil, 0, 0
	for slot, count in pairs(counts) do
		distinct = distinct + 1
		if count > highest or (count == highest and slot < primary) then
			primary, highest = slot, count
		end
	end
	return primary, distinct, loadingStops
end

-- Only called for a single cargo: every loading stop supplies that product.
local function cargoObvious(stops : {Stop}, loadingStops : {integer}) : boolean
	if not stations then return false end
	for __, i in ipairs(loadingStops) do
		local industry = stops[i].industry
		if not industry or not stations.isSingleOutputIndustry(industry) then return false end
	end
	return true
end

local function topCargo(line : Engine.Component.Line, stops : {Stop}, index : StationIndex) : (string, integer)
	local options = index.options
	local primary, distinct, loadingStops = cargoStats(line, index.passengerSlot)
	if not primary then return nil, nil end

	-- There is no unload mask. Only infer direction for a single loading
	-- endpoint with exactly one possible destination.
	local source : integer = nil
	if #stops == 2 and #loadingStops == 1 and stops[1].sg ~= stops[2].sg then
		source = loadingStops[1]
	end
	if options.names and distinct == 1 and cargoObvious(stops, loadingStops) then return nil, source end
	-- Load slots are one-based; cargoTypeRep uses zero-based IDs.
	local cargoType = api.res.cargoTypeRep.get(primary - 1) as CargoType
	local name = cargoType.name
	if options.names and distinct > 1 then name = name .. ", +" .. tostring(distinct - 1) end
	return name, source
end

-- Keep the key untranslated so grouping and naming use the same classification.
local function vehicleKind(carrier : Carrier, pax : boolean) : string
	local E = api.type["enum"].Carrier
	if carrier == E.RAIL then return "Train" end
	if carrier == E.TRAM then return "Tram" end
	if carrier == E.AIR then return "Air transport" end
	if carrier == E.WATER then return "Ship" end
	if carrier == E.ROAD then return pax and "Bus" or "Truck" end
	return "Line"
end

local function modelKind(modelId : integer, kind : string) : string
	local model = api.res.modelRep.get(modelId)
	if not model then return kind end
	if kind == "Air transport" then
		local air = model.metadata.airVehicle as ModelMetadata.AirVehicle
		if air then return air.isHelicopter and "Helicopter" or "Plane" end
	else
		local land = model.metadata.landVehicle as ModelMetadata.LandVehicle
		if land and land.engines and #land.engines > 0 then
			for __, engine in ipairs(land.engines) do
				if engine.type ~= api.type["enum"].VehicleEngineType.ELECTRIC then return kind end
			end
			return "Electric bus"
		end
	end
	return kind
end

-- A vehicle must be compatible with every stop, not just one shared station.
local function stopKind(line : Engine.Component.Line, pax : boolean) : (Carrier, string)
	local counts : {Carrier : integer} = {}
	local modes : {TransportMode : integer} = {}
	for __, stop in ipairs(line.stops) do
		local cs, ms = table.unpack(api.engine.system.stationGroupSystem.getCarriers(
			stop.stationGroup, stop.station or -1, stop.terminal or -1))
		for __, c in ipairs(cs) do counts[c] = (counts[c] or 0) + 1 end
		for __, m in ipairs(ms) do modes[m] = (modes[m] or 0) + 1 end
	end
	local carrier : Carrier
	for c, count in pairs(counts) do
		if count == #line.stops then
			if carrier then return nil, "Line" end
			carrier = c
		end
	end
	if carrier == api.type["enum"].Carrier.AIR then
		local tm = api.type["enum"].TransportMode
		local heli = modes[tm.HELICOPTER] == #line.stops
		local plane = modes[tm.AIRCRAFT] == #line.stops or modes[tm.SMALL_AIRCRAFT] == #line.stops
		if heli ~= plane then return carrier, heli and "Helicopter" or "Plane" end
	end
	return carrier, vehicleKind(carrier, pax)
end

local function classifyVehicle(id : Engine.Entity, line : Engine.Component.Line, pax : boolean, index : StationIndex) : (Carrier, string)
	local carrier : Carrier
	local kind : string
	local modelKinds = index.modelKinds
	local fleet = index.fleets and index.fleets[id] or api.engine.system.transportVehicleSystem.getLineVehicles(id)
	for __, v in ipairs(fleet) do
		local tv = api.engine.getComponent(v, api.type.ComponentType.TRANSPORT_VEHICLE) as Engine.Component.TransportVehicle
		if tv and tv.carrier then
			if carrier and carrier ~= tv.carrier then return nil, "Line" end
			carrier = tv.carrier
			local current = vehicleKind(carrier, pax)
			if current == "Bus" or current == "Air transport" then
				local config = tv.transportVehicleConfig
				if config and #config.vehicles > 0 then
					local modelId = config.vehicles[1].part.modelId
					if not modelKinds[modelId] then modelKinds[modelId] = modelKind(modelId, current) end
					current = modelKinds[modelId]
				end
			end
			if kind and kind ~= current then kind = vehicleKind(carrier, pax)
			else kind = current end
		end
	end
	if carrier then return carrier, kind end
	return stopKind(line, pax)
end

-- Keep the first stop in each town for display; identity is never the translated label.
local function townStats(stops : {Stop}) : ({Stop}, {Engine.Entity : integer})
	local order : {Stop} = {}
	local counts : {Engine.Entity : integer} = {}
	for __, s in ipairs(stops) do
		local id = s.townEntity
		if id and s.town then
			if not counts[id] then order[#order + 1] = s end
			counts[id] = (counts[id] or 0) + 1
		end
	end
	return order, counts
end

-- Compare resolved values, never engine component references. A lazy position
-- from the previous pass must be read again before it can be trusted.
local function sameRoute(previous : {Stop}, stops : {Stop}) : boolean
	if #previous ~= #stops then return false end
	for i, stop in ipairs(stops) do
		local old = previous[i]
		if old.sg ~= stop.sg or old.townEntity ~= stop.townEntity or old.town ~= stop.town
			or old.name ~= stop.name or old.industry ~= stop.industry
			or old.positionChecked ~= stop.positionChecked or old.x ~= stop.x or old.y ~= stop.y then
			return false
		end
		local center = old.townData
		if center and (center.missingCenter or center.x ~= stop.townData.x or center.y ~= stop.townData.y) then
			return false
		end
	end
	return true
end

local function analyze(lineEntity : Engine.Entity, index : StationIndex, previous : LineInfo) : LineInfo
	local line = api.engine.getComponent(lineEntity, api.type.ComponentType.LINE) as Engine.Component.Line
	if not line or not line.stops or #line.stops == 0 then return nil end
	local stops = collectStops(line, index)
	local pax = isPassengerLine(line, index.passengerSlot)
	local carrier, vehicle = classifyVehicle(lineEntity, line, pax, index)
	local options = index.options
	local cargo, source : string, integer = nil, nil
	if not pax and (options.names or options.cargo) then cargo, source = topCargo(line, stops, index) end
	local label : string = nil
	if options.names then
		label = _(vehicle)
		if options.codes then label = VEHICLE_CODES[vehicle] or label end
		if previous and previous.pax == pax and previous.carrier == carrier and previous.vehicle == vehicle
			and previous.label == label and previous.cargo == cargo and previous.source == source
			and sameRoute(previous.route, stops) then return previous end
	end
	local order, counts = townStats(stops)
	local origin = order[1] or stops[1]
	local info : LineInfo = {
		pax = pax,
		intercity = #order >= 2,
		carrier = carrier,
		vehicle = vehicle,
		town = origin.townEntity,
		townName = origin.town,
	}
	if options.names then
		info.route, info.label, info.cargo, info.source = stops, label, cargo, source
		info.head, info.tail, info.via = naming.baseName(label, stops, order, counts, source, options.separator or "·")
	end
	if options.cargo then info.cargo = cargo end
	return info
end

return {
	stationIndex = stationIndex,
	analyze = analyze,
	vehicleCodes = VEHICLE_CODES,
}
