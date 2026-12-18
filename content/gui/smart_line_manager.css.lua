local ssu = require "::/gui/main/stylesheetutil.lua"

function data()
	local result = {}
	local add = ssu.makeAdder(result)
	local colors = api.gui.genericRep.get(api.gui.genericRep.find("::/gui/main/default_colors.gres")).data
	-- Set the initial size on the window so native dragging can override it.
	add("Window#menu.management", {
		size = { 640, "80vh" },
		minSize = { 500, 480 },
		maxSize = { "95vw", "90vh" },
	})
	-- Vanilla also caps the content width at 500 and the row width at 490.
	add("#menu.management R::ManagerWindowContent", {
		minSize = { -1, -1 },
		maxSize = { -1, -1 },
		gravity = { -1, -1 },
	})
	add("#menu.management R::LineManager", {
		size = { -1, -1 },
		minSize = { -1, 180 },
		gravity = { -1, -1 },
	})
	add("#menu.management R::LineAndDepotListEntry Button!row", {
		size = { -1, -1 },
		gravity = { -1, 0.5 },
	})

	add("BoxLayout!slm-group-toolbar", { padding = { 3, 5, 3, 5 } })
	add("ComboBox!slm-group-mode", { size = { 160, -1 }, margin = { 0, 6, 0, 0 } })
	add("Button!slm-group", {
		padding = { 2, 8, 2, 8 },
		backgroundColor1 = colors.BaseMedium,
	})
	add("Button!slm-group:hover", { backgroundColor1 = colors.AccentDark })
	return result
end
