local wezterm = require 'wezterm'

return {
	leader = {
		key = 'a',
		mods = 'CTRL',
		timeout_milliseconds = 1000,
	},
	keys = {
		-- Turn off the default CMD-m Hide action, allowing CMD-m to
		-- be potentially recognized and handled by the tab
		{
			key = '`',
			mods = 'CMD',
			action = wezterm.action.Hide,
		},
		{
			key = 'f',
			mods = 'LEADER',
			-- Present a list of existing workspaces
			action = wezterm.action.ShowLauncherArgs { flags = 'FUZZY|WORKSPACES' },
		},
		{
			key = 't',
			mods = 'LEADER',
			-- Enter theme mode: 't' again copies the current theme name,
			-- 'r' removes it from the random rotation (theme "remove").
			action = wezterm.action.ActivateKeyTable {
				name = 'theme_mode',
				one_shot = true,
				timeout_milliseconds = 2000,
			},
		}
	},
	key_tables = {
		-- theme_mode = {},
	},
}
