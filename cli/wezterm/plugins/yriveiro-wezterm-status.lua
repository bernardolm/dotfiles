local wezterm = require "wezterm"
return {
	ui = {
		theme = {
			bg_color = '#88C0D0',
			fg_color = '#2E3440',
			intensity = 'Normal',
			underline = 'None',
			italic = false,
			strikethrough = false,
		},
		separators = {
			arrow_solid_left = '\u{e0b0}',
			arrow_solid_right = '\u{e0b2}',
			arrow_thin_left = '\u{e0b1}',
			arrow_thin_right = '\u{e0b3}',
		}
	},
	cells = {
		mode = {
			enabled = true,
			modes = {
				normal = ' ' .. wezterm.nerdfonts.cod_home,
				copy_mode = ' ' .. wezterm.nerdfonts.cod_copy,
				search_mode = ' ' .. wezterm.nerdfonts.cod_search,
			}
		},
		hostname = {
			enabled = true
		},
		workspace = {
			enabled = true,
			icon = wezterm.nerdfonts.md_television_guide,
		},
		cwd = {
			enabled = true,
			tilde_prefix = true,
			path_aliases = {
				{ pattern = "/home/user/development", replacement = "🛠️" },
				{ pattern = "/home/user/repos", replacement = "" },
				{ pattern = "/home/user/docker", replacement = "🐳" },
				{ pattern = "/home/user/.kube", replacement = "☸️" }
			}
		},
		battery = { enabled = true },
		date = {
			enabled = true,
			format = '%H:%M',
			icon = wezterm.nerdfonts.md_clock_time_three_outline,
		}
	}
}
