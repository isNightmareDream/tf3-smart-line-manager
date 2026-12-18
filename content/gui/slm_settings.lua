local MOD_ID = "isnightmaredream_smart_line_namer"
-- Numeric values match the order of line_groups in mod.json.
local Mode = { VEHICLE = 0, TOWN = 1, SERVICE = 2, CARGO = 3, OFF = 4 }
local M = { Mode = Mode }

local function setting(key)
	if not api.engine.config then return nil end
	local ok, all = pcall(api.engine.config.getModParams)
	local params = ok and all and all[MOD_ID]
	if params then return params[key] end
	return nil
end

function M.groupingMode()
	local mode = tonumber(setting("line_groups"))
	if mode and mode >= Mode.VEHICLE and mode <= Mode.OFF then return mode end
	return Mode.VEHICLE
end

-- The game may not have supplied its settings yet. Cache only explicit values.
local colorsEnabled
function M.colorsEnabled()
	if colorsEnabled ~= nil then return colorsEnabled end
	local value = setting("line_colors")
	if value == nil then return false end
	colorsEnabled = value == 1 or value == "1" or value == true
	return colorsEnabled
end

return M
