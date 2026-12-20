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
	generateNames : function({Engine.Entity}, Engine.Entity, {Engine.Entity : string}) : {Engine.Entity : LineInfo}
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
local record Logger
	report : function(string, boolean, any)
end
local logger = ug_require "/gui/slm_log.lua" as Logger

local CHECK_INTERVAL_US = 500000
local EPS = 0.002

-- Capture existing names on the first GUI update, independently of frame rate.
local clock : Clock = nil
local nextCheck : integer = 0
local lastPlayer : Engine.Entity = nil
local lastNames : {Engine.Entity : string} = nil

local function sameColor(current : Vec3f, rgb : {number}) : boolean
	return math.abs(current.x - rgb[1]) < EPS
		and math.abs(current.y - rgb[2]) < EPS
		and math.abs(current.z - rgb[3]) < EPS
end

local function colorLine(line : Engine.Entity, info : LineInfo, palette : table) : boolean
	local rgb = colors.forLine(info, palette)
	if not rgb then return false end
	local comp = api.engine.getComponent(line, api.type.ComponentType.COLOR) as Engine.Component.Color
	if comp and comp.color and sameColor(comp.color, rgb) then return false end
	local color = api.type.Vec3f.new(rgb[1], rgb[2], rgb[3])
	api.cmd.sendCommand(api.cmd.makeEntitySetColorCmd(line, color))
	return true
end

local function scan()
	local names : {Engine.Entity : string} = {}
	local player = api.engine.util.getPlayer()
	local ids = api.engine.system.lineSystem.getLinesForPlayer(player)
	local changed : {Engine.Entity} = {}
	local palette : table = {}
	local previous = player == lastPlayer and lastNames or nil
	local attempted = false
	local failure : string = nil
	for __, line in ipairs(ids) do
		local name = api.engine.util.getEntityName(line)
		names[line] = name
		if previous and name and previous[line] ~= name then
			changed[#changed + 1] = line
		end
	end
	if #changed > 0 then
		-- Reuse the complete name map when reserving route numbers.
		local lines = network.generateNames(ids, player, names)
		for __, line in ipairs(changed) do
			local info = lines[line]
			if info and info.generatedName == names[line] then
				local ok, result = pcall(colorLine, line, info, palette) as (boolean, any)
				if not ok or result then attempted = true end
				if not ok and not failure then failure = "line " .. tostring(line) .. ": " .. tostring(result) end
			end
		end
	end
	if attempted then logger.report("Line coloring", failure == nil, failure) end
	lastPlayer, lastNames = player, names
end

return {
	guiUpdate = function(_userParams : table, _state : any, _guiState : any)
		if not clock then clock = api.type.Clock.new() end
		local now = clock:getTime()
		if now < nextCheck then return end
		nextCheck = now + CHECK_INTERVAL_US
		if not settings.colorsEnabled() then return end
		local ok, err = pcall(scan) as (boolean, any)
		logger.report("Color scan", ok, err)
	end,
}
