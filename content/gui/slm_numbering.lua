local function existingNumber(name, labels)
	if not name then return end
	local scope, start = name:match("^(.-) · ()")
	if not start then scope, start = name:match("^(.-) [:|] ()") end
	local label, digits, tail = name:match("^([^%d]+)(%d%d+)(.*)$", start or 1)
	if not label or not labels[label] or (tail ~= "" and not tail:match("^: ") and not tail:match("^ [:|] ")
		and not tail:match("^ — ") and not tail:match("^ %(")) then return end
	local number = tonumber(digits)
	if number and number > 0 and number <= 2147483647 then return number, labels[label], scope end
end

local function routeNumbers(byId, names, vehicleCodes)
	local labels, series, numbers = {}, {}, {}
	local intercity = _("Intercity")
	for vehicle, code in pairs(vehicleCodes) do
		labels[_(vehicle) .. " "], labels[code] = vehicle, vehicle
	end
	for id, info in pairs(byId) do
		local scope = info.intercity and "intercity" or tostring(info.town)
		local key = scope .. ":" .. info.vehicle
		local ids = series[key] or {}
		ids[#ids + 1] = id
		series[key] = ids
	end
	for _, ids in pairs(series) do
		table.sort(ids)
		local used, transfers = {}, {}
		for _, id in ipairs(ids) do
			local number, vehicle, scope = existingNumber(names[id], labels)
			if number and not used[number] then
				local info = byId[id]
				if vehicle == info.vehicle and scope == (info.intercity and intercity or info.townName) then
					numbers[id], used[number] = number, true
				else
					transfers[id] = number
				end
			end
		end
		for _, id in ipairs(ids) do
			local number = transfers[id]
			if number and not used[number] then numbers[id], used[number] = number, true end
		end
		local nextNumber = 1
		for _, id in ipairs(ids) do
			if not numbers[id] then
				while used[nextNumber] do nextNumber = nextNumber + 1 end
				numbers[id] = nextNumber
				nextNumber = nextNumber + 1
			end
		end
	end
	return numbers
end

return { routeNumbers = routeNumbers }
