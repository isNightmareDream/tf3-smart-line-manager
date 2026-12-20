-- Rebuild the station index on each pass. Only resolved Lua values survive.
local classifier = ug_require "/gui/slm_classifier.tl"
local naming = ug_require "/gui/slm_naming.tl"
local settings = ug_require "/gui/slm_settings.lua"
local M = {}
local report = ug_require("/gui/slm_log.lua").report

local function addLine(groups, name, id)
	local group = groups[name] or {}
	group[#group + 1] = id
	groups[name] = group
end

-- A rare stop is more useful than a shared hub. Break ties by landmark
-- priority and route order, both encoded in the rank.
local function distinctName(base, landmarks, frequency, size, via, suffix)
	local best = via and naming.withVia(base, via, suffix) or base
	if not landmarks then return best end
	local bestCount, bestRank = size, math.huge
	for label, rank in pairs(landmarks) do
		local count = frequency[label]
		if count < size and (count < bestCount or (count == bestCount and rank < bestRank)) then
			local name = naming.withVia(base, label, suffix)
			if name then
				best, bestCount, bestRank = name, count, rank
			end
		end
	end
	return best
end

-- Recognize both display styles, including names written with another separator.
local function existingNumber(name, labels)
	if not name then return end
	local scope, start = name:match("^(.-) · ()")
	if not start then scope, start = name:match("^(.-) [:|] ()") end
	local label, digits, tail = name:match("^([^%d]+)(%d%d+)(.*)$", start or 1)
	if not label or not labels[label] or (tail ~= "" and not tail:match("^: ") and not tail:match("^ [:|] ")
		and not tail:match("^ — ") and not tail:match("^ %(")) then return end
	local number = tonumber(digits)
	if number and number > 0 and number <= 2147483647 then return number, labels[label], scope end
end

local function routeNumbers(byId, names)
	local labels, series, numbers = {}, {}, {}
	local intercity = _("Intercity")
	for vehicle, code in pairs(classifier.vehicleCodes) do
		labels[_(vehicle) .. " "], labels[code] = vehicle, vehicle
	end
	for id, info in pairs(byId) do
		local scope = info.intercity and "intercity" or tostring(info.town)
		addLine(series, scope .. ":" .. info.vehicle, id)
	end
	for _, ids in pairs(series) do
		table.sort(ids)
		local used, transfers = {}, {}
		-- Existing members take precedence over lines changing town or fleet.
		for _, id in ipairs(ids) do
			local number, vehicle, scope = existingNumber(names[id], labels)
			if number and not used[number] then
				local info = byId[id]
				if vehicle == info.vehicle and scope == (info.intercity and intercity or info.townName) then
					numbers[id], used[number] = number, true
				else
					transfers[id] = number
				end
			end
		end
		for _, id in ipairs(ids) do
			local number = transfers[id]
			if number and not used[number] then numbers[id], used[number] = number, true end
		end
		local nextNumber = 1
		for _, id in ipairs(ids) do
			if not numbers[id] then
				while used[nextNumber] do nextNumber = nextNumber + 1 end
				numbers[id] = nextNumber
				nextNumber = nextNumber + 1
			end
		end
	end
	return numbers
end

local function numberNames(byId, names, codes)
	local numbers = routeNumbers(byId, names)
	local groups = {}
	for id, info in pairs(byId) do
		addLine(groups, info.head .. info.tail, id)
	end
	local priority = naming.landmarkPriority()
	for base, ids in pairs(groups) do
		local candidates, frequency = {}, {}
		for _, id in ipairs(ids) do
			local info = byId[id]
			if #ids > 1 and info.pax and #info.route > 2 then
				candidates[id] = naming.landmarks(info.route, base, priority, info.intercity)
				for label in pairs(candidates[id]) do
					frequency[label] = (frequency[label] or 0) + 1
				end
			end
		end
		for _, id in ipairs(ids) do
			local info = byId[id]
			local suffix = naming.cargoSuffix(info.cargo)
			local name = info.head .. (codes and "" or " ") .. string.format("%02d", numbers[id]) .. info.tail
			name = distinctName(name, candidates[id], frequency, #ids, info.via, suffix) .. suffix
			-- A preview may still use the previous numbering during a bulk rename.
			if info.generatedName and info.generatedName ~= name then
				local copy = {}
				for key, value in pairs(info) do copy[key] = value end
				byId[id] = copy
			end
			byId[id].generatedName = name
		end
	end
end

local function snapshot(ids, options, previous)
	local index = classifier.stationIndex(options)
	local failure
	local byId, names, count = {}, options.currentNames or {}, 0
	local changed = not previous
	for __, id in ipairs(ids) do
		local old = previous and previous.lines[id]
		local ok, info = pcall(classifier.analyze, id, index, old)
		if not ok then
			if not failure then failure = "line " .. tostring(id) .. ": " .. tostring(info) end
		elseif info then
			byId[id] = info
			count = count + 1
			if info ~= old then changed = true end
			if options.names then
				if not options.currentNames then names[id] = api.engine.util.getEntityName(id) or "" end
				-- Applying the suggested name confirms the existing allocation.
				if not changed and names[id] ~= previous.names[id] and names[id] ~= old.generatedName then
					changed = true
				end
			end
		end
	end
	if options.names and (changed or count ~= previous.count) then
		numberNames(byId, names, options.codes)
	end
	if #ids > 0 then
		local operation = options.names and "Line naming" or options.cargo and "Cargo classification" or "Line classification"
		report(operation, failure == nil, failure)
	end
	return byId, count, names
end

function M.classify(ids)
	return (snapshot(ids, {}))
end

function M.classifyWithCargo(ids)
	return (snapshot(ids, { cargo = true }))
end

local last
function M.generateNames(ids, player, currentNames)
	local options = {
		names = true,
		currentNames = currentNames,
		separator = settings.nameSeparator(),
		codes = settings.vehicleCodes(),
	}
	local previous
	local language = naming.languageKey()
	if last and last.player == player and last.separator == options.separator and last.language == language then
		previous = last
	end
	local lines, count, names = snapshot(ids, options, previous)
	if player then
		last = {player = player, separator = options.separator, language = language, lines = lines, count = count, names = names}
	end
	return lines
end

return M
