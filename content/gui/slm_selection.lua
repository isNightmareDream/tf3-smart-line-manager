local report = ug_require("/gui/slm_log.lua").report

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

return { counts = selectionCounts, toggleGroupLines = toggleGroupLines }
