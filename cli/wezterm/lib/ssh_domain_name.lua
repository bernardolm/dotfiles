return function(target)
	local ssh_host = require "lib.ssh_host"

	local host = ssh_host(target)
	if host:match("^%d+%.%d+%.%d+%.%d+$") then
		return host
	end
	return host:match("^([^%.]+)") or host
end
