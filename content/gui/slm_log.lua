-- Report transitions per operation. Keep entity IDs in the detail, never in the key.
local failed = {}

local function report(operation, ok, detail)
	if ok then
		if failed[operation] then
			failed[operation] = nil
			log.message("[SLM] " .. operation .. " recovered")
		end
	elseif not failed[operation] then
		failed[operation] = true
		log.warning("[SLM] " .. operation .. " failed: " .. tostring(detail):gsub("[\r\n]+", " "))
	end
end

return { report = report }
