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
local reads, maps, builds, towns, commands, now = 0, 0, 0, 0, 0, 0
local repairs = {}
local function stop(sg) return { stationGroup = sg, stopConfig = { load = {true} } } end
local function scan() return ids end
api = {
	type = {
		Clock = { new = function() return { getTime = function() return now end } end },
		ComponentType = { LINE = 1, STATION_GROUP = 2, TRANSPORT_VEHICLE = 3, COLOR = 4, TOWN = 5, CONSTRUCTION = 6 },
		["enum"] = { Carrier = { RAIL=1, TRAM=2, AIR=3, WATER=4, ROAD=5 }, LandUseType = { COMMERCIAL=1 } },
		Vec3f = { new = function(...) return {...} end },
	},
	engine = {
		util = {
			getPlayer = function() return 1 end,
			getEntityName = function(id) return names[id] end,
			town = { getTownDistrictCenter = function() return { x=0, y=0 } end },
		},
		config = { getModParams = function() return { isnightmaredream_smart_line_namer = { line_colors=line_colors } } end },
		entityExists = function() return true end,
		forEachEntityWithComponent = function(fn) towns = towns + 1; fn(10001) end,
		getComponent = function(id, kind)
			if kind == 1 then reads = reads + 1; return routes[id] end
			if kind == 2 then return { stations = {id} } end
			if kind == 3 then return { carrier=5 } end
			if kind == 6 and id == 20008 then return { fileName="::/industries/coal_mine/main" } end
		end,
		system = {
			lineSystem = { getLinesForPlayer = scan },
			stationSystem = { getStation2TownMap = function()
				maps = maps + 1
				return { [10002]=10001, [10003]=10001, [10004]=10001, [10005]=10006 }
			end },
			streetConnectorSystem = {
				getStation2ConstructionMap = function() builds = builds + 1; return {} end,
				getConstructionEntityForStation = function(st) return st == 10008 and 20008 or -1 end,
				getConstructionClosestTown = function(con) if con == 20008 then return 10006 end end,
			},
			transportVehicleSystem = { getLineVehicles = function() return {1} end },
		},
	},
	cmd = {
		makeEntitySetColorCmd = function(id) return id end,
		makeEntitySetNameCmd = function(id, name) return {id=id, name=name} end,
		sendCommand = function(cmd)
			if type(cmd) == "table" then
				repairs[#repairs+1] = cmd
			else
				commands = commands + 1
			end
		end,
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
	ids = ids, names = names, routes = routes, stop = stop, tick = tick,
	repairs = repairs,
	advance = function(us) now = now + us end,
	rename = function(id) return rename({lineEntity=id}) end,
	snapshot = function(withNames) return (network.build(ids, withNames)) end,
	stats = function()
		return {reads=reads, maps=maps, builds=builds, towns=towns, commands=commands}
	end,
}
