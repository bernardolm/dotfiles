local function merge_object(target, source)
	if type(target) ~= "table" then
		target = {}
	end

	for key, value in pairs(source) do
		if type(value) == "table" and type(target[key]) == "table" then
			merge_object(target[key], value)
		else
			target[key] = value
		end
	end

	return target
end

return merge_object
