-- One operation owns its station index and line data. No retained engine components.
local core = ug_require "/gui/line_vehicle_mgmt/auto_rename/smart_line_namer_core.tl"
local M = {}
local analysisFailed = false

-- Reserve every base name first: a duplicate of "North" must not steal "North 2".
local function numberNames(groups, byId)
	for base, ids in pairs(groups) do
		table.sort(ids)
		local suffix = 1
		for i, id in ipairs(ids) do
			local name = base
			if i > 1 then
				repeat
					suffix = suffix + 1
					name = base .. " " .. tostring(suffix)
				until not groups[name]
			end
			byId[id].generatedName = name
		end
	end
end

function M.build(ids, withNames)
	local index = core.stationIndex(withNames)
	local failed = false
	local byId, groups = {}, {}
	for __, id in ipairs(ids) do
		local ok, info = pcall(core.analyze, id, index, withNames)
		if not ok then
			if not failed and not analysisFailed then
				log.warning("[SLM] Cannot analyze line " .. tostring(id) .. ": " .. tostring(info))
			end
			failed = true
		elseif info then
			byId[id] = info
			local base = info.baseName
			if base then
				local group = groups[base] or {}
				group[#group + 1] = id
				groups[base] = group
			end
		end
	end
	if withNames then numberNames(groups, byId) end
	analysisFailed = failed
	return byId
end

return M
