-- Engine fixture. Load the mod's real Lua and Teal modules in one isolated VM.
local tl = require("tl")
local modules = {}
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
	modules[path] = assert(load(source, path))()
	return modules[path]
end

function _(s) return s end
log = { message = function() end, warning = error }
local ids, names, routes = {}, { [10001] = "York", [10002] = "Center", [10003] = "North", [10004] = "North 2" }, {}
local reads, maps, builds, towns, now = 0, 0, 0, 0, 0
local commands = {}
local constructions, groups, members = {}, {}, {}
local positions = {}
local stationTowns = { [10002]=10001, [10003]=10001, [10004]=10001, [10005]=10006 }
local player = 1
local fleet = {"Bus"}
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
local function stop(sg) return { stationGroup = sg, stopConfig = { load = {true} } } end
local function scan() return ids end
api = {
	res = {
		cargoTypeRep = { get = function(id) return {name=({"Coal", "Grain"})[id]} end },
		modelRep = { get = function(id) return models[id] end },
	},
	type = {
		Clock = { new = function() return { getTime = function() return now end } end },
		ComponentType = {
			LINE = 1, STATION_GROUP = 2, TRANSPORT_VEHICLE = 3, COLOR = 4,
			TOWN = 5, CONSTRUCTION = 6, BOUNDING_VOLUME = 7,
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
			getPlayer = function() return player end,
			getEntityName = function(id) return names[id] end,
			town = { getTownDistrictCenter = function() return { x=0, y=0 } end },
		},
		config = { getModParams = function() return { isnightmaredream_smart_line_namer = { line_colors=line_colors } } end },
		entityExists = function() return true end,
		forEachEntityWithComponent = function(fn) towns = towns + 1; fn(10001) end,
		getComponent = function(id, kind)
			if kind == 1 then reads = reads + 1; return routes[id] end
			if kind == 2 then return { stations = members[id] or {id} } end
			if kind == 3 then return vehicles[id] end
			if kind == 4 and lineColors[id] then
				return { color = { x = lineColors[id][1], y = lineColors[id][2], z = lineColors[id][3] } }
			end
			if kind == 6 and id == 20008 then return { fileName="::/industries/coal_mine/main" } end
			if kind == 7 and positions[id] then return {bbox={min=positions[id], max=positions[id]}} end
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
			transportVehicleSystem = { getLineVehicles = function() return fleet end },
		},
	},
	cmd = {
		makeEntitySetColorCmd = function(id, color)
			return {type="color", lineId=id, color=color}
		end,
		makeEntitySetNameCmd = function(id, name) return {type="name", lineId=id, name=name} end,
		sendCommand = function(cmd) commands[#commands+1] = cmd end,
	},
}

local rename = ug_require("/gui/line_vehicle_mgmt/auto_rename/scheme_components/scheme_component_slnamer_name.script.tl").renameFn
local network = ug_require("/gui/slm_network.lua")
local watcher = ug_require("/game_mechanics/slnamer/slnamer.script.tl")
local function tick()
	for i=1,20 do watcher.guiUpdate() end
end
for id=line_count,1,-1 do
	ids[#ids+1] = id
	names[id] = "Manual " .. id
	routes[id] = { stops = {stop(10002), stop(id == 3 and 10004 or 10003)} }
end
if routes[4] then routes[4].stops = {} end
return {
	setTransport = function(first, last, ...)
		compatibility[10002], compatibility[10003] = stations[first], stations[last]
		fleet = {...}
	end,
	setColor = function(id, r, g, b) lineColors[id] = {r, g, b} end,
	ids = ids, names = names, routes = routes, stop = stop, tick = tick,
	frame = watcher.guiUpdate,
	commands = commands,
	switchPlayer = function() player = 2 end,
	constructions = constructions,
	stationTowns = stationTowns,
	position = function(id, x, y) positions[id] = {x=x, y=y} end,
	capacity = function(stop, passengers, coal) stop.stopConfig.maxLoad = {passengers, coal} end,
	join = function(sg, st) groups[st] = sg; members[sg] = {sg, st} end,
	advance = function(us) now = now + us end,
	rename = function(id) return rename({lineEntity=id}) end,
	classify = function() return network.classify(ids) end,
	classifyWithCargo = function() return network.classifyWithCargo(ids) end,
	stats = function()
		return {reads=reads, maps=maps, builds=builds, towns=towns, commands=#commands}
	end,
}
