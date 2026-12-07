return function()
	local ssh_domain_name = require "lib.ssh_domain_name"
	local ssh_host = require "lib.ssh_host"
	local ssh_target = require "lib.ssh_target"
	local ssh_username = require "lib.ssh_username"
	local startup_commands = require "lib.startup_commands"

	local domains = {}
	for _, command in ipairs(startup_commands()) do
		local target = ssh_target(command)
		if target then
			table.insert(domains, {
				name = ssh_domain_name(target),
				remote_address = ssh_host(target),
				username = ssh_username(target),
				multiplexing = "None",
			})
		end
	end
	return domains
end
