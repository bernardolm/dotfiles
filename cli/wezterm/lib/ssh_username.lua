local module = {}

function module.ssh_username(target)
	return target:match("^([^@]+)@")
end

return module
