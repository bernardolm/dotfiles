local wezterm = require("wezterm")
local mux = wezterm.mux

local lib = require "lib"

wezterm.on("gui-startup", function(cmd)
	if #mux.all_windows() > 0 then
		return
	end

	wezterm.time.call_after(0.2, function()
		local window = mux.all_windows()[1]
		if not window then
			return
		end

		local commands = lib.module.startup_commands()
		for i = 2, #commands do
			local tab_opts, title = lib.module.startup_tab_options(commands[i], nil)
			local tab = window:spawn_tab(tab_opts)
			if title then
				tab:set_title(title)
			end
		end
	end)
end)

return {
	ssh_domains = lib.module.ssh_domains,
}
