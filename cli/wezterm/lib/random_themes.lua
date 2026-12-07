local wezterm = require 'wezterm'
local schemes = wezterm.color.get_builtin_schemes()

local blocklist = {}
local IGNORE_FILE = "dotfiles/cli/wezterm/plugins/bernardolm_themes.wezterm/theme-ignore.txt"
local last_active_tab_id = nil
local M = {}
local scheme_names = {}
local tab_schemes = {}

for name, scheme in pairs(schemes) do
	table.insert(scheme_names, name)
end

local function ignore_file_path()
	local home = HomePath or wezterm.home_dir or ""
	return home .. "/" .. IGNORE_FILE
end

local function load_blocklist()
	local blocklist = {}
	local file = io.open(ignore_file_path(), "r")
	if not file then
		return blocklist
	end
	for line in file:lines() do
		if #line > 0 and not line:match("^#") then
			blocklist[line] = true
		end
	end
	file:close()
	return blocklist
end

--[[
No dark/light metadata field
on this wezterm build,
so this reads the actual background color
instead of guessing from the name -
catches light themes
whose name doesn't say "light"/"bright".
]]
local function is_light_scheme(name)
	local scheme = schemes[name]
	local color = wezterm.color.parse(scheme.background)
	local _, _, lightness, _ = color:hsla()
	return lightness > 0.5
end

local function pick_random_scheme()
	local scheme
	repeat
		scheme = scheme_names[math.random(#scheme_names)]
	until not blocklist[scheme] and not scheme:lower():find("light") and not scheme:lower():find("bright") and not is_light_scheme(scheme)
	return scheme
end

local function scheme_for_tab(tab_id)
	local scheme = tab_schemes[tab_id]
	if not scheme then
		scheme = pick_random_scheme()
		tab_schemes[tab_id] = scheme
	end
	return scheme
end

M.current_scheme_name = function(window)
	local tab = window:active_tab()
	if not tab then
		return nil
	end
	return tab_schemes[tab:tab_id()]
end

M.copy_current_scheme_name = function(window)
	local scheme = M.current_scheme_name(window)
	if scheme then
		window:copy_to_clipboard(scheme)
		window:toast_notification('theme', scheme .. ' copied to clipboard', nil, 2000)
	end
end

M.remove_current_scheme = function(window)
	local scheme = M.current_scheme_name(window)
	if not scheme then
		return
	end
	M.add_to_blocklist(scheme)

	local tab = window:active_tab()
	local tab_id = tab:tab_id()
	local new_scheme = pick_random_scheme()
	tab_schemes[tab_id] = new_scheme
	window:set_config_overrides { color_scheme = new_scheme }

	window:toast_notification('theme', scheme .. ' added to ignore list', nil, 2000)
end

M.add_to_blocklist = function(name)
	if not name or blocklist[name] then
		return
	end
	blocklist[name] = true
	local file = io.open(ignore_file_path(), "a")
	if not file then
		return
	end
	file:write(name .. "\n")
	file:close()
end

blocklist = load_blocklist()

wezterm.on('update-status', function(window, pane)
	local tab = window:active_tab()
	if not tab then
		return
	end
	local tab_id = tab:tab_id()
	if tab_id == last_active_tab_id then
		return
	end
	last_active_tab_id = tab_id

	local scheme = scheme_for_tab(tab_id)
	window:set_config_overrides { color_scheme = scheme }
end)

return M
