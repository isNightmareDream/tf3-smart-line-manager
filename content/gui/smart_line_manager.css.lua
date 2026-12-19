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
	add("Button!slm-group-select", { padding = { 2, 6, 2, 6 } })
	add("Button!slm-group-select:hover", { backgroundColor1 = colors.AccentDark })
	add("Button!slm-group-select ImageView", { size = { 14, 14 } })
	add("Button!slm-icon", { padding = { 2, 4, 2, 4 }, margin = { 0, 2, 0, 0 } })
	add("Button!slm-icon:hover", { backgroundColor1 = colors.AccentDark })
	add("Button!slm-icon ImageView", { size = { 16, 16 } })
	-- The content wrapper passes the window sizing through and folds sections.
	add("#menu.management R::SlmSectionToggles", { size = { -1, -1 }, gravity = { -1, -1 } })
	add("R::SlmSectionToggles!slm-hide-vehicles R::VehicleManager", { size = { -1, 36 } })
	add("R::SlmSectionToggles!slm-hide-stops R::LinePanel", { size = { -1, 36 } })
	return result
end
