local record LineInfo
	generatedName : string
end

local record Network
	generateNames : function({Engine.Entity}, Engine.Entity) : {Engine.Entity : LineInfo}
end

local network = ug_require "/gui/slm_network.lua" as Network
local record Logger
	report : function(string, boolean, any)
end
local logger = ug_require "/gui/slm_log.lua" as Logger

-- Reuse rapid redraws. Finish a continuous batch of distinct IDs on one snapshot.
local player : Engine.Entity = nil
local lines : {Engine.Entity : LineInfo} = {}
-- false = in the snapshot but not previewed yet, nil = newly added.
local seen : {Engine.Entity : boolean} = {}
local clock : Clock = nil
local lastCall : integer = 0
local builtAt : integer = 0
local MAX_GAP_US = 250000

local function needsSnapshot(current : Engine.Entity, id : Engine.Entity) : boolean
	if not clock or player ~= current or seen[id] == nil then return true end
	local now = clock:getTime()
	if now - lastCall >= MAX_GAP_US then return true end
	return seen[id] and now - builtAt >= MAX_GAP_US
end

local function rebuildSnapshot(current : Engine.Entity)
	local ids = api.engine.system.lineSystem.getLinesForPlayer(current)
	local ok, result = pcall(network.generateNames, ids, current)
	logger.report("Name preview", ok, result)
	if ok then
		lines = result as {Engine.Entity : LineInfo}
	else
		lines = {}
	end
	player = current
	seen = {}
	for __, id in ipairs(ids) do seen[id] = false end
	clock = api.type.Clock.new()
	builtAt = clock:getTime()
end

local function renameFn(params : AutoRename.RenameParams) : string
	local id = params.lineEntity
	local current = api.engine.util.getPlayer()
	if needsSnapshot(current, id) then rebuildSnapshot(current) end
	seen[id] = true
	local name = lines[id] and lines[id].generatedName or api.engine.util.getEntityName(id) or ""
	lastCall = clock:getTime()
	return name
end

return { renameFn = renameFn }
