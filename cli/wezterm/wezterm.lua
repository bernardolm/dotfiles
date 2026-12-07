local wezterm  = require "wezterm"
package.path   = wezterm.config_dir .. "/?.lua;" .. package.path

local config   = wezterm.config_builder()

-- Declaring global variables
HomePath       = os.getenv("HOME") or os.getenv("USERPROFILE")
-- Declaring global variables - end

-- Precisa vir primeiro: registra os módulos locais de plugins/ (bernardolm_*)
-- que keys.lua, gui-startup.lua e os requires abaixo usam.
-- local plugins        = require "plugins"
-- plugins.load_local("bernardolm_themes", "bernardolm_themes.wezterm")
-- plugins.load_local("bernardolm_startup_commads", "bernardolm_startup_commads.wezterm")

local behavior = require "behavior"
-- local config_darwin  = require "platform.darwin"
-- local config_linux   = require "platform.linux"
-- local config_windows = require "platform.windows"
-- local gui_startup    = require "gui-startup"
-- local keys           = require "keys"
local merge    = require "lib.merge"
local style    = require "style"
-- local wezterm = require "wezterm"



require 'plugins'

-- require "bernardolm_startup_commads" -- precisa carregar antes de gui_startup.ssh_domains()
-- require "behavior.window-config-reloaded"
-- require "bernardolm_themes"
-- require "behavior.format-tab-title"
-- -- require "update-left-status"
-- -- require "update-right-status"
-- -- require "status-bar"

-- local config       = wezterm.config_builder()

-- -- Merging config
-- ---- Default
config = merge.MergeObject(config, behavior)
-- config             = merge.MergeObject(config, keys)
config = merge.MergeObject(config, style)
-- ---- Per system
-- config             = merge.MergeObject(config, config_darwin)
-- config             = merge.MergeObject(config, config_linux)
-- config             = merge.MergeObject(config, config_windows)
-- -- Merging config - end

-- config.ssh_domains = gui_startup.ssh_domains()

-- return plugins.load(config)

return config
