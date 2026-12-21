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

local results

local function read(operation, fn, id, ...)
	local ok, value = pcall(fn, id, ...)
	if not results then
		report(operation, ok, value)
		if ok then return value end
		return nil
	end
	if not ok then
		if not results[operation] then
			results[operation] = tostring(id) .. ": " .. tostring(value)
		end
		return nil
	end
	if results[operation] == nil then results[operation] = false end
	return value
end

local function finish(scope, previous, ok, ...)
	local completed = results
	results = previous
	for operation, failure in pairs(completed) do
		if failure or ok then report(scope .. " / " .. operation, not failure, failure) end
	end
	if not ok then error((...), 0) end
	return ...
end

local function scan(scope, fn, ...)
	local previous = results
	results = {}
	return finish(scope, previous, pcall(fn, ...))
end

return { report = report, read = read, scan = scan }
