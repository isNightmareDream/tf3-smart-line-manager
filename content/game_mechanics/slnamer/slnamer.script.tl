-- Smart Line Manager: optional coloring of newly renamed lines.
-- The vanilla dialog only sets the name, so we watch line names: a name that has
-- just changed to its generated name is our signal to apply the color.
-- Nothing is saved in the game state.

local record LineInfo
	generatedName : string
	pax : boolean
	intercity : boolean
	carrier : Carrier
	town : Engine.Entity
end

local record Network
	build : function({Engine.Entity}, boolean) : {Engine.Entity : LineInfo}
end

local record Colors
	forLine : function(LineInfo, table) : {number}
end

local network = ug_require "/gui/slm_network.lua" as Network
local colors = ug_require "/gui/line_vehicle_mgmt/auto_rename/slnamer_colors.lua" as Colors

-- guiUpdate runs every frame; check names a few times per second.
local CHECK_EVERY = 20
local EPS = 0.002

local MOD_ID = "isnightmaredream_smart_line_namer"

local counter = 0
local lastNames : {Engine.Entity : string} = nil
local errorLogged = false
local enabled : boolean = nil

-- Only an explicit On may change the player's colors.
local function colorsEnabled() : boolean
	if enabled == nil then
		local v : any = nil
		local ok, all = pcall(api.engine.config.getModParams)
		if ok and all then
			local params = (all as {string : {string : any}})[MOD_ID]
			if params then v = params["line_colors"] end
		end
		if v == nil then return false end
		enabled = v == 1 or v == "1" or v == true
	end
	return enabled
end

local function sameColor(a : Vec3f, c : {number}) : boolean
	return math.abs(a.x - c[1]) < EPS and math.abs(a.y - c[2]) < EPS and math.abs(a.z - c[3]) < EPS
end

local function colorLine(line : Engine.Entity, info : LineInfo, palette : table)
	local c = colors.forLine(info, palette)
	if not c then return end
	local comp = api.engine.getComponent(line, api.type.ComponentType.COLOR) as Engine.Component.Color
	if comp and comp.color and sameColor(comp.color, c) then return end
	api.cmd.sendCommand(api.cmd.makeEntitySetColorCmd(line, api.type.Vec3f.new(c[1], c[2], c[3])))
end

local function scan()
	local names : {Engine.Entity : string} = {}
	local ids = api.engine.system.lineSystem.getLinesForPlayer(api.engine.util.getPlayer())
	local lines : {Engine.Entity : LineInfo} = nil
	local palette : table = {}
	for __, line in ipairs(ids) do
		local name = api.engine.util.getEntityName(line)
		names[line] = name
		local old = lastNames and lastNames[line]
		if old and name and old ~= name then
			if not lines then lines = network.build(ids, true) end
			local info = lines[line]
			local ok, err = pcall(function()
				if info and info.generatedName == name then colorLine(line, info, palette) end
			end)
			if not ok and not errorLogged then
				errorLogged = true
				log.warning("[SLN] line colors failed: " .. tostring(err))
			end
		end
	end
	lastNames = names
end

local ret = {
	guiUpdate = function(_userParams : table, _state : any, _guiState : any)
		counter = counter + 1
		if counter < CHECK_EVERY then return end
		counter = 0
		if not colorsEnabled() then return end
		local ok, err = pcall(scan)
		if not ok and not errorLogged then
			errorLogged = true
			log.warning("[SLN] line colors failed: " .. tostring(err))
		end
	end,
}

return ret
