local wezterm = require 'wezterm'

return function(pane)
	local hostname_from_cwd_uri = require "lib.hostname_from_cwd_uri"

	local cwd_uri = pane and pane.current_working_dir
	local host = hostname_from_cwd_uri(cwd_uri)
	if not host or #host == 0 then
		return nil
	end

	local short = host
	if not host:match("^%d+%.%d+%.%d+%.%d+$") then
		short = host:match("^([^%.]+)") or host
	end

	local local_hostname = wezterm.hostname() or ""
	local local_short = local_hostname:match("^([^%.]+)") or local_hostname
	if short == local_hostname or short == local_short then
		return nil
	end

	return short
end
