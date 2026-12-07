return function(entry, cmd)
	local copy_table = require "lib.copy_table"
	local ssh_target = require "lib.ssh_target"
	local ssh_domain_name = require "lib.ssh_domain_name"

	local opts = copy_table(cmd)
	local target = ssh_target(entry)

	if target then
		opts.domain = { DomainName = ssh_domain_name(target) }
		return opts, ssh_domain_name(target)
	end

	opts.domain = { DomainName = 'unix' }
	opts.args = { "/bin/zsh", "-lc", entry }

	return opts, nil
end
