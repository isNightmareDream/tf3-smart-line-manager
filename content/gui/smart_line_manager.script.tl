local record Groups
	install : function()
end
local groups = ug_require "/gui/slm_groups.lua" as Groups

return {
	doReplaceFn = function(_replacementApi : ReactReplacementApi)
		local ok, err = pcall(groups.install) as (boolean, any)
		if not ok then log.warning("[SLM] Native list unavailable: " .. tostring(err)) end
	end,
}
