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

config = merge.merge_object(config, behavior)
config = merge.merge_object(config, keys)
config = merge.merge_object(config, style)
config = merge.merge_object(config, config_darwin)
config = merge.merge_object(config, config_linux)
config = merge.merge_object(config, config_windows)

config.ssh_domains = gui_startup.ssh_domains()

return config
