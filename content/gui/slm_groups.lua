-- Adapt TF3's line table. Grouping and row order live in slm_group_rows.lua.
local react = ug_require "::/gui/main/react.lua"
local builtin = ug_require "::/gui/main/builtin.lua"
local groupRows = ug_require "/gui/slm_group_rows.lua"
local settings = ug_require "/gui/slm_settings.lua"

local Mode = settings.Mode
local REFRESH_SECONDS = 3
local sessionModes = {}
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

local function toolbar(mode, selectMode, setAll)
	local controls = { selector(mode, selectMode) }
	if setAll then
		controls[2] = button(_("Expand all"), function() setAll(true) end)
		controls[3] = button(_("Collapse all"), function() setAll(false) end)
	end
	return builtin.BoxLayout{
		meta = { class = "slm-group-toolbar" },
		orientation = builtin.type.Orientation.Horizontal,
		children = controls,
	}
end

-- Existing cells retain userParam, so read the latest headers through a stable ref.
local cell = react.RegisterRecipe("SmartLineGroupCell", function(params)
	local cache = params.userParam.slm:get()
	local header = cache.headers[params.rowKey]
	if header then
		return builtin.BoxLayout{ children = { button(header.text, header.click) } }
	end
	if params.rowKey < 0 then return builtin.BoxLayout{ children = {} } end

	local entry = cache.entry({
		rowKey = params.rowKey,
		colKey = params.colKey,
		userParam = params.userParam,
	})
	return builtin.BoxLayout{ children = { entry } }
end)

local nativeColumn, nativeTable
local function applyGrouping(params, cacheRef, mode, player, redraw)
	local cache = cacheRef:get()
	local ok, rows, headers, setAll = pcall(groupRows.build, params, cache, mode, player, redraw)
	if not ok then
		if not cache.failed then log.warning("[SLM] Keeping vanilla rows: " .. tostring(rows)) end
		cache.failed = true
		return nil
	end
	cache.failed = false
	cache.headers = headers

	-- Native sorting by row key would put every negative header before every line.
	local position = {}
	for index, id in ipairs(rows) do position[id] = index end
	params.meta = { localKey = "slm-table-" .. mode }
	params.userParam.slm = cacheRef
	params.rowKeys = rows
	params.fnUserFilter = nil
	params.initialSortColumn = { 1, true }
	params.columns = { nativeColumn{
		name = _("Line groups"),
		recipe = cell,
		weight = 1.0,
		getCompareValue = function(id) return position[id] or 0 end,
	} }
	return setAll
end

local function lineManager(entry, ref, params)
	local player = api.engine.util.getPlayer()
	local mode = sessionModes[player] or settings.groupingMode()
	-- Keep the hook order unchanged even when switching to the native list.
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
	-- Reopening the same line or depot leaves the native selection key unchanged.
	react.onEvent("openVehicleManager", function(_, event)
		local cache = cacheRef:get()
		local target = event and (event.openWithLineEntity or event.openWithDepotEntity)
		if mode ~= Mode.OFF and target and target == cache.editTarget then
			cache.revealed = false
			redraw()
		end
	end)
	-- The native table ref is ready only after the expanded rows are mounted.
	react.onStep(function()
		local cache = cacheRef:get()
		local target = cache.scrollTo
		if not target then return end
		cache.scrollTo = nil
		if mode ~= Mode.OFF and not cache.failed and target == params.preferredInitialSelectionRowKey then
			params.userParam.lineAndDepotListApi.scrollToRow(target, true)
		end
	end)

	local function selectMode(value)
		sessionModes[player] = value
		invalidate()
	end
	local setAll
	if mode ~= Mode.OFF then
		setAll = applyGrouping(params, cacheRef, mode, player, redraw)
	end
	return builtin.BoxLayout{
		orientation = builtin.type.Orientation.Vertical,
		children = { toolbar(mode, selectMode, setAll), nativeTable(ref, params) },
	}
end

local function install()
	if nativeTable then return end
	nativeColumn, nativeTable = builtin.ColumnDesc, builtin.DataTable
	local nativeWindow = builtin.Window
	builtin.Window = function(...)
		local params = ...
		if type(params) == "table" and params.id == "menu.management" then
			-- A full title bar gives the player a drag handle above the search field.
			params.compact = false
			params.title = _("Line Manager")
			params.movable = true
			params.resizable = true
		end
		return nativeWindow(...)
	end

	local originalEntry
	-- TF3 keeps the line recipe file-local. Capture it when its column is built.
	builtin.ColumnDesc = function(...)
		local desc = ...
		if type(desc) == "table" and desc.recipe and react.GetRecipeName(desc.recipe) == "LineAndDepotListEntry" then
			originalEntry = desc.recipe
		end
		return nativeColumn(...)
	end
	builtin.DataTable = function(...)
		local ref, params = ...
		if not originalEntry or type(params) ~= "table" or type(params.userParam) ~= "table"
			or not params.userParam.lineAndDepotListApi or not params.fnUserFilter then
			return nativeTable(...)
		end
		return lineManager(originalEntry, ref, params)
	end
end

return { install = install }
