-- Smart Line Manager: line colors.
--   local line of a town -> the town's hue, shade by vehicle (train darkest ... plane lightest)
--   intercity line       -> white
--   freight line         -> gray, shade by vehicle
-- White and gray are reserved, so town hues are always saturated colors.
--
-- Town hues: towns are walked in entity id order; each takes a hue that none of its
-- NEIGHBOURS nearest already-colored towns has. Hues repeat on big maps, but never
-- between neighbours. A town founded later gets the largest id, so it never changes
-- the hues of existing towns.

local M = {}

local HUE_COUNT = 12 -- 0, 30, 60, ... 330 degrees
local NEIGHBOURS = 5

local E = api.type["enum"].Carrier

-- { saturation, value } of a town hue per vehicle; all saturated, so none
-- looks white (intercity) or gray (freight).
local SHADES = {
	[E.RAIL] = { 0.90, 0.45 },
	[E.TRAM] = { 0.90, 0.62 },
	[E.ROAD] = { 0.85, 0.85 },
	[E.WATER] = { 0.65, 0.95 },
	[E.AIR] = { 0.50, 1.00 },
}

-- Freight gray per vehicle; the lightest is still far from white.
local GRAYS = {
	[E.RAIL] = 0.28,
	[E.TRAM] = 0.38,
	[E.ROAD] = 0.50,
	[E.WATER] = 0.60,
	[E.AIR] = 0.68,
}

local WHITE = { 1, 1, 1 }

local function hsv(h, s, v)
	h = (h % 360) / 60
	local i = math.floor(h)
	local f = h - i
	local p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
	if i == 0 then return { v, t, p } end
	if i == 1 then return { q, v, p } end
	if i == 2 then return { p, v, t } end
	if i == 3 then return { p, q, v } end
	if i == 4 then return { t, p, v } end
	return { v, p, q }
end

-- The caller only reads RGB values to construct a new Vec3f.
local colors, grays = {}, {}
for carrier, shade in pairs(SHADES) do
	local rgb = {}
	for h = 0, HUE_COUNT - 1 do rgb[h] = hsv(h * 360 / HUE_COUNT, shade[1], shade[2]) end
	colors[carrier] = rgb
	local g = GRAYS[carrier]
	grays[carrier] = { g, g, g }
end

local function townPos(town)
	local ok, c = pcall(api.engine.util.town.getTownDistrictCenter, town, api.type["enum"].LandUseType.COMMERCIAL)
	if ok and c then return c.x, c.y end
	local bb = api.engine.getComponent(town, api.type.ComponentType.BOUNDING_VOLUME)
	if bb and bb.bbox and bb.bbox.min and bb.bbox.max then
		return (bb.bbox.min.x + bb.bbox.max.x) / 2, (bb.bbox.min.y + bb.bbox.max.y) / 2
	end
	return 0, 0
end

local function hueDistance(a, b)
	local d = math.abs(a - b) % HUE_COUNT
	return math.min(d, HUE_COUNT - d)
end

-- town entity -> hue index (0 .. HUE_COUNT-1); rebuilt when the set of towns changes.
local townHue, townCount = {}, 0

local function closer(a, b) return a.dist < b.dist end

local function nearest(done, x, y)
	-- Keep one extra candidate to detect a tie at the cutoff.
	local near = {}
	for _, town in ipairs(done) do
		local dx, dy = town.x - x, town.y - y
		town.dist = dx * dx + dy * dy
		local i = #near + 1
		if i <= NEIGHBOURS + 1 or town.dist < near[i - 1].dist then
			i = math.min(i, NEIGHBOURS + 1)
			while i > 1 and town.dist < near[i - 1].dist do
				near[i] = near[i - 1]
				i = i - 1
			end
			near[i] = town
		end
	end
	if near[NEIGHBOURS + 1] and near[NEIGHBOURS].dist == near[NEIGHBOURS + 1].dist then
		-- Preserve the original sort's choice among equidistant towns.
		for i, town in ipairs(done) do near[i] = town end
		table.sort(near, closer)
	end
	return near
end

local function assignHues()
	local towns = {}
	local changed = false
	api.engine.forEachEntityWithComponent(function(t)
		towns[#towns + 1] = t
		if townHue[t] == nil then changed = true end
	end, api.type.ComponentType.TOWN)
	if not changed and #towns == townCount then return townHue end
	table.sort(towns)

	local hues, done, uses = {}, {}, {}
	for h = 0, HUE_COUNT - 1 do uses[h] = 0 end
	for __, t in ipairs(towns) do
		local x, y = townPos(t)
		local near = nearest(done, x, y)
		local count = math.min(NEIGHBOURS, #near)

		-- free hue farthest from the neighbours' hues; then the least used one
		local best, bestGap, bestUses = nil, -1, nil
		for h = 0, HUE_COUNT - 1 do
			local gap = HUE_COUNT
			for i = 1, count do gap = math.min(gap, hueDistance(h, near[i].hue)) end
			if gap > bestGap or (gap == bestGap and uses[h] < bestUses) then
				best, bestGap, bestUses = h, gap, uses[h]
			end
		end
		hues[t] = best
		uses[best] = uses[best] + 1
		done[#done + 1] = { hue = best, x = x, y = y }
	end
	townHue, townCount = hues, #towns
	return hues
end

-- Enumerate towns at most once per scan, only when a local line needs a color.
function M.forLine(info, palette)
	if not info then return nil end
	if not info.pax then return grays[info.carrier] or grays[E.ROAD] end
	if info.intercity then return WHITE end
	if not info.town then return nil end
	if not palette.hues then palette.hues = assignHues() end
	local hue = palette.hues[info.town]
	if not hue then return nil end
	return (colors[info.carrier] or colors[E.ROAD])[hue]
end

return M
