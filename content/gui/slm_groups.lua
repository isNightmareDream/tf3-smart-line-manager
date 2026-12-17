local react = ug_require "::/gui/main/react.lua"
local builtin = ug_require "::/gui/main/builtin.lua"
local network = ug_require "/gui/slm_network.lua"

local function byLabel(a, b)
	if a.label == b.label then return a.id < b.id end
	return a.label < b.label
end

local function button(text, click)
	return builtin.Button{
		meta = { class = "slm-group" },
		content = builtin.TextView{ text = text, tooltipWhenClipped = text },
		onClick = click,
	}
end

-- A table keeps the userParam of each existing cell. Pass a stable ref and
-- give changed headers new keys so an old caption cannot survive a refresh.
local cell = react.RegisterRecipe("SmartLineGroupCell", function(params)
	local data = params.userParam.slm:get()
	local header = data.headers[params.rowKey]
	if header then
		return builtin.BoxLayout{ children = { button(header.text, header.click) } }
	end
	if params.rowKey < 0 then return builtin.BoxLayout{ children = {} } end
	return builtin.BoxLayout{ children = { data.entry({
		rowKey = params.rowKey, colKey = params.colKey, userParam = params.userParam,
	}) } }
end)

local function category(info)
	if info.pax and info.intercity then return _("Intercity") end
	local carrier = api.type["enum"].Carrier
	if info.carrier == carrier.ROAD then return info.pax and _("Buses") or _("Trucks") end
	if info.carrier == carrier.TRAM then return _("Trams") end
	if info.carrier == carrier.RAIL then return _("Trains") end
	if info.carrier == carrier.WATER then return _("Ships") end
	if info.carrier == carrier.AIR then return _("Planes") end
	return _("Unassigned")
end

local function groupRows(params, cache, expanded)
	local ids, depots = {}, {}
	for __, id in ipairs(params.rowKeys) do
		if api.engine.entityExists(id) then
			if api.engine.getComponent(id, api.type.ComponentType.LINE) then
				ids[#ids + 1] = id
			elseif params.fnUserFilter(id) then
				depots[#depots + 1] = id
			end
		end
	end
	local key = table.concat(ids, ",")
	if cache.key ~= key then
		cache.info = network.build(ids, false)
		cache.key = key
	end
	local groups, byId, names = {}, {}, {}
	for __, id in ipairs(ids) do
		if params.fnUserFilter(id) then
			local info = cache.info[id] or {}
			local label = category(info)
			local group = byId[label]
			if not group then
				group = { id = label, label = label, count = 0, towns = {}, byTown = {}, ids = {} }
				byId[label] = group
				groups[#groups + 1] = group
			end
			group.count = group.count + 1
			local target = group
			if info.pax and not info.intercity and info.carrier == api.type["enum"].Carrier.ROAD then
				local townId = info.town or "other"
				target = group.byTown[townId]
				if not target then
					target = { id = "town:" .. tostring(townId), label = info.townName or _("Unassigned"), ids = {} }
					group.byTown[townId] = target
					group.towns[#group.towns + 1] = target
				end
			end
			target.ids[#target.ids + 1] = id
			names[id] = api.engine.util.getEntityName(id) or ""
		end
	end
	table.sort(groups, byLabel)
	local rows, headers, keys = {}, {}, {}
	local function header(group, count, indent)
		local open = expanded:old()[group.id]
		local text = indent .. (open and "−  " or "+  ") .. group.label .. "  (" .. count .. ")"
		local signature = group.id .. ":" .. text
		local id = cache.keys[signature]
		if not id then
			cache.serial = cache.serial - 1
			id = cache.serial
		end
		keys[signature] = id
		headers[id] = { text = text, click = function()
			local nextState = {}
			for k, v in pairs(expanded:old()) do nextState[k] = v end
			nextState[group.id] = not nextState[group.id]
			expanded:set(nextState)
		end }
		rows[#rows + 1] = id
		return open
	end
	local function appendLines(lines)
		table.sort(lines, function(a, b)
			if names[a] == names[b] then return a < b end
			return names[a] < names[b]
		end)
		for __, line in ipairs(lines) do rows[#rows + 1] = line end
	end
	for __, group in ipairs(groups) do
		if header(group, group.count, "") then
			table.sort(group.towns, byLabel)
			for __, town in ipairs(group.towns) do
				if header(town, #town.ids, "      ") then appendLines(town.ids) end
			end
			appendLines(group.ids)
		end
	end
	cache.keys = keys
	for __, depot in ipairs(depots) do rows[#rows + 1] = depot end
	return rows, headers
end

local installed = false
local function install()
	if installed then return end
	local column, dataTable = builtin.ColumnDesc, builtin.DataTable
	local originalEntry
	-- The list and its cell are file-local in TF3. Observe the registered cell
	-- when the game constructs its column; forward all unrelated calls unchanged.
	builtin.ColumnDesc = function(...)
		local desc = ...
		if type(desc) == "table" and desc.recipe and react.GetRecipeName(desc.recipe) == "LineAndDepotListEntry" then
			originalEntry = desc.recipe
		end
		return column(...)
	end
	builtin.DataTable = function(...)
		local ref, params = ...
		if not originalEntry or type(params) ~= "table" or type(params.userParam) ~= "table"
			or not params.userParam.lineAndDepotListApi or not params.fnUserFilter then
			return dataTable(...)
		end
		local expanded = react.useState({})
		local refresh = react.useState(false)
		local cacheRef = react.useRef(nil)
		local cache = cacheRef:get()
		if not cache then
			cache = { serial = -1, keys = {}, entry = originalEntry }
			cacheRef:set(cache)
		end
		react.onStepTimer(function()
			cache.key = nil
			refresh:set(not refresh:old())
		end, 3, false)
		local ok, rows, headers = pcall(groupRows, params, cache, expanded)
		if not ok then
			if not cache.failed then log.warning("[SLM] Keeping vanilla rows: " .. tostring(rows)) end
			cache.failed = true
			return dataTable(...)
		end
		cache.failed = false
		cache.headers = headers
		params.userParam.slm = cacheRef
		params.rowKeys = rows
		params.fnUserFilter = nil
		-- Native sorting by row key would put every negative header before every line.
		local position = {}
		for i, id in ipairs(rows) do position[id] = i end
		params.initialSortColumn = { 1, true }
		params.columns = { column{
			name = _("Line groups"), recipe = cell, weight = 1.0,
			getCompareValue = function(id) return position[id] or 0 end,
		} }
		return dataTable(ref, params)
	end
	installed = true
end

return { install = install }
