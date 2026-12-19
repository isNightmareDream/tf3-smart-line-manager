-- Mirror missing globals observed in the TF3 console (2026-12-19).
-- Keep the loader, Teal compiler and benchmark in the host environment.
local function copy(source)
	local result = {}
	for key, value in pairs(source) do result[key] = value end
	return result
end

local env = copy(_G)
env._G = env
env.table = copy(table)
env.table.move = nil
for _, key in ipairs({"rawget", "rawequal", "collectgarbage", "io", "utf8", "dofile"}) do
	env[key] = nil
end
return env
