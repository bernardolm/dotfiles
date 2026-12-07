return function(pane)
	local domain = pane and pane.domain_name
	if domain and #domain > 0 and domain ~= "local" and domain ~= "unix" then
		return domain
	end
	return nil
end
