-- Wrappers skipped when picking the program name out of a command line.
local COMMAND_PREFIXES = {
	builtin = true,
	command = true,
	env = true,
	exec = true,
	nocorrect = true,
	noglob = true,
	nohup = true,
	sudo = true,
	time = true,
}

return function(cmdline)
	local basename = require "lib.basename"

	for word in cmdline:gmatch("%S+") do
		if not word:match("^[%w_]+=") and not COMMAND_PREFIXES[word] then
			return basename(word)
		end
	end
	return nil
end
