local module = {}

function module.ssh_host(target)
	local host = target:gsub("^.+@", "")
	return host:gsub("^%[", ""):gsub("%].*$", "")
end

return module
