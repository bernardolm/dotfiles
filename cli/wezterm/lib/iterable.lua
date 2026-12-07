local function iterable(tbl)
	return coroutine.wrap(
		function()
			for _, v in pairs(tbl) do
				if type(v) == "table" then
					local iter = iterable(v)
					local v = iter()
					while v ~= nil do
						coroutine.yield(v)
						v = iter()
					end
				else
					coroutine.yield(v)
				end
			end
		end
	)
end

return iterable
