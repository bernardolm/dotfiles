local wezterm = require("wezterm")

return function()
	local home = HomePath or wezterm.home_dir or ""
	local path = wezterm.config_dir .. '/lib/startup_commands.txt'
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
