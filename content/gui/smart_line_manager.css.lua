local ssu = require "::/gui/main/stylesheetutil.lua"

function data()
	local result = {}
	local add = ssu.makeAdder(result)
	local colors = api.gui.genericRep.get(api.gui.genericRep.find("::/gui/main/default_colors.gres")).data
	add("Button!slm-group", {
		padding = { 2, 8, 2, 8 },
		backgroundColor1 = colors.BaseMedium,
	})
	add("Button!slm-group:hover", { backgroundColor1 = colors.AccentDark })
	return result
end
