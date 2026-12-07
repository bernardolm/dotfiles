local wezterm        = require "wezterm"
package.path         = wezterm.config_dir .. "/?.lua;" .. package.path

local config         = wezterm.config_builder()

-- Declaring global variables
HomePath             = os.getenv("HOME") or os.getenv("USERPROFILE")
-- Declaring global variables - end

local behavior       = require "behavior"
local config_darwin  = require "platform.darwin"
local config_linux   = require "platform.linux"
local config_windows = require "platform.windows"
local gui_startup    = require "gui-startup"
local keys           = require "keys"
local merge          = require "lib.merge"
local style          = require "style"

require 'plugins'

-- -- Merging config
-- ---- Default
config             = merge.MergeObject(config, behavior)
config             = merge.MergeObject(config, keys)
config             = merge.MergeObject(config, style)
-- ---- Per system
config             = merge.MergeObject(config, config_darwin)
config             = merge.MergeObject(config, config_linux)
config             = merge.MergeObject(config, config_windows)
-- -- Merging config - end

config.ssh_domains = gui_startup.ssh_domains()

return config
