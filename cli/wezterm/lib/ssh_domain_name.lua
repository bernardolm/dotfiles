local module = {}

function module.ssh_domain_name(target)
	local host = module.ssh_host(target)
	if host:match("^%d+%.%d+%.%d+%.%d+$") then
		return host
	end
	return host:match("^([^%.]+)") or host
end

return module