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
local function distinctName(base, landmarks, frequency, groups)
	if not landmarks then return base end
	local best, bestCount, bestRank = base, #groups[base], math.huge
	for label, rank in pairs(landmarks) do
		local count = frequency[label]
		if count < #groups[base] and (count < bestCount or (count == bestCount and rank < bestRank)) then
			local name = naming.withVia(base, label)
			if name and not groups[name] then
				best, bestCount, bestRank = name, count, rank
			end
		end
	end
	return best
end

local function distinguish(groups, byId)
	local result = {}
	local priority = naming.landmarkPriority()
	for base, ids in pairs(groups) do
		local candidates, frequency = {}, {}
		for _, id in ipairs(ids) do
			local info = byId[id]
			if #ids > 1 and info.pax and not info.intercity and #info.route > 2 then
				candidates[id] = naming.landmarks(info.route, base, priority)
				for label in pairs(candidates[id]) do
					frequency[label] = (frequency[label] or 0) + 1
				end
			end
		end
		for _, id in ipairs(ids) do
			addLine(result, distinctName(base, candidates[id], frequency, groups), id)
		end
	end
	return result
end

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
			-- A preview may still use the previous numbering during a bulk rename.
			local info = byId[id]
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
	local byId, count = {}, 0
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
		end
	end
	if options.names and (changed or count ~= previous.count) then
		local groups = {}
		for id, info in pairs(byId) do addLine(groups, info.baseName, id) end
		numberNames(distinguish(groups, byId), byId)
	end
	if #ids > 0 then
		local operation = options.names and "Line naming" or options.cargo and "Cargo classification" or "Line classification"
		report(operation, failure == nil, failure)
	end
	return byId, count
end

function M.classify(ids)
	return (snapshot(ids, {}))
end

function M.classifyWithCargo(ids)
	return (snapshot(ids, { cargo = true }))
end

local last
function M.generateNames(ids, player)
	local options = {
		names = true,
		separator = settings.nameSeparator(),
		codes = settings.vehicleCodes(),
	}
	local previous
	local language = naming.languageKey()
	if last and last.player == player and last.separator == options.separator and last.language == language then
		previous = last
	end
	local lines, count = snapshot(ids, options, previous)
	if player then
		last = {player = player, separator = options.separator, language = language, lines = lines, count = count}
	end
	return lines
end

return M
