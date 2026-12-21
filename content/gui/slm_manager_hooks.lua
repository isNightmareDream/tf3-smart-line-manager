local react = ug_require "::/gui/main/react.lua"
local builtin = ug_require "::/gui/main/builtin.lua"
local groups = ug_require "/gui/slm_groups.lua"
local report = ug_require("/gui/slm_log.lua").report

local installed = false
local function install()
	if installed then return end
	local nativeWindow = builtin.Window
	local nativeColumn, nativeTable = builtin.ColumnDesc, builtin.DataTable
	assert(nativeWindow and nativeColumn and nativeTable and react.GetRecipeName, "Missing manager GUI functions")
	local activeSections
	local function bindSections(sections)
		activeSections = sections
		return function()
			if activeSections == sections then activeSections = nil end
			sections.vehicles, sections.stops, sections.oneLine = nil, nil, nil
		end
	end
	builtin.Window = function(...)
		local params = ...
		if type(params) == "table" and params.id == "menu.management" then
			local compatible = params.tool == "management" and params.content ~= nil
			report("Manager window", compatible, params.content == nil and "missing content" or "unexpected tool")
			if not compatible then return nativeWindow(...) end
			params.compact = false
			params.title = _("Line Manager")
			params.movable = true
			params.resizable = true
			params.content = groups.sectionToggles{ content = params.content, bind = bindSections }
		end
		return nativeWindow(...)
	end

	local deferred = {}
	builtin.ColumnDesc = function(...)
		local desc = ...
		if type(desc) == "table" and desc.recipe and react.GetRecipeName(desc.recipe) == "LineAndDepotListEntry" then
			return { [deferred] = desc }
		end
		return nativeColumn(...)
	end
	builtin.DataTable = function(...)
		local ref, params = ...
		local props = params or ref
		local columns = type(props) == "table" and props.columns
		if type(columns) ~= "table" then return nativeTable(...) end
		for i, item in ipairs(columns) do
			local column = type(item) == "table" and item[deferred]
			if column then
				if params and #columns == 1 and activeSections then
					local toolbar, grouped = groups.prepareList(column.recipe, params, activeSections)
					columns[i] = nativeColumn(grouped or column)
					if not toolbar then return nativeTable(...) end
					return builtin.BoxLayout{
						orientation = builtin.type.Orientation.Vertical,
						children = { toolbar, nativeTable(ref, params) },
					}
				end
				columns[i] = nativeColumn(column)
			end
		end
		return nativeTable(...)
	end
	installed = true
end

return { install = install }
