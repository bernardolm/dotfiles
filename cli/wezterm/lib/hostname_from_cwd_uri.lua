return function(cwd_uri)
	if not cwd_uri then
		return nil
	end

	if type(cwd_uri) == "userdata" then
		if cwd_uri.host and #cwd_uri.host > 0 then
			return cwd_uri.host
		end
		return nil
	end

	if type(cwd_uri) == "string" then
		if cwd_uri:find("^file://") then
			local rest = cwd_uri:sub(8)
			if rest:sub(1, 1) ~= "/" then
				return rest:match("^([^/]+)/")
			end
		end
	end

	return nil
end
