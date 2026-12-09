local wezterm  = require "wezterm"

local list     = {
	commands = {
		'abidibo/wezterm-cmdpicker',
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
		-- 'agergec/panes-in-sync.wezterm',
		-- 'annie444/sync-panes.wez',
		-- 'aureolebigben/wezterm-cmd-sender',
		-- 'bad-noodles/stack.wez',
		-- 'chrisgve/lib.wezterm',
		-- 'sei40kr/wez-pain-control',
		-- 'sei40kr/wez-tmux',
	},
	sessions = {
		-- 'abidibo/wezterm-sessions',
	},
	ssh = {
		-- 'davidrr-f/quick_domains.wezterm',
	},
	state = {
		-- 'dfsramos/wezterm-sync',
		-- 'mlflexer/resurrect.wezterm',
		-- 'srackham/tabsets.wezterm',
	},
	status = {
		-- 'yriveiro/wezterm-status',
	},
	tabsbar = {
		'pro-vi/wezterm-attention', -- antes do bar: precisa ser o primeiro format-tab-title
		'adriankarlen/bar.wezterm',
		-- 'eric162/wezterm-agent-deck',
		-- 'michaelbrusegard/tabline.wez',
		-- 'selectnull/pinned-tabs.wezterm',
		-- 'sravioli/mosaic.wz',
		-- 'yriveiro/wezterm-tabs',
	},
	themes = {
		-- 'kanagawa-community/wezterm',
		-- 'koh-sh/wezterm-theme-rotator',
		-- 'neapsix/wezterm',
		-- 'sravioli/lantern.wz',
		-- 'Tomauskasz/electric-control-room.wez',
		-- 'william-ricchiuti/Wezterm-Window-Tint',
	},
	tools = {
		-- 'sravioli/beacon.wz',
		-- 'dfaerch/passrelay.wezterm',
		-- 'KawaiiSelbst/nu_utf8_hack.wez',
		-- 'xarvex/presentation.wez',
		-- 'sravioli/memo.wz',
	},
	widgets = {
		-- 'edengibson/wezterm-quota-limit',
		-- 'm-marbouh/agent-quota.wezterm',
		-- 'rootiest/battery.wez'
		-- 'usrivastava92/widgets.wez',
	},
	workspaces = {
		-- 'isseii10/workspace-picker.wezterm',
		-- 'juanracm/wsinit.wezterm',
		-- 'mikkasendke/sessionizer.wezterm',
		-- 'mlflexer/smart_workspace_switcher.wezterm',
		-- 'ryanmsnyder/workspace-manager.wezterm',
		-- 'sravioli/harbor.wz',
		-- 'vieitesss/workspacesionizer.wezterm',
		-- 'william-ricchiuti/wezterm-window-tint',
	},
}

local iterable = require("lib.iterable")
local slugify  = require("lib.slugify")

local function createOrGetConfig(path)
	local file = io.open(path, "r")

	if not file then
		file = assert(io.open(path, "w"))
		file:write('return {}')
	end
	file:close()

	return dofile(path)
end

return function(config)
	for name in iterable(list) do
		local slug = slugify(name)
		local url = "https://github.com/" .. name
		local plugin = wezterm.plugin.require(url)

		print(name, slug, url)

		-- Alguns plugins são só bibliotecas/temas e não expõem apply_to_config.
		if type(plugin) ~= "table" or type(plugin.apply_to_config) ~= "function" then
			goto continue
		end

		local path = wezterm.config_dir .. '/plugins/' .. slug .. '.lua'

		-- local file = io.open(path, "r")
		-- if file then
		-- 	file:close()
		-- else
		-- 	file = assert(io.open(path, "w"))
		-- 	file:write('return {}')
		-- 	file:close()
		-- end

		-- local cfg = dofile(path)

		local cfg = createOrGetConfig(path)

		if name == 'michaelbrusegard/tabline.wez' then
			plugin.setup(cfg)
		end

		plugin.apply_to_config(config, cfg)

		::continue::
	end

	return config
end
