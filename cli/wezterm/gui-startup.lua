local wezterm = require("wezterm")
local mux = wezterm.mux

local ssh_domains = require "lib.ssh_domains"
local startup_commands = require "lib.startup_commands"
local startup_tab_options = require "lib.startup_tab_options"

wezterm.on("gui-startup", function(cmd)
	if #mux.all_windows() > 0 then
		return
	end

	wezterm.time.call_after(0.2, function()
		local window = mux.all_windows()[1]
		if not window then
			return
		end

		local commands = startup_commands()
		for i = 2, #commands do
			local tab_opts, title = startup_tab_options(commands[i], nil)
			local tab = window:spawn_tab(tab_opts)
			if title then
				tab:set_title(title)
			end
		end
	end)
end)

return {
	ssh_domains = ssh_domains.ssh_domains,
}
