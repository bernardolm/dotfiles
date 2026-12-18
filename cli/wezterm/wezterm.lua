local wezterm        = require "wezterm"
local config         = wezterm.config_builder()

package.path         = wezterm.config_dir .. "/?.lua;" .. package.path
HomePath             = os.getenv("HOME") or os.getenv("USERPROFILE")

local behavior       = require "behavior"
local config_darwin  = require "platform.darwin"
local config_linux   = require "platform.linux"
local config_windows = require "platform.windows"
-- local gui_startup    = require "gui-startup"
-- local keys           = require "keys"
local merge_object   = require "lib.merge_object"
local style          = require "style"

config = merge_object(config, behavior)
-- config = merge_object(config, keys)
config = merge_object(config, style)
config = merge_object(config, config_darwin)
config = merge_object(config, config_linux)
config = merge_object(config, config_windows)

-- config.ssh_domains = gui_startup.ssh_domains()

config = require 'workspaces' (config)
config = require 'plugins' (config)

return config
