-- O Rex não tem barra de status com widgets. Este é o análogo da barra superior do kitty
-- (bars/top.py: hostname, IP local, atuin, openvpn): uma lista na paleta, em ctrl+cmd+s.

local function out(argv)
	local r = rex.exec(argv, { timeout = 5 })
	if r and r.ok then
		return (r.stdout:gsub("%s+$", ""))
	end
end

local function local_ip()
	return out({ "ipconfig", "getifaddr", "en0" }) or out({ "ipconfig", "getifaddr", "en1" }) or "sem rede"
end

local function atuin_commands()
	local stats = out({ "/opt/homebrew/bin/atuin", "stats" })
	return stats and stats:match("Unique commands:%s+(%d+)") or "?"
end

rex.action{
	name = "status",
	title = "Status: host, IP, atuin, openvpn",
	category = "Dotfiles",
	run = function()
		local vpn = (rex.exec({ "pgrep", "-x", "openvpn" }) or {}).ok
		rex.ui.pick{
			title = "Status",
			items = {
				{ id = "host", title = out({ "hostname", "-s" }) or "?", subtitle = "hostname" },
				{ id = "ip", title = local_ip(), subtitle = "IP local" },
				{ id = "atuin", title = atuin_commands(), subtitle = "comandos únicos no atuin" },
				{ id = "vpn", title = vpn and "ligada" or "desligada", subtitle = "openvpn" },
			},
		}
	end,
}
rex.bind("ctrl+cmd+s", "status")
