local react = ug_require "::/gui/main/react.lua"
local builtin = ug_require "::/gui/main/builtin.lua"
local groupRows = ug_require "/gui/slm_group_rows.lua"
local settings = ug_require "/gui/slm_settings.lua"
local report = ug_require("/gui/slm_log.lua").report

local Mode = settings.Mode
local REFRESH_SECONDS = 3
local sessionModes = {}
local ICONS = {
	check = "::/gui/entity_window/icons/circle_check@2x.tga",
	vehicles = "::/gui/entity_window/icons/relation_vehicle_train_bus@2x.tga",
	stops = "::/gui/entity_window/icons/building_stations@2x.tga",
	expand = "::/gui/entity_window/icons/expand@2x.tga",
	collapse = "::/gui/entity_window/icons/collapse@2x.tga",
}
local options = {
	{ mode = Mode.VEHICLE, label = "By vehicle" },
	{ mode = Mode.TOWN, label = "By town" },
	{ mode = Mode.SERVICE, label = "By service" },
	{ mode = Mode.CARGO, label = "By cargo" },
	{ mode = Mode.OFF, label = "No grouping" },
}

local function selector(mode, selectMode)
	local items = {}
	for index, option in ipairs(options) do
		items[index] = builtin.ComboBoxItem{
			value = option.mode,
			content = builtin.TextView{ text = _(option.label) },
		}
	end
	return builtin.ComboBox{
		meta = { class = "slm-group-mode", tooltip = _("Group by") },
		items = items,
		value = mode,
		compact = true,
		onValueChange = selectMode,
	}
end

local function button(text, click)
	return builtin.Button{
		meta = { class = "slm-group" },
		content = builtin.TextView{ text = text, tooltipWhenClipped = text },
		onClick = click,
	}
end

local function iconButton(id, image, tooltip, click)
	return builtin.Button{
		meta = { class = "slm-icon", id = id, tooltip = tooltip },
		content = builtin.ImageView{ path = image, scaling = builtin.type.ImageViewScaling.AutoFit },
		onClick = click,
	}
end

local function toggleControl(sections, key, image, hideLabel, showLabel)
	local tooltip = sections[key]:old() and showLabel or hideLabel
	return iconButton("toggle-" .. key, image, tooltip, function()
		local state = sections[key]
		if state then state:set(not state:old()) end
	end)
end

