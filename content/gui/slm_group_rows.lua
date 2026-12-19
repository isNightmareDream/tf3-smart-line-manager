-- Build the line hierarchy and flatten visible groups into TF3 row keys.
local network = ug_require "/gui/slm_network.lua"
local report = ug_require("/gui/slm_log.lua").report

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
-- Keep the first stop in each town for display; identity is never the translated label.
local function addToGroup(parent, id, label)
	local group = parent.byId[id]
	if not group then
		label = label or _(id)
		group = {
			id = parent.id .. "/" .. id,
			parent = parent,
			label = label,
			sortKey = naturalKey(label),
			count = 0,
			children = {},
			byId = {},
			entries = {},
		}
		parent.byId[id] = group
		parent.children[#parent.children + 1] = group
	end
	group.count = group.count + 1
	return group
end

local function lineGroup(root, mode, info)
	if not info then return addToGroup(root, "Unassigned") end
	local vehicle = vehicleGroups[info.vehicle] or "Unassigned"
	local intercity = info.pax and info.intercity

	if mode == Mode.SERVICE then
		if info.pax then
			local passengers = addToGroup(root, "Passengers")
			return addToGroup(passengers, intercity and "Intercity" or "Local")
		end
		local freight = addToGroup(root, "Freight")
		return addToGroup(freight, vehicle)
	end

	if mode == Mode.CARGO then
		local cargo
		if info.pax then
			cargo = addToGroup(root, "Passengers")
		elseif info.cargo then
			cargo = addToGroup(root, "cargo:" .. info.cargo, info.cargo)
		else
			cargo = addToGroup(root, "Unassigned")
		end
		return addToGroup(cargo, vehicle)
	end

	if intercity then
		-- Intercity passenger routes group by vehicle in the vehicle and town views.
		local group = addToGroup(root, "Intercity")
		return addToGroup(group, vehicle)
	end

	local townId = "town:" .. tostring(info.town)
	local townName = info.townName or _("Unassigned")
	if mode == Mode.TOWN then
		local town = addToGroup(root, townId, townName)
		return addToGroup(town, vehicle)
	end
	local transport = addToGroup(root, vehicle)
	return addToGroup(transport, townId, townName)
end

-- Selection changes independently of the hierarchy and the filter.
local function selectionCounts(common, groupOf)
	local manager = common and common.lineManagerStateRef and common.lineManagerStateRef:get()
	local selected = {}
	local function count(items)
		for _, item in ipairs(items or {}) do
			local group = groupOf[item.entity]
			while group and group.parent do
				selected[group] = (selected[group] or 0) + 1
				group = group.parent
			end
		end
	end
	if manager then
		count(manager.lineListEntitiesSelected)
		count(manager.depotListEntitiesSelected)
	end
	return selected
end

local function sameRows(previous, rows)
	if #previous ~= #rows then return false end
	for i, id in ipairs(rows) do
		if previous[i] ~= id then return false end
	end
	return true
end

local function splitRows(rowKeys)
	local lines, depots, ids = {}, {}, {}
	for i, id in ipairs(rowKeys) do
		ids[i] = id
		if api.engine.entityExists(id) then
			if api.engine.getComponent(id, api.type.ComponentType.LINE) then
				lines[#lines + 1] = id
			else
				depots[#depots + 1] = id
			end
		end
	end
	return lines, depots, ids
end

-- Resolve the entire fleet before changing either selection.
local function syncVehicles(managerRef, changed, select)
	local manager = managerRef and managerRef:get()
	local vmApi = manager and manager:getApi()
	if not vmApi then return false end
	local vehicles = {}
	for _, id in ipairs(changed) do
		local fleet = api.engine.system.transportVehicleSystem.getLineVehicles(id)
		for _, vehicle in ipairs(fleet) do vehicles[#vehicles + 1] = vehicle end
	end
	if select then vmApi.addVehiclesToVehicleListAndSelect(vehicles)
	else vmApi.removeVehiclesFromVehicleList(vehicles) end
	return true
end

local function toggleGroupLines(ids, params, redraw)
	local common = params.userParam.commonParams
	local state = common.lineManagerStateRef
	local current = state:get()
	local want = {}
	for _, id in ipairs(ids) do want[id] = true end
	local selectedCount = 0
	for _, ear in ipairs(current.lineListEntitiesSelected) do
		if want[ear.entity] then selectedCount = selectedCount + 1 end
	end
	local select = selectedCount < #ids
	local selected, unselected, changed = {}, {}, {}
	for _, ear in ipairs(current.lineListEntitiesSelected) do
		if not select and want[ear.entity] then
			changed[#changed + 1] = ear.entity
			unselected[#unselected + 1] = ear
		else selected[#selected + 1] = ear end
	end
	for _, ear in ipairs(current.lineListEntitiesUnselected) do
		if select and want[ear.entity] then
			changed[#changed + 1] = ear.entity
			selected[#selected + 1] = ear
		else unselected[#unselected + 1] = ear end
	end
	local ok, synced = pcall(syncVehicles, common.vehicleManagerRef, changed, select)
	if not ok or synced then report("Vehicle selection", ok, synced) end
	if not ok then return end
	state:set({
		lineListEntitiesSelected = selected,
		lineListEntitiesUnselected = unselected,
		depotListEntitiesSelected = current.depotListEntitiesSelected,
		depotListEntitiesUnselected = current.depotListEntitiesUnselected,
	})
	common.switchMode({"MAIN", nil})
	redraw()
end

-- Count the vehicles of every group once per rebuild.
local function sumVehicles(group, vehicles)
	local total = 0
	for _, id in ipairs(group.entries) do
		total = total + (vehicles[id] or 0)
	end
	for _, child in ipairs(group.children) do
		total = total + sumVehicles(child, vehicles)
	end
	group.vehicles = total
	return total
end

local function vehicleCounts(lines)
	local ok, map = pcall(api.engine.system.transportVehicleSystem.getLine2VehicleMap)
	report("Fleet counts", ok and map ~= nil, map or "missing vehicle map")
	if not ok or not map then return nil end
	local counts = {}
	for _, id in ipairs(lines) do
		local fleet = map[id]
		counts[id] = fleet and #fleet or 0
	end
	return counts
end

-- TF3 rejects deleted entities too. Hide them without activating search expansion.
local function markHidden(ids, filter, hidden)
	local filtered = false
	for _, id in ipairs(ids) do
		if not filter(id) then
			hidden[id] = api.engine.entityExists(id)
			if hidden[id] then filtered = true end
		end
	end
	return filtered
end

local function sameFilter(previous, hidden)
	for id, exists in pairs(hidden) do
		if previous[id] ~= exists then return false end
	end
	for id in pairs(previous) do
		if hidden[id] == nil then return false end
	end
	return true
end

local function groupRows(cache, mode, hidden)
	local root = { id = tostring(mode), children = {}, byId = {}, groupOf = {} }
	for _, id in ipairs(cache.lines) do
		if hidden[id] == nil then
			local group = lineGroup(root, mode, cache.info[id])
			group.entries[#group.entries + 1] = id
			root.groupOf[id] = group
		end
	end
	-- Keep the depot group last regardless of the translated label.
	table.sort(root.children, byLabel)
	for _, id in ipairs(cache.depots) do
		if hidden[id] == nil then
			local group = addToGroup(root, "Depots")
			group.isDepots = true
			group.entries[#group.entries + 1] = id
			root.groupOf[id] = group
		end
	end
	for _, group in ipairs(root.children) do
		table.sort(group.children, byLabel)
		if cache.vehicles then sumVehicles(group, cache.vehicles) end
	end
	return root
end

-- The native predicate combines search with the other filters. A narrowed
-- list opens by default and must never overwrite the unfiltered view.
local function expansionState(cache, view, filteredLines, filteredDepots, depotGroup)
	expandedByView[view] = expandedByView[view] or {}
	if not filteredLines and not filteredDepots then return expandedByView[view], false end
	if not cache.filtered then
		cache.filtered = {}
		-- A depot-only search must not expand unrelated line groups.
		if not filteredLines then
			for id, open in pairs(expandedByView[view]) do cache.filtered[id] = open end
			if depotGroup then cache.filtered[depotGroup.id] = true end
		end
	end
	return cache.filtered, filteredLines
end

local function headerText(group, open, indent, selected)
	local text = indent .. (open and "−  " or "+  ") .. group.label .. "  (" .. group.count .. ")"
	if group.vehicles and not group.isDepots then
		text = text .. "  ·  " .. group.vehicles .. "  " .. _("veh.")
	end
	if not open and selected then
		text = text .. " · " .. _("Selected") .. ": " .. selected
	end
	return text
end

local function appendEntries(rows, group)
	local entries = group.entries
	if #entries == 1 then
		rows[#rows + 1] = entries[1]
		return
	end
	-- A rename can change the order before the next periodic refresh.
	local names = group.names or {}
	local changed = false
	for _, id in ipairs(entries) do
		local name = api.engine.util.getEntityName(id) or ""
		if names[id] ~= name then
			names[id] = name
			changed = true
		end
	end
	if changed then
		local keys = {}
		for _, id in ipairs(entries) do keys[id] = naturalKey(names[id]) end
		table.sort(entries, function(a, b)
			if keys[a] == keys[b] then return a < b end
			return keys[a] < keys[b]
		end)
		group.names = names
	end
	for _, id in ipairs(entries) do rows[#rows + 1] = id end
end

local function visibleRows(cache, root, expanded, defaultOpen, redraw, params)
	local rows, headers, keys = {}, {}, {}
	local selected = selectionCounts(params.userParam.commonParams, root.groupOf)
	local allOpen = true
	local function appendGroup(group, indent)
		local open = expanded[group.id]
		if open == nil then open = defaultOpen end
		if not open then allOpen = false end
		local text = headerText(group, open, indent, selected[group])

		-- TF3 retains cells by row key. Allocate a new negative key when the
		-- caption changes so a cached cell cannot show an outdated count.
		local selectable = not group.isDepots and #group.children == 0 and #group.entries > 0
		local signature = group.id .. (selectable and ":select:" or ":") .. text
		local id = cache.keys[signature]
		if not id then
			cache.serial = cache.serial - 1
			id = cache.serial
		end
		keys[signature] = id
		local header = {
			text = text,
			click = function()
				expanded[group.id] = not open
				redraw()
			end,
		}
		if selectable then
			header.select = function()
				toggleGroupLines(group.entries, params, redraw)
			end
		end
		headers[id] = header
		rows[#rows + 1] = id
		if not open then return end

		for _, child in ipairs(group.children) do appendGroup(child, "      ") end
		if #group.entries > 0 then appendEntries(rows, group) end
	end

	for _, group in ipairs(root.children) do appendGroup(group, "") end
	cache.keys = keys
	return rows, headers, allOpen
end

local function build(params, cache, mode, player, redraw)
	local view = tostring(player) .. ":" .. mode
	if cache.key ~= view or not sameRows(cache.ids, params.rowKeys) then
		local lines, depots, ids = splitRows(params.rowKeys)
		local classify = mode == Mode.CARGO and network.classifyWithCargo or network.classify
		cache.info = classify(lines)
		cache.vehicles = vehicleCounts(lines)
		cache.lines, cache.depots, cache.ids = lines, depots, ids
		cache.key, cache.tree = view, nil
	end

	local hidden = {}
	local filteredLines = markHidden(cache.lines, params.fnUserFilter, hidden)
	local filteredDepots = markHidden(cache.depots, params.fnUserFilter, hidden)
	if cache.filterView ~= view or not sameFilter(cache.hidden, hidden) then
		cache.filterView, cache.hidden = view, hidden
		cache.tree, cache.filtered = nil, nil
	end
	if not cache.tree then cache.tree = groupRows(cache, mode, hidden) end
	local root = cache.tree
	local expanded, defaultOpen = expansionState(cache, view, filteredLines, filteredDepots, root.byId.Depots)
	-- TF3 keeps the initial row key after opening Edit. Consume it once so
	-- later redraws respect manual collapses and ordinary selection changes.
	local target = params.preferredInitialSelectionRowKey
	local targetGroup = root.groupOf[target]
	if cache.editTarget ~= target or cache.editPlayer ~= player then
		cache.editTarget, cache.editPlayer = target, player
		cache.revealed = false
	end
	if targetGroup and not cache.revealed then
		expanded[targetGroup.parent.id] = true
		expanded[targetGroup.id] = true
		cache.revealed = true
		cache.scrollTo = target
	end
	local rows, headers, allOpen = visibleRows(cache, root, expanded, defaultOpen, redraw, params)

	local function setAll(open)
		for id in pairs(expanded) do expanded[id] = nil end
		for _, group in ipairs(root.children) do
			expanded[group.id] = open
			for _, child in ipairs(group.children) do expanded[child.id] = open end
		end
		redraw()
	end
	return rows, headers, setAll, allOpen
end

return { build = build }
