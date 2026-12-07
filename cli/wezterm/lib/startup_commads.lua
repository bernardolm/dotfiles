local wezterm = require("wezterm")

local module = {}

local STARTUP_COMMANDS_FILE = "dotfiles/cli/wezterm/plugins/bernardolm_startup_commads.wezterm/startup-commads.txt"

module.startup_commands = function()
	local home = HomePath or wezterm.home_dir or ""
	local path = home .. "/" .. STARTUP_COMMANDS_FILE
	local file = io.open(path, "r")
	if not file then
		return {}
	end
	local commands = {}
	for line in file:lines() do
		if #line > 0 and not line:match("^#") then
			table.insert(commands, line)
		end
	end
	file:close()
	return commands
end

-- Registra em lib.module (usado por gui-startup.lua e pelos módulos ssh_* de lib/).
-- As funções de lib/ resolvem `module.startup_commands` na hora da chamada.
require("lib").module.startup_commands = module.startup_commands

return module
