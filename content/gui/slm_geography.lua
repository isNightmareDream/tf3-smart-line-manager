local MIN_CENTER_RADIUS = 400
local CENTER_SHARE = 0.25
local SECTOR_EDGE = math.tan(math.pi / 8)
-- Compactness is 1 for a circle and approaches 0 for a straight line.
local MIN_DIRECTION_COMPACTNESS = 0.05
local MIN_IMPLICIT_COMPACTNESS = 0.55
local MAX_IMPLICIT_LEG_SHARE = 0.4
local M = {}

function M.position(entity)
	local ok, volume = pcall(api.engine.getComponent, entity, api.type.ComponentType.BOUNDING_VOLUME)
	local box = ok and volume and volume.bbox
	if not box or not box.min or not box.max then return nil, nil end
	return (box.min.x + box.max.x) / 2, (box.min.y + box.max.y) / 2
end

function M.stopPosition(stop)
	if not stop.positionChecked then
		stop.x, stop.y = M.position(stop.sg)
		stop.positionChecked = true
	end
	return stop.x, stop.y
end

function M.centerRadius(farthestDistance)
	return math.max(MIN_CENTER_RADIUS, farthestDistance * CENTER_SHARE)
end

function M.direction(dx, dy)
	local x, y = math.abs(dx), math.abs(dy)
	if y <= x * SECTOR_EDGE then return dx > 0 and "East" or "West" end
	if x <= y * SECTOR_EDGE then return dy > 0 and "North" or "South" end
	if dy > 0 then return dx > 0 and "Northeast" or "Northwest" end
	return dx > 0 and "Southeast" or "Southwest"
end

-- Signed area gives orientation. For an implicit closing leg, require a
-- compact circuit. Compare all legs equally, regardless of starting stop.
function M.loopDirection(stops)
	local explicit = stops[1].sg == stops[#stops].sg
	local count = explicit and #stops - 1 or #stops
	if count < 3 then return nil end
	local area, perimeter, longest = 0, 0, 0
	local firstX, firstY = M.stopPosition(stops[1])
	if not firstX then return nil end
	local x, y = firstX, firstY
	for i = 2, count + 1 do
		local nx, ny = firstX, firstY
		if i <= count then nx, ny = M.stopPosition(stops[i]) end
		if not nx then return nil end
		local length = math.sqrt((nx - x)^2 + (ny - y)^2)
		longest = math.max(longest, length)
		perimeter = perimeter + length
		area = area + x * ny - nx * y
		x, y = nx, ny
	end
	if perimeter == 0 then return nil end
	area = area / 2
	local compactness = 4 * math.pi * math.abs(area) / perimeter^2
	if compactness < MIN_DIRECTION_COMPACTNESS then return nil end
	if not explicit then
		if longest > perimeter * MAX_IMPLICIT_LEG_SHARE then return nil end
		if compactness < MIN_IMPLICIT_COMPACTNESS then return nil end
	end
	return area > 0 and "↺" or "↻"
end

return M
