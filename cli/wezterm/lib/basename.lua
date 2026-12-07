return function(path)
	return path:match("([^/\\]+)$") or path
end
