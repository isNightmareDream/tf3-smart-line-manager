local function identity(v) return v end
local function entry(params) return params.rowKey end
local createdColumns = {}
local function column(desc)
	createdColumns[#createdColumns + 1] = desc
	return desc
end
local builtin = {
	type = { Orientation = { Horizontal = 1, Vertical = 2 }, ImageViewScaling = { AutoFit = 1 } },
	Window = function(...) return ... end,
	ColumnDesc = column, DataTable = function(ref, params) return params or ref end,
	Button = identity, TextView = identity, BoxLayout = identity,
	ComboBox = identity, ComboBoxItem = identity, ImageView = identity,
}
local observed = { builds = 0, fleetReads = 0, fleetUpdates = 0, componentReads = 0 }
local function state(value, reactive, sync)
	return { old = function() return value end, get = function() return value end,
		set = function(self, v)
			if reactive and value ~= v then observed.dirty = true end
			if sync then sync(v) end
			value = v
		end }
end
local hooks, cursor = {}, 0
local function useHook(initial, reactive)
	cursor = cursor + 1
	hooks[cursor] = hooks[cursor] or state(initial, reactive)
	return hooks[cursor]
end
local timer, step, editTarget, onOpen, onUnmount
local react = {
	RegisterRecipe = function(name, fn) return fn end,
	GetRecipeName = function(fn) if fn == entry then return "LineAndDepotListEntry" end end,
	useRef = useHook,
	useState = function(initial) return useHook(initial, true) end,
	setStyleClasses = function(...)
		local names = {}
		for i = 1, select("#", ...) do
			local name = select(i, ...)
			if name ~= nil then names[#names + 1] = tostring(name) end
		end
		observed.appliedClasses = table.concat(names, ",")
	end,
	onStepTimer = function(fn) timer = fn end,
	onStep = function(fn) step = fn end,
	onUnmount = function(fn) onUnmount = fn end,
	onEvent = function(name, fn)
		if name == "openVehicleManager" then onOpen = fn end
	end,
}
local lines = {
	[1] = { pax=true, town=10, townName="York", vehicle="Bus" },
	[2] = { pax=true, town=10, townName="York", vehicle="Bus" },
	[3] = { pax=false, intercity=true, town=10, townName="York", vehicle="Truck", cargo="Coal" },
	[4] = { pax=true, intercity=true, town=11, townName="Zurich", vehicle="Bus" },
	[5] = { pax=true, town=11, townName="Zurich", vehicle="Bus" },
}
local names, selected, unselected, controls = {}, {}, {}, {}
local selectedDepots = {}
local fleetSizes = {}
for id in pairs(lines) do fleetSizes[id] = 1 end
local function fleetForLine(id)
	if observed.failedLine == id then error("vehicle read failed") end
	local fleet = {}
	for i = 1, fleetSizes[id] or 0 do fleet[i] = id * 100 + i end
	return fleet
end
local function updateFleet(ids)
	observed.fleetUpdates = observed.fleetUpdates + 1
	observed.fleet = ids
end
local vehicleManager = { getApi = function() return {
	addVehiclesToVehicleListAndSelect = updateFleet,
	removeVehiclesFromVehicleList = function(ids)
		observed.removed = true
		updateFleet(ids)
	end,
} end }
local function vehicleMap()
	observed.fleetReads = observed.fleetReads + 1
	if observed.failMap then error("vehicle map unavailable") end
	local map = {}
	for id in pairs(fleetSizes) do map[id] = fleetForLine(id) end
	return map
end
local function rebuildUnselected()
	unselected = {}
	for id in pairs(lines) do
		local found = false
		for _, ear in ipairs(selected) do
			if ear.entity == id then found = true break end
		end
		if not found then unselected[#unselected + 1] = { entity = id } end
	end
end
rebuildUnselected()
local selector
local player = 1
local function snapshot(withNames, withCargo)
	if observed.failBuild then error("classification unavailable") end
	observed.builds = observed.builds + 1
	observed.withNames, observed.withCargo = withNames, withCargo
	return lines
end
local modules = {
	["::/gui/main/react.lua"] = react, ["::/gui/main/builtin.lua"] = builtin,
	["/gui/slm_network.lua"] = {
		classify = function() return snapshot(false, false) end,
		classifyWithCargo = function() return snapshot(false, true) end,
		generateNames = function() return snapshot(true, false) end,
	},
}
function ug_require(path) return assert(modules[path]) end
_ = identity
log = { message = function() end, warning = error }
api = { type={ComponentType={LINE=1}, ["enum"]={Carrier={ROAD=1,TRAM=2,RAIL=3,WATER=4,AIR=5}}}, engine={
	entityExists = function(id) return id ~= 100 and id ~= observed.deleted end,
	getComponent = function(id)
		observed.componentReads = observed.componentReads + 1
		return lines[id]
	end,
	config = { getModParams = function()
		return { isnightmaredream_smart_line_namer = { line_groups=group_mode } }
	end },
	util = { getPlayer = function() return player end, getEntityName = function(id) return names[id] or tostring(id) end },
	system = { transportVehicleSystem = { getLine2VehicleMap = vehicleMap, getLineVehicles = fleetForLine } },
} }
local network
if line_count then
	local guiRequire = ug_require
	network = dofile(stand_root .. "/network.lua")
	modules["/gui/slm_network.lua"] = ug_require("/gui/slm_network.lua")
	ug_require = guiRequire
	lines = network.routes
	rebuildUnselected()
end
local env = dofile(stand_root .. "/mod_env.lua")
local function loadModule(path)
	modules[path] = assert(loadfile(content_root .. path, "t", env))()
	return modules[path]
end
loadModule("/gui/slm_log.lua")
loadModule("/gui/slm_settings.lua")
loadModule("/gui/slm_selection.lua")
loadModule("/gui/slm_group_rows.lua")
loadModule("/gui/slm_groups.lua")
local managerHooks = loadModule("/gui/slm_manager_hooks.lua")
managerHooks.install()
local rowKeys = network and network.ids or {2,1,3,4,5,99,100}
local function renderWindow()
	cursor = 0
	builtin.Window({ id = "menu.management", tool = "management", content = {} })
end
local function render(hidden, missing)
	renderWindow()
	createdColumns = {}
	observed.dirty = false
	local function filter(id) return hidden ~= "all" and api.engine.entityExists(id) and id ~= hidden end
	local params = {
		columns={builtin.ColumnDesc{recipe=entry}}, rowKeys=rowKeys,
		preferredInitialSelectionRowKey=editTarget,
		userParam={lineAndDepotListApi={
			scrollToRow = function(id, alignTop)
				observed.scrolls = observed.scrolls + 1
				observed.scrolledTo = id
				observed.alignTop = alignTop
			end,
		}, commonParams={
			vehicleManagerRef=state(vehicleManager),
			lineManagerStateRef=state({
				lineListEntitiesSelected=selected,
				lineListEntitiesUnselected=unselected,
				depotListEntitiesSelected=selectedDepots,
				depotListEntitiesUnselected={},
			}, nil, function(v)
				selected = v.lineListEntitiesSelected
				unselected = v.lineListEntitiesUnselected
				selectedDepots = v.depotListEntitiesSelected
			end),
			switchMode = function(mode) observed.switchMode = mode[1] end,
		}}, fnUserFilter=filter,
	}
	if missing then
		local common = params.userParam.commonParams
		local stateRef = common.lineManagerStateRef
		local owner = ({
			rowKeys = params, fnUserFilter = params, commonParams = params.userParam, lineAndDepotListApi = params.userParam,
			scrollToRow = params.userParam.lineAndDepotListApi, lineManagerStateRef = common,
			lineListEntitiesSelected = stateRef:get(), switchMode = common,
		})[missing]
		owner[missing] = nil
	end
	local t = builtin.DataTable({}, params)
	if missing then
		assert(t == params and t.userParam.slm == nil and t.initialSortColumn == nil)
		assert(#createdColumns == 1 and t.columns[1] == createdColumns[1] and t.columns[1].recipe == entry)
		assert(t.rowKeys == rowKeys or missing == "rowKeys")
		assert(t.fnUserFilter == filter or missing == "fnUserFilter")
		return t
	end
	local toolbar = t.children[1]
	assert(toolbar.orientation == builtin.type.Orientation.Horizontal and #t.children == 2)
	selector = toolbar.children[1]
	assert(selector.meta.tooltip == "Group by")
	observed.mode = selector.value
	observed.options = {}
	for i, item in ipairs(selector.items) do
		observed.options[i] = {value=item.value, label=item.content.text}
	end
	controls = {table.unpack(toolbar.children, 2)}
	observed.controlCount = #controls
	observed.controlLabels = {}
	observed.controlTooltips = {}
	for i, control in ipairs(controls) do
		observed.controlLabels[i] = control.content.text or control.meta.id
		if control.meta.tooltip then observed.controlTooltips[control.meta.id] = control.meta.tooltip end
	end
	t = t.children[#t.children]
	assert(#createdColumns == 1 and createdColumns[1] == t.columns[1], "Unattached line manager column")
	observed.originalRenderer = t.columns[1].recipe == entry
	observed.originalFilter = t.fnUserFilter == filter
	observed.groupingEnabled = t.userParam.slm ~= nil
	if observed.groupingEnabled then
		local tree = t.userParam.slm:get().tree
		if tree ~= observed.lastTree then
			observed.treeBuilds = (observed.treeBuilds or 0) + 1
			observed.lastTree = tree
		end
	end
	observed.sort = t.initialSortColumn
	observed.rowKeys = t.rowKeys
	local rank = t.columns[1].getCompareValue
	if rank then table.sort(t.rowKeys, function(a,b) return rank(a) < rank(b) end) end
	if step then step() end
	if observed.dirty then renderWindow() end
	return t
end
local retained = {}
local function row(t, index)
	if t.columns[1].recipe == entry then
		local id = t.rowKeys[index]
		if api.engine.entityExists(id) and (not t.fnUserFilter or t.fnUserFilter(id)) then return id end
		return nil
	end
	local key = t.rowKeys[index]
	if key < 0 and retained[key] then return retained[key] end
	local cell = t.columns[1].recipe({rowKey=key,userParam=t.userParam})
	if key < 0 then retained[key] = cell end
	return cell
end
return {
	network = network,
	window = builtin.Window,
	reinstall = function()
		local window, column, dataTable = builtin.Window, builtin.ColumnDesc, builtin.DataTable
		managerHooks.install()
		return window == builtin.Window and column == builtin.ColumnDesc and dataTable == builtin.DataTable
	end,
	failBuild = function()
		observed.failBuild = true
		log.warning = function(message) observed.warning = message end
	end,
	captureLog = function()
		local entries = {}
		log.warning = function(text) entries[#entries + 1] = "warning: " .. text end
		log.message = function(text) entries[#entries + 1] = "message: " .. text end
		return entries
	end,
	addDepot = function(id) table.insert(rowKeys, id) end,
	selectDepot = function(id) selectedDepots = {{entity=id}} end,
	selectedDepots = function() return selectedDepots end,
	replaceRow = function(index, id) rowKeys[index] = id end,
	setVehicles = function(id, count) fleetSizes[id] = count end,
	failVehicleRead = function(id)
		observed.failedLine = id
		log.warning = function(message) observed.warning = message end
	end,
	render = render, row = row, lines = lines, names = names,
	observed = observed, selected = selected,
	switchPlayer = function(id) player = id end,
	disableSettings = function() api.engine.config.getModParams = nil end,
	selectLine = function(id)
		selected[#selected+1] = {entity=id}
		for i, ear in ipairs(unselected) do
			if ear.entity == id then table.remove(unselected, i) break end
		end
	end,
	clearSelection = function()
		selected, unselected, selectedDepots = {}, {}, {}
		rebuildUnselected()
	end,
	selectedLineIds = function()
		local ids = {}
		for _, ear in ipairs(selected) do ids[#ids + 1] = ear.entity end
		table.sort(ids)
		return ids
	end,
	editLine = function(id)
		if onOpen then onOpen("openVehicleManager", {openWithLineEntity=id}) end
		if editTarget ~= id then observed.dirty = true end
		editTarget = id
		selected = {{entity=id}}
		rebuildUnselected()
		observed.scrolls, observed.scrolledTo = 0, nil
	end,
	choose = function(label)
		for _, item in ipairs(selector.items) do
			if item.content.text == label then
				selector.onValueChange(item.value)
				return
			end
		end
		error("Missing grouping: " .. label)
	end,
	controlClick = function(label)
		for _, control in ipairs(controls) do
			if control.content.text == label or control.meta.id == label then return control.onClick end
		end
		error("Missing control: " .. label)
	end,
	unmount = function()
		if onUnmount then onUnmount() end
		onUnmount = nil
		retained = {}
		hooks, timer, step, editTarget, onOpen = {}, nil, nil, nil, nil
		selected, unselected, selectedDepots = {}, {}, {}
		rebuildUnselected()
	end,
	refresh = function() timer() end,
	unrelated = function(withRef)
		local first, second = {}, {recipe=entry}
		local userParam, columns = {}, {builtin.ColumnDesc(first), builtin.ColumnDesc(second)}
		local params = { userParam = userParam, columns = columns }
		local result
		if withRef then
			result = builtin.DataTable({}, params)
		else
			result = builtin.DataTable(params)
		end
		local function size(t)
			local count = 0
			for _ in pairs(t) do count = count + 1 end
			return count
		end
		return result == params and size(params) == 2
			and params.userParam == userParam and next(userParam) == nil
			and params.columns == columns and size(columns) == 2
			and columns[1] == first and next(first) == nil
			and columns[2] == second and size(second) == 1 and second.recipe == entry
	end,
}
