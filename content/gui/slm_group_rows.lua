-- Build the line hierarchy and flatten visible groups into TF3 row keys.
local network = ug_require "/gui/slm_network.lua"

local Mode = ug_require("/gui/slm_settings.lua").Mode
local expandedByView = {}

-- Compare digit runs by length before their digits, so Line 2 precedes Line 10.
local function naturalKey(name)
	return (name:gsub("%d+", function(number)
		local digits = number:gsub("^0+", "")
		return string.format("%06d", #digits) .. digits
	end))
end

local function byLabel(a, b)
	if a.sortKey == b.sortKey then return a.id < b.id end
	return a.sortKey < b.sortKey
end

local vehicleGroups = {
	Bus = "Buses", ["Electric bus"] = "Electric buses", Truck = "Trucks",
	Tram = "Trams", Train = "Trains", Ship = "Ships",
	Plane = "Planes", Helicopter = "Helicopters", ["Air transport"] = "Air transport",
}

-- IDs are independent of translated captions. The parent path distinguishes
-- e.g. York under Buses from York under Trams.
local function addToGroup(parent, id, selected, label)
	local group = parent.byId[id]
	if not group then
		label = label or _(id)
		group = {
			id = parent.id .. "/" .. id,
			parentId = parent.id,
			label = label,
			sortKey = naturalKey(label),
			count = 0,
			selected = 0,
			children = {},
			byId = {},
			entries = {},
		}
		parent.byId[id] = group
		parent.children[#parent.children + 1] = group
	end
	group.count = group.count + 1
	if selected then group.selected = group.selected + 1 end
	return group
end

local function lineGroup(root, mode, info, selected)
	if not info then return addToGroup(root, "Unassigned", selected) end
	local vehicle = vehicleGroups[info.vehicle] or "Unassigned"
	local intercity = info.pax and info.intercity

	if mode == Mode.SERVICE then
		if info.pax then
			local passengers = addToGroup(root, "Passengers", selected)
			return addToGroup(passengers, intercity and "Intercity" or "Local", selected)
		end
		local freight = addToGroup(root, "Freight", selected)
		return addToGroup(freight, vehicle, selected)
	end

	if mode == Mode.CARGO then
		local cargo
		if info.pax then
			cargo = addToGroup(root, "Passengers", selected)
		elseif info.cargo then
			cargo = addToGroup(root, "cargo:" .. info.cargo, selected, info.cargo)
		else
			cargo = addToGroup(root, "Unassigned", selected)
		end
		return addToGroup(cargo, vehicle, selected)
	end

	if intercity then
		local group = addToGroup(root, "Intercity", selected)
		if mode == Mode.TOWN or info.carrier == api.type["enum"].Carrier.AIR then
			return addToGroup(group, vehicle, selected)
		end
		return group
	end

	local townId = "town:" .. tostring(info.town)
	local townName = info.townName or _("Unassigned")
	if mode == Mode.TOWN then
		local town = addToGroup(root, townId, selected, townName)
		return addToGroup(town, vehicle, selected)
	end
	local transport = addToGroup(root, vehicle, selected)
	return addToGroup(transport, townId, selected, townName)
end

local function selectedEntities(common)
	local manager = common and common.lineManagerStateRef and common.lineManagerStateRef:get()
	local selected = {}
	for _, item in ipairs(manager and manager.lineListEntitiesSelected or {}) do
		selected[item.entity] = true
	end
	for _, item in ipairs(manager and manager.depotListEntitiesSelected or {}) do
		selected[item.entity] = true
	end
	return selected
end

local function splitRows(params)
	local lines, depots = {}, {}
	for _, id in ipairs(params.rowKeys) do
		if api.engine.entityExists(id) then
			if api.engine.getComponent(id, api.type.ComponentType.LINE) then
				lines[#lines + 1] = id
			else
				depots[#depots + 1] = id
			end
		end
	end
	return lines, depots
end

local function groupRows(params, lines, depots, infoById, mode)
	local selected = selectedEntities(params.userParam.commonParams)
	local root = { id = tostring(mode), children = {}, byId = {} }
	local excluded = {}
	local targetGroup
	for _, id in ipairs(lines) do
		if params.fnUserFilter(id) then
			local group = lineGroup(root, mode, infoById[id], selected[id])
			group.entries[#group.entries + 1] = id
			if id == params.preferredInitialSelectionRowKey then targetGroup = group end
		else
			excluded[#excluded + 1] = id
		end
	end
	-- Keep the depot group last regardless of the translated label.
	table.sort(root.children, byLabel)
	local hiddenDepots = {}
	for _, id in ipairs(depots) do
		if params.fnUserFilter(id) then
			local group = addToGroup(root, "Depots", selected[id])
			group.entries[#group.entries + 1] = id
			if id == params.preferredInitialSelectionRowKey then targetGroup = group end
		else
			hiddenDepots[#hiddenDepots + 1] = id
		end
	end
	return root, excluded, targetGroup, hiddenDepots
end

-- The native predicate combines search with the other filters. A narrowed
-- list opens by default and must never overwrite the unfiltered view.
local function expansionState(cache, view, excluded, hiddenDepots, depotGroup)
	expandedByView[view] = expandedByView[view] or {}
	local filterKey = view .. ":" .. table.concat(excluded, ",") .. ":" .. table.concat(hiddenDepots, ",")
	if cache.filterKey ~= filterKey then
		cache.filterKey = filterKey
		cache.filtered = {}
		-- A depot-only search must not expand unrelated line groups.
		if #excluded == 0 and #hiddenDepots > 0 and depotGroup then
			for id, open in pairs(expandedByView[view]) do cache.filtered[id] = open end
			cache.filtered[depotGroup.id] = true
		end
	end
	if #excluded > 0 then return cache.filtered, true end
	if #hiddenDepots > 0 and depotGroup then return cache.filtered, false end
	return expandedByView[view], false
end

local function headerText(group, open, indent)
	local text = indent .. (open and "−  " or "+  ") .. group.label .. "  (" .. group.count .. ")"
	if not open and group.selected > 0 then
		text = text .. " · " .. _("Selected") .. ": " .. group.selected
	end
	return text
end

local function appendEntries(rows, entries)
	local names = {}
	for _, id in ipairs(entries) do
		names[id] = naturalKey(api.engine.util.getEntityName(id) or "")
	end
	table.sort(entries, function(a, b)
		if names[a] == names[b] then return a < b end
		return names[a] < names[b]
	end)
	for _, id in ipairs(entries) do rows[#rows + 1] = id end
end

local function visibleRows(cache, groups, expanded, defaultOpen, redraw)
	local rows, headers, keys = {}, {}, {}
	local function appendGroup(group, indent)
		local open = expanded[group.id]
		if open == nil then open = defaultOpen end
		local text = headerText(group, open, indent)

		-- TF3 retains cells by row key. Allocate a new negative key when the
		-- caption changes so a cached cell cannot show an outdated count.
		local signature = group.id .. ":" .. text
		local id = cache.keys[signature]
		if not id then
			cache.serial = cache.serial - 1
			id = cache.serial
		end
		keys[signature] = id
		headers[id] = {
			text = text,
			click = function()
				expanded[group.id] = not open
				redraw()
			end,
		}
		rows[#rows + 1] = id
		if not open then return end

		table.sort(group.children, byLabel)
		for _, child in ipairs(group.children) do appendGroup(child, "      ") end
		if #group.entries > 0 then appendEntries(rows, group.entries) end
	end

	for _, group in ipairs(groups) do appendGroup(group, "") end
	cache.keys = keys
	return rows, headers
end

local function build(params, cache, mode, player, redraw)
	local lines, depots = splitRows(params)
	local view = tostring(player) .. ":" .. mode
	local key = view .. ":" .. table.concat(lines, ",")
	if cache.key ~= key then
		local classify = mode == Mode.CARGO and network.classifyWithCargo or network.classify
		cache.info = classify(lines)
		cache.key = key
	end

	local root, excluded, targetGroup, hiddenDepots = groupRows(params, lines, depots, cache.info, mode)
	local groups = root.children
	local expanded, defaultOpen = expansionState(cache, view, excluded, hiddenDepots, root.byId.Depots)
	-- TF3 keeps the initial row key after opening Edit. Consume it once so
	-- later redraws respect manual collapses and ordinary selection changes.
	local target = params.preferredInitialSelectionRowKey
	if cache.editTarget ~= target or cache.editPlayer ~= player then
		cache.editTarget, cache.editPlayer = target, player
		cache.revealed = false
	end
	if targetGroup and not cache.revealed then
		expanded[targetGroup.parentId] = true
		expanded[targetGroup.id] = true
		cache.revealed = true
		cache.scrollTo = target
	end
	local rows, headers = visibleRows(cache, groups, expanded, defaultOpen, redraw)

	local function setAll(open)
		for id in pairs(expanded) do expanded[id] = nil end
		for _, group in ipairs(groups) do
			expanded[group.id] = open
			for _, child in ipairs(group.children) do expanded[child.id] = open end
		end
		redraw()
	end
	return rows, headers, setAll
end

return { build = build }
