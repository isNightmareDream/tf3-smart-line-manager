local tl = require("tl")
local modules = {}
local env
function ug_require(path)
	if modules[path] then return modules[path] end
	local file = assert(io.open(content_root .. path))
	local source = file:read("*a")
	file:close()
	if path:match("%.tl$") then
		local generated, result = tl.gen(source)
		assert(#result.syntax_errors == 0, path .. ": Teal syntax error")
		source = assert(generated)
	end
	modules[path] = assert(load(source, path, "t", env))()
	return modules[path]
end

local translations = {}
function _(s) return translations[s] or s end
log = { message = function() end, warning = error }
local ids, routes = {}, {}
local names = { [10001] = "York", [10002] = "Center", [10003] = "North", [10004] = "North 2", [10006] = "Leeds" }
local reads, maps, builds, towns, now = 0, 0, 0, 0, 0
local commands = {}
local failedColorLine
local constructions, groups, members = {}, {}, {}
local positions = {}
local townIds, centers = {10001}, {}
local geoReads = {names = 0, positions = 0, centers = 0}
local stationTowns = { [10002]=10001, [10003]=10001, [10004]=10001, [10005]=10006 }
local player = 1
local fleet = {"Bus"}
local lineFleets = {}
local fleetReads = {maps = 0, lines = 0}
local mine = { fileName="::/industries/coal_mine/main", industries={30008} }
local industries = { [30008]={stockList=40008}, [30009]={stockList=40009}, [30010]={stockList=40010} }
local stocks = { [40008]={outputs={1}}, [40009]={}, [40010]={} }
local terminals = {}
local buildings = {
	[20002]={}, [20003]={}, [20004]={}, [20007]={},
	[20008]=mine, [20009]={fileName="::/stations/rail/main"},
	[20010]={fileName="custom::/mine", industries={30010}},
}
local failures = {}
local passengerId = 0
local vehicles = {
	Bus = {carrier=5}, Tram = {carrier=2},
	["Electric bus"] = {carrier=5, transportVehicleConfig={vehicles={{part={modelId=1}}}}},
	Helicopter = {carrier=3, transportVehicleConfig={vehicles={{part={modelId=2}}}}},
	Plane = {carrier=3, transportVehicleConfig={vehicles={{part={modelId=3}}}}},
}
local models = {
	{metadata={landVehicle={engines={{type=1}}}}},
	{metadata={airVehicle={isHelicopter=true}}},
	{metadata={airVehicle={isHelicopter=false}}},
}
local stations = {
	shared={{2,5},{}}, road={{5},{}}, tram={{2},{}},
	airport={{3},{1,2,3}}, helipad={{3},{1}}, runway={{3},{2,3}},
}
local compatibility = {}
local lineColors = {}
local function stop(sg)
	terminals[sg] = terminals[sg] or {{}, {}}
	return { stationGroup = sg, stopConfig = { load = {true} } }
end
local function scan() return ids end
api = {
	res = {
		cargoTypeRep = {
			getPassengerCargoTypeId = function() return passengerId end,
			get = function(id) return {name=({[0]="Mail", "Coal", "Grain"})[id]} end,
		},
		modelRep = { get = function(id) return models[id] end },
	},
	type = {
		Clock = { new = function() return { getTime = function() return now end } end },
		ComponentType = {
			LINE = 1, STATION_GROUP = 2, TRANSPORT_VEHICLE = 3, COLOR = 4,
			TOWN = 5, CONSTRUCTION = 6, BOUNDING_VOLUME = 7, INDUSTRY = 8, STATION = 9,
		},
		["enum"] = {
			Carrier = { RAIL=1, TRAM=2, AIR=3, WATER=4, ROAD=5 }, LandUseType = { COMMERCIAL=1 },
			TransportMode = { HELICOPTER=1, AIRCRAFT=2, SMALL_AIRCRAFT=3, BUS=4 },
			VehicleEngineType = { ELECTRIC=1, DIESEL=2 },
		},
		Vec3f = { new = function(...) return {...} end },
	},
	engine = {
		util = {
			stock = { getInputsOutputsFromRules = function(stock)
				local outputs = assert(stocks[stock].outputs, "production rules unavailable")
				return {{2}, outputs}
			end },
			getPlayer = function() return player end,
			getEntityName = function(id)
				geoReads.names = geoReads.names + 1
				return names[id]
			end,
			town = { getTownDistrictCenter = function(id)
				if failures.center == id then error("center unavailable") end
				geoReads.centers = geoReads.centers + 1
				return centers[id] or { x=0, y=0 }
			end },
		},
		config = { getModParams = function()
			if failures.settings then error("settings unavailable") end
			return { isnightmaredream_smart_line_namer = {
				line_colors=line_colors, name_separator=slm_sep, vehicle_codes=slm_codes,
			} }
		end },
		entityExists = function(id)
			return (routes[id] or names[id] or vehicles[id] or terminals[id] or buildings[id]
				or industries[id] or stocks[id] or centers[id]) ~= nil
		end,
		forEachEntityWithComponent = function(fn)
			towns = towns + 1
			for _, id in ipairs(townIds) do fn(id) end
		end,
		getComponent = function(id, kind)
			if failures.component == id and kind == 6 then error("component unavailable") end
			if failures.position == id and kind == 7 then error("position unavailable") end
			if kind == 1 then reads = reads + 1; return routes[id] end
			if kind == 2 and (terminals[id] or constructions[id]) then return { stations = members[id] or {id} } end
			if kind == 3 then return vehicles[id] end
			if kind == 4 and lineColors[id] then
				return { color = { x = lineColors[id][1], y = lineColors[id][2], z = lineColors[id][3] } }
			end
			if kind == 6 then return buildings[id] end
			if kind == 8 then return industries[id] end
			if kind == 9 and terminals[id] then return { terminals=terminals[id] } end
			if kind == 7 then
				geoReads.positions = geoReads.positions + 1
				if positions[id] then return {bbox={min=positions[id], max=positions[id]}} end
			end
		end,
		system = {
			stationGroupSystem = {
				getStationGroup = function(st) return groups[st] or st end,
				getCarriers = function(sg) return compatibility[sg] or {{},{}} end,
			},
			lineSystem = { getLinesForPlayer = scan },
			stationSystem = { getStation2TownMap = function()
				maps = maps + 1
				return stationTowns
			end },
			streetConnectorSystem = {
				getStation2ConstructionMap = function() builds = builds + 1; return constructions end,
				getConstructionEntityForStation = function(st) return constructions[st] or (st == 10008 and 20008 or -1) end,
				getConstructionClosestTown = function(con) if con == 20008 or con == 20007 then return 10006 end end,
			},
			transportVehicleSystem = {
				getLine2VehicleMap = function()
					fleetReads.maps = fleetReads.maps + 1
					if fleetReads.fail then error("fleet map unavailable") end
					local map = {}
					for _, id in ipairs(ids) do
						if id ~= fleetReads.missing then map[id] = lineFleets[id] or fleet end
					end
					return map
				end,
				getLineVehicles = function(id)
					fleetReads.lines = fleetReads.lines + 1
					if id == fleetReads.failedLine then error("line fleet unavailable") end
					return lineFleets[id] or fleet
				end,
			},
		},
	},
	cmd = {
		makeEntitySetColorCmd = function(id, color)
			return {type="color", lineId=id, color=color}
		end,
		makeEntitySetNameCmd = function(id, name) return {type="name", lineId=id, name=name} end,
		sendCommand = function(cmd)
			if failedColorLine and cmd.lineId == failedColorLine then error("color command failed") end
			commands[#commands+1] = cmd
		end,
	},
}

env = dofile(stand_root .. "/mod_env.lua")
local rename = ug_require("/gui/line_vehicle_mgmt/auto_rename/scheme_components/scheme_component_slnamer_name.script.tl").renameFn
local network = ug_require("/gui/slm_network.lua")
local function trackNaming()
	local naming = ug_require("/gui/slm_naming.tl")
	local baseName = naming.baseName
	local calls = {total = 0}
	naming.baseName = function(...)
		calls.total = calls.total + 1
		return baseName(...)
	end
	return calls
end
local watcher = ug_require("/game_mechanics/slnamer/slnamer.script.tl")
local function tick()
	now = now + 500000
	watcher.guiUpdate()
end
local applied = 0
local function simulationStep()
	for i=applied+1,#commands do
		local cmd = commands[i]
		if cmd.type == "color" and routes[cmd.lineId] then lineColors[cmd.lineId] = cmd.color end
	end
	applied = #commands
	tick()
end
local function addLine(id)
	ids[#ids+1] = id
	names[id] = "Manual " .. id
	routes[id] = { stops = {stop(10002), stop(id == 3 and 10004 or 10003)} }
end
for id=line_count,1,-1 do addLine(id) end
if routes[4] then routes[4].stops = {} end
return {
	addLine = addLine,
	removeLine = function(id)
		for i, line in ipairs(ids) do
			if line == id then table.remove(ids, i); break end
		end
		routes[id], names[id], lineColors[id], lineFleets[id] = nil, nil, nil, nil
	end,
	lineColors = lineColors,
	stocks = stocks, terminals = terminals, industries = industries,
	setPassengerId = function(id) passengerId = id end,
	captureLog = function()
		local entries = {}
		log.warning = function(text) entries[#entries + 1] = "warning: " .. text end
		log.message = function(text) entries[#entries + 1] = "message: " .. text end
		return entries
	end,
	failColor = function(id) failedColorLine = id end,
	setLineFleet = function(id, ...) lineFleets[id] = {...} end,
	failStationMap = function()
		local original = api.engine.system.stationSystem.getStation2TownMap
		api.engine.system.stationSystem.getStation2TownMap = function() error("station map unavailable") end
		return function() api.engine.system.stationSystem.getStation2TownMap = original end
	end,
	setTransport = function(first, last, ...)
		compatibility[10002], compatibility[10003] = stations[first], stations[last]
		fleet = {...}
	end,
	setColor = function(id, r, g, b) lineColors[id] = {r, g, b} end,
	ids = ids, names = names, routes = routes, stop = stop, tick = tick, simulationStep = simulationStep,
	frame = watcher.guiUpdate,
	commands = commands,
	switchPlayer = function() player = 2 end,
	constructions = constructions,
	geoReads = geoReads,
	townIds = townIds,
	townCenter = function(id, x, y) centers[id] = {x=x, y=y} end,
	palette = function()
		local palette = {}
		ug_require("/gui/slm_colors.lua").forLine({pax=true, town=townIds[1]}, palette)
		return palette.hues
	end,
	fleetReads = fleetReads,
	failures = failures,
	mine = mine, translations = translations,
	setProducts = function(id, ...) stocks[industries[id].stockList].outputs = {...} end,
	buildGroups = function(mode)
		local cache = { serial = -1, keys = {} }
		local params = { rowKeys = ids, userParam = {commonParams = {}}, fnUserFilter = function() return true end }
		ug_require("/gui/slm_group_rows.lua").build(params, cache, ug_require("/gui/slm_settings.lua").Mode[mode], player, function() end)
		return cache
	end,
	stationTowns = stationTowns,
	position = function(id, x, y) positions[id] = {x=x, y=y} end,
	capacity = function(stop, passengers, coal) stop.stopConfig.maxLoad = {passengers, coal} end,
	join = function(sg, st)
		groups[st], members[sg] = sg, {sg, st}
		terminals[st] = terminals[st] or {{}, {}}
	end,
	addAlternative = function(stop, station, terminal)
		stop.alternativeTerminals = stop.alternativeTerminals or {}
		table.insert(stop.alternativeTerminals, {station=station, terminal=terminal})
	end,
	advance = function(us) now = now + us end,
	rename = function(id) return rename({lineEntity=id}) end,
	trackNaming = trackNaming,
	fullNames = function() return network.generateNames(ids) end,
	classify = function() return network.classify(ids) end,
	classifyWithCargo = function() return network.classifyWithCargo(ids) end,
	stats = function()
		return {reads=reads, maps=maps, builds=builds, towns=towns, commands=#commands}
	end,
}
