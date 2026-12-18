-- One operation owns its station index and line data. No retained engine components.
local classifier = ug_require "/gui/slm_classifier.tl"
local naming = ug_require "/gui/slm_naming.tl"
local M = {}
local analysisFailed = false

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
	for base, ids in pairs(groups) do
		local candidates, frequency = {}, {}
		for _, id in ipairs(ids) do
			local info = byId[id]
			if #ids > 1 and info.localStops then
				candidates[id] = naming.landmarks(info.localStops, base)
				for label in pairs(candidates[id]) do
					frequency[label] = (frequency[label] or 0) + 1
				end
			end
			info.localStops = nil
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
			byId[id].generatedName = name
		end
	end
end

local function snapshot(ids, options)
	local index = classifier.stationIndex(options)
	local failed = false
	local byId, groups = {}, {}
	for __, id in ipairs(ids) do
		local ok, info = pcall(classifier.analyze, id, index)
		if not ok then
			if not failed and not analysisFailed then
				log.warning("[SLM] Cannot analyze line " .. tostring(id) .. ": " .. tostring(info))
			end
			failed = true
		elseif info then
			byId[id] = info
			if info.baseName then addLine(groups, info.baseName, id) end
		end
	end
	if options.names then numberNames(distinguish(groups, byId), byId) end
	analysisFailed = failed
	return byId
end

function M.classify(ids)
	return snapshot(ids, {})
end

function M.classifyWithCargo(ids)
	return snapshot(ids, { cargo = true })
end

function M.generateNames(ids)
	return snapshot(ids, { names = true })
end

return M
