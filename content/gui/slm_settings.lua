local MOD_ID = "isnightmaredream_smart_line_namer"
-- Button values returned by getModParams are one-based, unlike JSON defaultIndex.
local Mode = { VEHICLE = 1, TOWN = 2, SERVICE = 3, CARGO = 4, OFF = 5 }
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
	if mode and mode % 1 == 0 and mode >= Mode.VEHICLE and mode <= Mode.OFF then return mode end
	return Mode.VEHICLE
end

-- The game may not have supplied its settings yet. Cache only explicit values.
local colorsEnabled
function M.colorsEnabled()
	if colorsEnabled ~= nil then return colorsEnabled end
	local value = setting("line_colors")
	if value == nil then return false end
	colorsEnabled = tonumber(value) == 2 or value == true
	return colorsEnabled
end

-- Values match name_separator in mod.json: "·", ":", "|".
function M.nameSeparator()
	local index = tonumber(setting("name_separator"))
	if index == 2 then return ":" end
	if index == 3 then return "|" end
	return "·"
end

function M.vehicleCodes()
	local value = setting("vehicle_codes")
	return tonumber(value) == 2 or value == true
end

return M
