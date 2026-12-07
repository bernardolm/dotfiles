return function(tab_info)
	local title = tab_info.tab_title
	if title and #title > 0 then
		return title
	end
	return nil
end
