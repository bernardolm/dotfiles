local module = {}

function module.ssh_target(command)
	local target = command:match("^ssh%s+([^%s]+)")
	if not target then
		return nil
	end
	return target
end

return module
