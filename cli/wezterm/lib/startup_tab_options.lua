local module = {}

function module.startup_tab_options(entry, cmd)
	local opts = module.copy_table(cmd)
	local target = module.ssh_target(entry)
	if target then
		opts.domain = { DomainName = module.ssh_domain_name(target) }
		return opts, module.ssh_domain_name(target)
	end
	-- Must match behavior.lua's default_domain, or this spawns on a
	-- different domain than the window wezterm-gui auto-attaches to.
	opts.domain = { DomainName = 'unix' }
	opts.args = { "/bin/zsh", "-lc", entry }
	return opts, nil
end

return module
