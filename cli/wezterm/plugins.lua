local wezterm  = require "wezterm"
local config   = wezterm.config_builder()

local module   = {
	list = {
		commands = {
			-- 'abidibo/wezterm-cmdpicker',
			-- 'btrachey/wezterm-replay',
			-- 'KawaiiSelbst/keys_bypass.wez',
		},
		debug = {
			-- 'quantonganh/quickselect.wezterm',
		},
		keys = {
			-- 'zsh-sage/toggle_terminal.wez',
		},
		panel = {
			-- 'agergec/panes-in-sync.wezterm',
			-- 'annie444/sync-panes.wez',
			-- 'agergec/panes-in-sync.wezterm',
			-- 'aureolebigben/wezterm-cmd-sender',
			-- 'bad-noodles/stack.wez',
			-- 'chrisgve/lib.wezterm',
			-- 'sei40kr/wez-tmux',
			-- 'sei40kr/wez-pain-control',
		},
		sessions = {
			-- 'abidibo/wezterm-sessions',
		},
		ssh = {
			-- 'davidrr-f/quick_domains.wezterm',
		},
		state = {
			-- 'mlflexer/resurrect.wezterm',
			-- 'dfsramos/wezterm-sync',
			-- 'srackham/tabsets.wezterm',
		},
		status = {
			-- 'yriveiro/wezterm-status',
		},
		tabsbar = {
			-- 'yriveiro/wezterm-tabs',
			-- 'pro-vi/wezterm-attention',
			-- 'adriankarlen/bar.wezterm',
			-- 'michaelbrusegard/tabline.wez',
			-- 'sravioli/mosaic.wz',
			-- 'eric162/wezterm-agent-deck',
			-- 'selectnull/pinned-tabs.wezterm',
		},
		themes = {
			-- 'koh-sh/wezterm-theme-rotator',
			-- 'sravioli/lantern.wz',
			-- 'kanagawa-community/wezterm',
			-- 'neapsix/wezterm',
			-- 'Tomauskasz/electric-control-room.wez',
		},
		tools = {
			-- 'dfaerch/passrelay.wezterm',
			-- 'KawaiiSelbst/nu_utf8_hack.wez',
			-- 'xarvex/presentation.wez',
		},
		widgets = {
			-- 'usrivastava92/widgets.wez',
			-- 'edengibson/wezterm-quota-limit',
			-- 'm-marbouh/agent-quota.wezterm',
			-- 'rootiest/battery.wez'
		},
		workspaces = {
			-- 'ryanmsnyder/workspace-manager.wezterm',
			-- 'william-ricchiuti/wezterm-window-tint',
			-- 'sravioli/harbor.wz',
			-- 'mikkasendke/sessionizer.wezterm',
			-- 'vieitesss/workspacesionizer.wezterm',
			-- 'isseii10/workspace-picker.wezterm',
			-- 'juanracm/wsinit.wezterm',
			-- 'mlflexer/smart_workspace_switcher.wezterm',
		},
	},
}

local iterable = require("lib.iterable")
local slugify  = require("lib.slugify")

local function load_plugin(name)
	local url = "https://github.com/" .. name
	if name ~= "yriveiro/wezterm-status" then
		return wezterm.plugin.require(url)
	end

	-- wezterm-status can run update-status before its pane exists in the mux.
	local on = wezterm.on
	wezterm.on = function(event, callback)
		if event == "update-status" then
			return on(event, function(window, pane)
				local ok, err = pcall(callback, window, pane)
				if not ok and not tostring(err):match("pane id .* not found in mux") then
					error(err)
				end
			end)
		end
		return on(event, callback)
	end

	local plugin = wezterm.plugin.require(url)
	wezterm.on = on
	return plugin
end

for name in iterable(module.list) do
	print(name)
	local s = slugify(name)
	local path = wezterm.config_dir .. '/plugins/' .. s .. '.lua'
	local file = io.open(path, "r")
	if file then
		file:close()
	else
		file = assert(io.open(path, "w"))
		file:write('return {}')
		file:close()
	end

	local p = load_plugin(name)
	local cfg = dofile(path)

	p.apply_to_config(config, cfg)
end
