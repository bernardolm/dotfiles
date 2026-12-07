return function(target)
	local host = target:gsub("^.+@", "")
	return host:gsub("^%[", ""):gsub("%].*$", "")
end
