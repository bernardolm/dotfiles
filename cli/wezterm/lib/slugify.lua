local function slugify(value)
	value = tostring(value):lower()
	value = value:gsub("[^%w]+", "-")
	value = value:gsub("^%-+", ""):gsub("%-+$", "")
	return value
end

return slugify