local function toolbar(mode, selectMode, setAll, allOpen, sections)
	local controls = { selector(mode, selectMode) }
	if setAll then
		controls[2] = iconButton("toggle-all",
			allOpen and ICONS.collapse or ICONS.expand,
			allOpen and _("Collapse all") or _("Expand all"),
			function() setAll(not allOpen) end)
	end
	if sections then
		controls[#controls + 1] = toggleControl(sections, "vehicles", ICONS.vehicles, _("Hide vehicles"), _("Show vehicles"))
		controls[#controls + 1] = toggleControl(sections, "stops", ICONS.stops, _("Hide stops"), _("Show stops"))
	end
	return builtin.BoxLayout{
		meta = { class = "slm-group-toolbar" },
		orientation = builtin.type.Orientation.Horizontal,
		children = controls,
	}
end

local sectionToggles = react.RegisterRecipe("SlmSectionToggles", function(p)
	local sections = react.useRef({}):get()
	local vehicles = react.useState(false)
	local stops = react.useState(false)
	local oneLine = react.useState(false)
	sections.vehicles, sections.stops, sections.oneLine = vehicles, stops, oneLine
	react.onUnmount(p.bind(sections))
	local classes = {}
	if vehicles:old() and not oneLine:old() then classes[#classes + 1] = "slm-hide-vehicles" end
	if stops:old() and not oneLine:old() then classes[#classes + 1] = "slm-hide-stops" end
	if #classes > 0 then react.setStyleClasses(table.unpack(classes))
	else react.setStyleClasses(nil) end
	return builtin.BoxLayout{
		orientation = builtin.type.Orientation.Vertical,
		children = { p.content },
	}
end)

local cell = react.RegisterRecipe("SmartLineGroupCell", function(params)
	local cache = params.userParam.slm:get()
	local header = cache.headers[params.rowKey]
	if header then
		local function dispatch(action)
			local current = cache.headers[params.rowKey]
			if current and current[action] then current[action]() end
		end
		local children = { button(header.text, function() dispatch("click") end) }
		if header.select then
			children[#children + 1] = builtin.Button{
				meta = { class = "slm-group-select", tooltip = _("Select all") },
				content = builtin.ImageView{ path = ICONS.check, scaling = builtin.type.ImageViewScaling.AutoFit },
				onClick = function() dispatch("select") end,
			}
		end
		return builtin.BoxLayout{
			orientation = builtin.type.Orientation.Horizontal,
			children = children,
		}
	end
	if params.rowKey < 0 then return builtin.BoxLayout{ children = {} } end

	local entry = cache.entry({
		rowKey = params.rowKey,
		colKey = params.colKey,
		userParam = params.userParam,
	})
	return builtin.BoxLayout{ children = { entry } }
end)

local function applyGrouping(params, cacheRef, mode, player, redraw)
	local cache = cacheRef:get()
	local ok, rows, headers, setAll, allOpen = pcall(groupRows.build, params, cache, mode, player, redraw)
	report("Line grouping", ok, rows)
	cache.failed = not ok
	if not ok then return nil end
	cache.headers = headers

	local position = {}
	for index, id in ipairs(rows) do position[id] = index end
	params.meta = { localKey = "slm-table-" .. mode }
	params.userParam.slm = cacheRef
	params.rowKeys = rows
	params.fnUserFilter = nil
	params.initialSortColumn = { 1, true }
	return setAll, {
		name = _("Line groups"),
		recipe = cell,
		weight = 1.0,
		getCompareValue = function(id) return position[id] or 0 end,
	}, allOpen
end

local function managerSelection(params)
	assert(type(params.rowKeys) == "table", "missing rowKeys")
	assert(type(params.fnUserFilter) == "function", "missing fnUserFilter")
	local user = assert(params.userParam, "missing userParam")
	local list = assert(user.lineAndDepotListApi, "missing lineAndDepotListApi")
	assert(type(list.scrollToRow) == "function", "missing scrollToRow")
	local common = assert(user.commonParams, "missing commonParams")
	assert(type(common.switchMode) == "function", "missing switchMode")
	local ref = assert(common.lineManagerStateRef, "missing lineManagerStateRef")
	assert(type(ref.set) == "function", "missing lineManagerStateRef.set")
	local manager = ref:get()
	assert(type(manager.lineListEntitiesSelected) == "table", "missing lineListEntitiesSelected")
	assert(type(manager.lineListEntitiesUnselected) == "table", "missing lineListEntitiesUnselected")
	return #manager.lineListEntitiesSelected == 1
end

local function prepareList(entry, params, sections)
	local compatible, oneLine = pcall(managerSelection, params)
	report("Manager list", compatible, oneLine)
	local player = api.engine.util.getPlayer()
	local mode = compatible and (sessionModes[player] or settings.groupingMode()) or Mode.OFF
	if sections then
		if not compatible then oneLine = true end
		if sections.oneLine:old() ~= oneLine then sections.oneLine:set(oneLine) end
	end
	local refresh = react.useState(false)
	local cacheRef = react.useRef(nil)
	if not cacheRef:get() then
		cacheRef:set({ serial = -1, keys = {}, entry = entry })
	end
	local function redraw()
		refresh:set(not refresh:old())
	end
	local function invalidate()
		cacheRef:get().key = nil
		redraw()
	end
	react.onStepTimer(function()
		if mode ~= Mode.OFF then invalidate() end
	end, REFRESH_SECONDS, false)
	react.onEvent("openVehicleManager", function(_, event)
		local cache = cacheRef:get()
		local target = event and (event.openWithLineEntity or event.openWithDepotEntity)
		if mode ~= Mode.OFF and target and target == cache.editTarget then
			cache.revealed = false
			redraw()
		end
	end)
	react.onStep(function()
		local cache = cacheRef:get()
		local target = cache.scrollTo
		if not target then return end
		cache.scrollTo = nil
		if mode ~= Mode.OFF and not cache.failed and target == params.preferredInitialSelectionRowKey then
			params.userParam.lineAndDepotListApi.scrollToRow(target, true)
		end
	end)

	if not compatible then
		cacheRef:get().key = nil
		return nil
	end

	local function selectMode(value)
		sessionModes[player] = value
		invalidate()
	end
	local setAll, column, allOpen
	if mode ~= Mode.OFF then
		setAll, column, allOpen = applyGrouping(params, cacheRef, mode, player, redraw)
	end
	return toolbar(mode, selectMode, setAll, allOpen, sections), column
end

return { sectionToggles = sectionToggles, prepareList = prepareList }
