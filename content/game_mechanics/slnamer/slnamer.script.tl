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
	generateNames : function({Engine.Entity}) : {Engine.Entity : LineInfo}
end

local record Settings
	colorsEnabled : function() : boolean
end

local record Colors
	forLine : function(LineInfo, table) : {number}
end

local network = ug_require "/gui/slm_network.lua" as Network
local colors = ug_require "/gui/slm_colors.lua" as Colors
local settings = ug_require "/gui/slm_settings.lua" as Settings

-- guiUpdate runs every frame; check names a few times per second.
local CHECK_EVERY = 20
local EPS = 0.002

-- Capture existing names on the first GUI update, then poll every 20 frames.
local counter = CHECK_EVERY - 1
local lastPlayer : Engine.Entity = nil
local lastNames : {Engine.Entity : string} = nil
local errorLogged = false

local function logColorError(err : any)
	if errorLogged then return end
	errorLogged = true
	log.warning("[SLM] line colors failed: " .. tostring(err))
end

local function sameColor(current : Vec3f, rgb : {number}) : boolean
	return math.abs(current.x - rgb[1]) < EPS
		and math.abs(current.y - rgb[2]) < EPS
		and math.abs(current.z - rgb[3]) < EPS
end

local function colorLine(line : Engine.Entity, info : LineInfo, palette : table)
	local rgb = colors.forLine(info, palette)
	if not rgb then return end
	local comp = api.engine.getComponent(line, api.type.ComponentType.COLOR) as Engine.Component.Color
	if comp and comp.color and sameColor(comp.color, rgb) then return end
	local color = api.type.Vec3f.new(rgb[1], rgb[2], rgb[3])
	api.cmd.sendCommand(api.cmd.makeEntitySetColorCmd(line, color))
end

local function scan()
	local names : {Engine.Entity : string} = {}
	local player = api.engine.util.getPlayer()
	local ids = api.engine.system.lineSystem.getLinesForPlayer(player)
	local lines : {Engine.Entity : LineInfo} = nil
	local palette : table = {}
	local previous = player == lastPlayer and lastNames or nil
	for __, line in ipairs(ids) do
		local name = api.engine.util.getEntityName(line)
		names[line] = name
		if previous and name and previous[line] ~= name then
			-- Only changed names need an analysis. Share it across the whole scan.
			if not lines then lines = network.generateNames(ids) end
			local info = lines[line]
			if info and info.generatedName == name then
				local ok, err = pcall(colorLine, line, info, palette) as (boolean, any)
				if not ok then logColorError(err) end
			end
		end
	end
	lastPlayer, lastNames = player, names
end

return {
	guiUpdate = function(_userParams : table, _state : any, _guiState : any)
		counter = counter + 1
		if counter < CHECK_EVERY then return end
		counter = 0
		if not settings.colorsEnabled() then return end
		local ok, err = pcall(scan) as (boolean, any)
		if not ok then logColorError(err) end
	end,
}
