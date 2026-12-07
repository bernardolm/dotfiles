return function(path)
	local last_n_path_segments = require "lib.last_n_path_segments"

	local last = last_n_path_segments(path, 2, 0)
	if not last or last == "" then
		return nil
	end
	return last
end
