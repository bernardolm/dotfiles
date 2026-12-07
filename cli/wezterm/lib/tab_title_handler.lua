return function(tab_info)
	local app_name_from_pane = require "lib.app_name_from_pane"
	local build_cwd_title = require "lib.build_cwd_title"
	local decode_uri_path = require "lib.decode_uri_path"
	local domain_title = require "lib.domain_title"
	local explicit_tab_title = require "lib.explicit_tab_title"
	local normalize_path = require "lib.normalize_path"
	local remote_hostname_from_pane = require "lib.remote_hostname_from_pane"

	local explicit = explicit_tab_title(tab_info)
	if explicit then
		return explicit
	end

	local pane = tab_info.active_pane

	local host = domain_title(pane) or remote_hostname_from_pane(pane)
	local cwd = decode_uri_path(pane and pane.current_working_dir)
	local home = HomePath
	local cwd_title
	if home and normalize_path(cwd) == normalize_path(home) then
		cwd_title = "home"
	else
		cwd_title = build_cwd_title(cwd)
	end
	local app = app_name_from_pane(pane)

	-- » « ║ ı •
	local separator = "|"

	local parts = {}
	if app and #app > 0 then
		table.insert(parts, app)
	end
	if cwd_title and #cwd_title > 0 then
		table.insert(parts, cwd_title)
	end
	if host and #host > 0 then
		table.insert(parts, host)
	end

	return table.concat(parts, separator)
end
