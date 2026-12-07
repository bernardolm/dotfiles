-- Panes on the unix mux domain don't expose foreground_process_name, so the running command comes from the WEZTERM_PROG user var set by cli/zsh/zshrc.d/50_wezterm.zsh (empty while the shell is idle).

local SHELL_NAMES = {
	zsh = true,
	bash = true,
	fish = true,
	sh = true,
	["-zsh"] = true,
	["-bash"] = true,
}

return function(pane)
	local basename = require "lib.basename"
	local program_from_command_line = require "lib.program_from_command_line"

	local process = pane and pane.foreground_process_name
	if process and #process > 0 then
		local name = basename(process)
		if #name > 0 and not SHELL_NAMES[name] then
			return name
		end
	end

	local prog = pane and pane.user_vars and pane.user_vars.WEZTERM_PROG
	if prog and #prog > 0 then
		return program_from_command_line(prog)
	end
	return nil
end
