return function(command)
	local target = command:match("^ssh%s+([^%s]+)")
	if not target then
		return nil
	end
	return target
end
