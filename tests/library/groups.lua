-- Minimal TF3 table and state hooks. The mod supplies the actual cell renderer.
local function identity(v) return v end
local function entry(params) return params.rowKey end
local builtin = {
	type = { Orientation = { Horizontal = 1, Vertical = 2 } },
	Window = function(...) return ... end,
	ColumnDesc = identity, DataTable = function(ref, params) return params or ref end,
	Button = identity, TextView = identity, BoxLayout = identity,
	ComboBox = identity, ComboBoxItem = identity,
}
local observed = { builds = 0 }
local function state(value, reactive)
	return { old = function() return value end, get = function() return value end,
		set = function(self, v)
			if reactive and value ~= v then observed.dirty = true end
			value = v
		end }
end
local hooks, cursor = {}, 0
local function useHook(initial, reactive)
	cursor = cursor + 1
	hooks[cursor] = hooks[cursor] or state(initial, reactive)
	return hooks[cursor]
end
local timer, step, editTarget, onOpen
local react = {
	RegisterRecipe = function(name, fn) return fn end,
	GetRecipeName = function(fn) if fn == entry then return "LineAndDepotListEntry" end end,
	useRef = useHook,
	useState = function(initial) return useHook(initial, true) end,
	onStepTimer = function(fn) timer = fn end,
	onStep = function(fn) step = fn end,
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
local names, selected, controls = {}, {}, {}
local selector
local player = 1
local function snapshot(withNames, withCargo)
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
	entityExists = function(id) return id ~= 100 end,
	getComponent = function(id) return lines[id] end,
	config = { getModParams = function()
		return { isnightmaredream_smart_line_namer = { line_groups=group_mode } }
	end },
	util = { getPlayer = function() return player end, getEntityName = function(id) return names[id] or tostring(id) end },
} }
modules["/gui/slm_settings.lua"] = dofile(content_root .. "/gui/slm_settings.lua")
modules["/gui/slm_group_rows.lua"] = dofile(content_root .. "/gui/slm_group_rows.lua")
dofile(content_root .. "/gui/slm_groups.lua").install()
local rowKeys = {2,1,3,4,5,99,100}
local function render(hidden)
	cursor = 0
	observed.dirty = false
	local function filter(id) return id ~= hidden end
	local t = builtin.DataTable({}, {
		columns={builtin.ColumnDesc{recipe=entry}}, rowKeys=rowKeys,
		preferredInitialSelectionRowKey=editTarget,
		userParam={lineAndDepotListApi={
			scrollToRow = function(id, alignTop)
				observed.scrolls = observed.scrolls + 1
				observed.scrolledTo = id
				observed.alignTop = alignTop
			end,
		}, commonParams={
			lineManagerStateRef=state({lineListEntitiesSelected=selected}),
		}}, fnUserFilter=filter,
	})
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
	t = t.children[#t.children]
	observed.originalRenderer = t.columns[1].recipe == entry
	observed.originalFilter = t.fnUserFilter == filter
	observed.groupingEnabled = t.userParam.slm ~= nil
	observed.sort = t.initialSortColumn
	observed.rowKeys = t.rowKeys
	local rank = t.columns[1].getCompareValue
	if rank then table.sort(t.rowKeys, function(a,b) return rank(a) < rank(b) end) end
	if step then step() end
	return t
end
local function row(t, index)
	if t.columns[1].recipe == entry then
		local id = t.rowKeys[index]
		if api.engine.entityExists(id) and (not t.fnUserFilter or t.fnUserFilter(id)) then return id end
		return nil
	end
	return t.columns[1].recipe({rowKey=t.rowKeys[index],userParam=t.userParam}).children[1]
end
return {
	window = builtin.Window,
	addDepot = function(id) table.insert(rowKeys, id) end,
	render = render, row = row, lines = lines, names = names,
	observed = observed, selected = selected,
	switchPlayer = function(id) player = id end,
	disableSettings = function() api.engine.config.getModParams = nil end,
	selectLine = function(id) selected[#selected+1] = {entity=id} end,
	editLine = function(id)
		if onOpen then onOpen("openVehicleManager", {openWithLineEntity=id}) end
		editTarget = id
		selected = {{entity=id}}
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
	press = function(label)
		for _, control in ipairs(controls) do
			if control.content.text == label then control.onClick(); return end
		end
		error("Missing control: " .. label)
	end,
	unmount = function()
		hooks, timer, step, editTarget, onOpen = {}, nil, nil, nil, nil
	end,
	refresh = function() timer() end,
	unrelated = function(withRef)
		-- Other tables must reach TF3 unchanged: same object, same fields.
		local params = { userParam = {} }
		local before = {}
		for key, value in pairs(params) do before[key] = value end
		local result = withRef and builtin.DataTable({}, params) or builtin.DataTable(params)
		if result ~= params then return false end
		local count = 0
		for key, value in pairs(params) do
			count = count + 1
			if before[key] ~= value then return false end
		end
		return count == 1
	end,
}
