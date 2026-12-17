local record LineInfo
	generatedName : string
end

local record Network
	build : function({Engine.Entity}, boolean) : {Engine.Entity : LineInfo}
end

local record Core
	repairUtf8 : function(string) : (string, boolean)
end

local core = ug_require "/gui/line_vehicle_mgmt/auto_rename/smart_line_namer_core.tl" as Core
local network = ug_require "/gui/slm_network.lua" as Network

-- Keep the 0.1 migration exclusive to auto-rename. Network reads never send commands.
local repairedFor : Engine.Entity = nil
local function repairBrokenLineNames(ids : {Engine.Entity})
	for __, id in ipairs(ids) do
		local current = api.engine.util.getEntityName(id)
		if current then
			local fixed, broken = core.repairUtf8(current)
			if broken then api.cmd.sendCommand(api.cmd.makeEntitySetNameCmd(id, fixed)) end
		end
	end
end

-- Reuse rapid redraws. Finish a continuous batch of distinct IDs on one snapshot.
local player : Engine.Entity = nil
local lines : {Engine.Entity : LineInfo} = {}
local seen : {Engine.Entity : boolean} = {}
local clock : Clock = nil
local lastCall : integer = 0
local builtAt : integer = 0
local MAX_GAP_US = 250000

local Ret = {
	renameFn = function(p : AutoRename.RenameParams) : string
		local id = p.lineEntity
		local current = api.engine.util.getPlayer()
		local now = clock and clock:getTime() or 0
		if not clock or player ~= current or now - lastCall >= MAX_GAP_US
			or (seen[id] and now - builtAt >= MAX_GAP_US) then
			local ids = api.engine.system.lineSystem.getLinesForPlayer(current)
			if repairedFor ~= current then
				local ok, err = pcall(repairBrokenLineNames, ids)
				if ok then repairedFor = current
				else log.warning("[SLM] repair failed: " .. tostring(err)) end
			end
			lines = network.build(ids, true)
			player, seen, clock = current, {}, api.type.Clock.new()
			builtAt = clock:getTime()
		end
		seen[id] = true
		local name = lines[id] and lines[id].generatedName or api.engine.util.getEntityName(id) or ""
		lastCall = clock:getTime()
		return name
	end,
}

return Ret
