-- Minimal TF3 table and state hooks. The mod supplies the actual cell renderer.
local function identity(v) return v end
local function entry(params) return params.rowKey end
local builtin = {
	ColumnDesc = identity, DataTable = function(ref, params) return params or ref end,
	Button = identity, TextView = identity, BoxLayout = identity,
}
local function state(value)
	return { old = function() return value end, get = function() return value end,
		set = function(self, v) value = v end }
end
local hooks, cursor = {}, 0
local function useHook(initial)
	cursor = cursor + 1
	hooks[cursor] = hooks[cursor] or state(initial)
	return hooks[cursor]
end
local cache, refresh
local timer
local react = {
	RegisterRecipe = function(name, fn) return fn end,
	GetRecipeName = function(fn) if fn == entry then return "LineAndDepotListEntry" end end,
	useRef = function(initial) cache = useHook(initial); return cache end,
	useState = function(initial)
		local hook = useHook(initial)
		if initial == false then refresh = hook end
		return hook
	end,
	onStepTimer = function(fn) timer = fn end,
}
local lines = {
	[1] = { pax=true, town=10, townName="York", carrier=1 },
	[2] = { pax=true, town=10, townName="York", carrier=1 },
	[3] = { pax=false, intercity=true, town=10, townName="York", carrier=1 },
	[4] = { pax=true, intercity=true, town=11, townName="Zurich", carrier=1 },
	[5] = { pax=true, town=11, townName="Zurich", carrier=1 },
}
local modules = {
	["::/gui/main/react.lua"] = react, ["::/gui/main/builtin.lua"] = builtin,
	["/gui/slm_network.lua"] = { build = function() return lines end },
}
function ug_require(path) return assert(modules[path]) end
_ = identity
log = { message = function() end, warning = error }
api = { type={ComponentType={LINE=1}, ["enum"]={Carrier={ROAD=1,TRAM=2,RAIL=3,WATER=4,AIR=5}}}, engine={
	entityExists = function(id) return id ~= 100 end,
	getComponent = function(id) assert(id ~= 100); return lines[id] end,
	util = { getEntityName = tostring },
} }
dofile(content_root .. "/gui/slm_groups.lua").install()
local function render(hidden)
	cursor = 0
	local t = builtin.DataTable({}, {
		columns={builtin.ColumnDesc{recipe=entry}}, rowKeys={2,1,3,4,5,99,100},
		userParam={lineAndDepotListApi={}}, fnUserFilter=function(id) return id ~= hidden end,
	})
	assert(t.initialSortColumn[1] == 1 and t.initialSortColumn[2])
	local rank = t.columns[1].getCompareValue
	table.sort(t.rowKeys, function(a,b) return rank(a) < rank(b) end)
	return t
end
local function row(t, index)
	return t.columns[1].recipe({rowKey=t.rowKeys[index],userParam=t.userParam}).children[1]
end
return {
	render = render, row = row, lines = lines,
	unmount = function()
		hooks, cache, refresh, timer = {}, nil, nil, nil
	end,
	refresh = function()
		local before = refresh:old()
		timer()
		return refresh:old() ~= before and cache:get().key == nil
	end,
	unrelated = function()
		local other = { userParam={} }
		return builtin.DataTable(other) == other and builtin.DataTable({}, other) == other
	end,
}
