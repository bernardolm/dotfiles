return function(path, n, max_char)
	local normalize_path = require "lib.normalize_path"

	max_char = max_char or 0
	local normalized = normalize_path(path)
	if not normalized or normalized == "/" then
		return nil
	end
	local parts = {}
	for segment in (normalized .. "/"):gmatch("([^/]+)/") do
		table.insert(parts, segment)
	end
	if #parts == 0 then
		return nil
	end
	-- Current folder first, so a long parent name doesn't push it out of the tab.
	local from = math.max(1, #parts - n + 1)
	local slice = {}
	for i = #parts, from, -1 do
		local s = parts[i]
		if max_char > 0 and #s > max_char then
			s = s:sub(1, max_char)
		end
		table.insert(slice, s)
	end
	return table.concat(slice, "/")
end
