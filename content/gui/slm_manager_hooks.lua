-- Keep TF3's builtins and private manager identifiers in one place.
local react = ug_require "::/gui/main/react.lua"
local builtin = ug_require "::/gui/main/builtin.lua"
local groups = ug_require "/gui/slm_groups.lua"

local installed = false
local function install()
	if installed then return end
	local nativeWindow = builtin.Window
	local nativeColumn, nativeTable = builtin.ColumnDesc, builtin.DataTable
	-- TF3 mounts a single management window. Its list renders independently.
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
			-- A full title bar gives the player a drag handle above the search field.
			params.compact = false
			params.title = _("Line Manager")
			params.movable = true
			params.resizable = true
			params.content = groups.sectionToggles{ content = params.content, bind = bindSections }
		end
		return nativeWindow(...)
	end

	-- Defer the line column until we know which recipe the table will mount.
	-- TF3 tracks every ColumnDesc call, including discarded columns.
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
				if params and #columns == 1 and type(params.userParam) == "table"
					and params.userParam.lineAndDepotListApi and params.fnUserFilter then
					local toolbar, grouped = groups.prepareList(column.recipe, params, activeSections)
					columns[i] = nativeColumn(grouped or column)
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
