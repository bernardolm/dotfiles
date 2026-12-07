local wezterm = require 'wezterm'

print('loading style')

local font_size         = 20

local style             = {
	color_scheme = 'Tokyo Night',
	font_size    = font_size,
	line_height  = 1.4,
	-- window_padding = { left = 30, right = 30, top = 15, bottom = 15 },
}

style.colors            = {
	-- `colors` is overlaid on top of every color scheme (including the random per-tab ones from theme.lua), so the tab bar stays readable on all of them.
	-- tab_bar = {
	-- active_tab = { bg_color = '#4a4a4a', fg_color = '#ffffff' },
	-- inactive_tab = { bg_color = '#262626', fg_color = '#d8d8d8' },
	-- inactive_tab_hover = { bg_color = '#3a3a3a', fg_color = '#ffffff' },
	-- new_tab = { bg_color = '#1c1c1c', fg_color = '#d8d8d8' },
	-- new_tab_hover = { bg_color = '#3a3a3a', fg_color = '#ffffff' },
	-- },
}

style.font              = wezterm.font_with_fallback({
	{
		family = "VictorMono Nerd Font",
		weight = "Bold"
	},
	{
		family = "Agave",
		weight = "Regular"
	},
	'Monaco',
	{
		family = "Symbols Nerd Font Mono",
		weight = "Regular"
	},
	-- nerd font glyphs
})

style.harfbuzz_features = {
	'zero', 'calt=1', 'clig=1', 'liga=1',                                          -- to use with nerd fonts
	'ss01=1', 'ss02=1', 'ss03=1', 'ss04=1', 'ss05=1', 'ss06=1', 'ss07=1', 'ss08=1', -- Victor Mono stylistic sets
}

style.window_frame      = {
	font_size = font_size,
	-- active_titlebar_bg = '#1c1c1c',
	-- inactive_titlebar_bg = '#1c1c1c',
}

return style
