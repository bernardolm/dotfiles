local wezterm = require 'wezterm'

print('loading behavior')

local behavior = {
	-- cursor_blink_ease_in           = 'Constant', -- NOTE: Otimizações recomendadas para modo Software (evita sobrecarga da CPU)
	-- cursor_blink_ease_out          = 'Constant', -- NOTE: Otimizações recomendadas para modo Software (evita sobrecarga da CPU)
	-- enable_scroll_bar              = true,
	-- enable_tab_bar                 = true,
	-- front_end                      = "WebGpu", -- NOTE: WebGPU (Fallback)
	-- hide_tab_bar_if_only_one_tab   = false,
	-- prefer_to_spawn_tabs           = true,
	-- scrollback_lines               = 100000,
	-- scrollback_lines               = 999999999,
	-- show_new_tab_button_in_tab_bar = true,
	-- show_tabs_in_tab_bar           = true,
	-- ssh_domains                    = wezterm.default_ssh_domains(),
	-- status_update_interval         = 1000,
	-- tab_bar_at_bottom              = false,
	-- tab_max_width                  = 9999,
	-- unix_domains                   = { { name = 'unix' } },
	-- unzoom_on_switch_pane          = false,
	-- use_fancy_tab_bar              = true,
	-- use_resize_increments          = false, -- NOTE: true snaps the window to the cell grid, so it never fills the screen
	-- webgpu_force_fallback_adapter  = true, -- NOTE: WebGPU (Fallback)
	-- window_close_confirmation      = 'NeverPrompt',
	animation_fps                  = 1, -- NOTE: Otimizações recomendadas para modo Software (evita sobrecarga da CPU)
	automatically_reload_config    = true,
	default_cwd                    = HomePath,
	default_domain                 = 'unix',
	experimental_pixel_positioning = false,     -- NOTE: this config break everthing!
	front_end                      = "Software", -- NOTE: Força a renderização exclusivamente via CPU
}

behavior.skip_close_confirmation_for_processes_named = {
	'bash', 'sh', 'zsh', 'fish', 'tmux', 'nu', 'cmd.exe', 'pwsh.exe', 'powershell.exe',
}

return behavior
