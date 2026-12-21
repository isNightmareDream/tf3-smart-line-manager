local numbering = ug_require "/gui/slm_numbering.lua"
local classifier = ug_require "/gui/slm_classifier.tl"
local naming = ug_require "/gui/slm_naming.tl"
local settings = ug_require "/gui/slm_settings.lua"
local M = {}
local logger = ug_require "/gui/slm_log.lua"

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

local function numberNames(byId, names, codes)
	local numbers = numbering.routeNumbers(byId, names, classifier.vehicleCodes)
	local groups = {}
	for id, info in pairs(byId) do
		local base = info.head .. info.tail
		local ids = groups[base] or {}
		ids[#ids + 1] = id
		groups[base] = ids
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
			local suffix = info.industryShown and "" or naming.cargoSuffix(info.cargo)
			local name = info.head .. (codes and "" or " ") .. string.format("%02d", numbers[id]) .. info.tail
			name = distinctName(name, candidates[id], frequency, #ids, info.via, suffix) .. suffix
			if info.generatedName and info.generatedName ~= name then
				local copy = {}
				for key, value in pairs(info) do copy[key] = value end
				byId[id] = copy
			end
			byId[id].generatedName = name
		end
	end
end

local function buildSnapshot(ids, options, previous, operation)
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
		logger.report(operation, failure == nil, failure)
	end
	return byId, count, names
end

local function snapshot(ids, options, previous)
	local operation = options.names and "Line naming" or options.cargo and "Cargo classification" or "Line classification"
	return logger.scan(operation, buildSnapshot, ids, options, previous, operation)
end

function M.classify(ids, fleets)
	return (snapshot(ids, { fleets = fleets }))
end

function M.classifyWithCargo(ids, fleets)
	return (snapshot(ids, { cargo = true, fleets = fleets }))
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
