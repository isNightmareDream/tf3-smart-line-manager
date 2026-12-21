local game = dofile(stand_root .. "/network.lua")
local network = ug_require("/gui/slm_network.lua")
local groups = ug_require("/gui/slm_group_rows.lua")
local mode = ug_require("/gui/slm_settings.lua").Mode.VEHICLE
local ids, towns, fleets = game.ids, game.townIds, {}

for i = 1, line_count // 50 do
	local town = 30000 + i
	towns[i] = town
	game.townCenter(town, math.sin(i * 17) * 10000, math.cos(i * 31) * 10000)
	game.names[town] = "Town " .. i
	for j = 0, 9 do
		local station = 40000 + i * 10 + j
		game.names[station] = "Stop " .. j
		game.stationTowns[station] = town
		game.constructions[station] = -1
	end
end
for _, id in ipairs(ids) do
	local base = 40000 + ((id - 1) // 50 + 1) * 10
	local stops = {}
	for j = 1, mixed and 9 or 4 do
		local stop = game.stop(base + (id + j) % 10)
		if id % 5 == 0 then stop.stopConfig.load = {false, true} end
		stops[j] = stop
	end
	if mixed and id % 5 == 0 then
		stops[1] = game.stop(10008)
		stops[1].stopConfig.load = {false, true}
	end
	game.routes[id].stops = stops
	local vehicle = id % 3 == 0 and "Tram" or "Bus"
	fleets[id] = mixed and {vehicle, vehicle, vehicle} or {vehicle}
end
local transport = api.engine.system.transportVehicleSystem
transport.getLineVehicles = function(id) return fleets[id] end
transport.getLine2VehicleMap = function() return fleets end

local function noop() end
local function all() return true end
local function half(id) return id % 2 == 0 end
local params = { rowKeys = ids, userParam = {commonParams = {}} }
local cache, expand
local function cold()
	if expand then expand(false) end
	cache = { serial = -1, keys = {} }
	params.fnUserFilter = all
end
local function build()
	return (groups.build(params, cache, mode, 1, noop))
end
local function prime()
	cold()
	local _, _, setAll = groups.build(params, cache, mode, 1, noop)
	expand = setAll
end
local function primeExpanded()
	prime()
	expand(true)
	build()
end
local function visible(expected, matches)
	return function(rows)
		local n, seen = 0, {}
		for _, id in ipairs(rows) do
			assert(not seen[id], "duplicate row " .. id)
			seen[id] = true
			if id > 0 then
				assert(game.routes[id] and (not matches or matches(id)), "unexpected line " .. id)
				n = n + 1
			end
		end
		assert(#rows > 0 and n == expected)
	end
end

local function generate() return network.generateNames(ids) end
local generated = {}
for id, info in pairs(generate()) do generated[id] = info.generatedName end
local function updateNames() return network.generateNames(ids, 1) end
local stops = game.routes[1].stops
local original = stops[#stops]
local function changeRoute()
	stops[#stops] = game.routes[6].stops[#stops]
end
local function sameNames(result)
	for id, name in pairs(generated) do assert(result[id].generatedName == name) end
end
local function changedName(result)
	stops[#stops] = original
	assert(result[1].generatedName ~= generated[1], "the endpoint change was ignored")
	sameNames(updateNames())
end
local function prepareColors(count)
	return function()
		for _, id in ipairs(ids) do game.names[id] = "Manual " .. id end
		game.tick()
		for i = #game.commands, 1, -1 do game.commands[i] = nil end
		for id = 1, count do game.names[id] = generated[id] end
	end
end
local function scan() game.tick(); return #game.commands end
local function primeSmallerMap()
	local last = table.remove(towns)
	game.palette()
	towns[#towns + 1] = last
end
local function checkPalette(hues)
	for _, town in ipairs(towns) do assert(hues[town] and hues[town] < 12) end
end
local cases = {
	{label="Classify", prepare=noop, run=game.classify, check=function(info)
		for _, id in ipairs(ids) do assert(info[id].pax == (id % 5 ~= 0)) end
	end},
	{label="Generate names", prepare=noop, run=generate, check=function(info)
		local seen = {}
		for _, id in ipairs(ids) do
			local name = info[id].generatedName
			assert(name and name ~= "" and not seen[name])
			seen[name] = true
		end
	end},
	{label="Names (unchanged)", prepare=updateNames, run=updateNames, check=sameNames},
	{label="Names (one route)", prepare=changeRoute, run=updateNames, check=changedName},
	{label="Groups (cold)", prepare=cold, run=build, check=visible(0)},
	{label="Groups (cached)", prepare=prime, run=build, check=visible(0)},
	{label="Expand all", prepare=prime, run=function() expand(true); return build() end, check=visible(line_count)},
	{label="Expanded (cached)", prepare=primeExpanded, run=build, check=visible(line_count)},
	{label="Filter 50%", prepare=function() prime(); params.fnUserFilter = half end, run=build, check=visible(line_count // 2, half)},
	{label="Palette (rebuild)", prepare=primeSmallerMap, run=game.palette, check=checkPalette},
	{label="Palette (cached)", prepare=game.palette, run=game.palette, check=checkPalette},
	{label="Colors (idle)", prepare=prepareColors(0), run=scan, check=function(n) assert(n == 0) end},
	{label="Colors (one)", prepare=prepareColors(1), run=scan, check=function(n) assert(n == 1) end},
	{label="Colors (all)", prepare=prepareColors(line_count), run=scan, check=function(n) assert(n == line_count) end},
}

local function countCalls()
	local calls = {total = 0}
	local function wrap(t)
		for key, value in pairs(t) do
			if type(value) == "table" then wrap(value)
			elseif type(value) == "function" then
				t[key] = function(...)
					calls.total = calls.total + 1
					return value(...)
				end
			end
		end
	end
	wrap(api)
	return calls
end
return cases, countCalls
