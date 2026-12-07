local module = {}

function module.ssh_domains()
	local domains = {}
	for _, command in ipairs(module.startup_commands()) do
		local target = module.ssh_target(command)
		if target then
			table.insert(domains, {
				name = module.ssh_domain_name(target),
				remote_address = module.ssh_host(target),
				username = module.ssh_username(target),
				multiplexing = "None",
			})
		end
	end
	return domains
end

return module
