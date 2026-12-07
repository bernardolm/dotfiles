local wezterm = require("wezterm")
local tab_title_handler = require "lib.tab_title_handler"

wezterm.on("format-tab-title", function(tab, tabs, panes, config, hover, max_width)
	local title = wezterm.truncate_right(tab_title_handler(tab), math.max(max_width - 2, 1))
	return {
		{ Text = " " .. title .. " " },
	}
end)
