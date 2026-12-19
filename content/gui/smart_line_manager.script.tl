local record ManagerHooks
	install : function()
end
local hooks = ug_require "/gui/slm_manager_hooks.lua" as ManagerHooks
local record Logger
	report : function(string, boolean, any)
end
local logger = ug_require "/gui/slm_log.lua" as Logger

return {
	doReplaceFn = function(_replacementApi : ReactReplacementApi)
		local ok, err = pcall(hooks.install) as (boolean, any)
		logger.report("Manager hooks", ok, err)
	end,
}
