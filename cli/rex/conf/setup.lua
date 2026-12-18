-- Ação "Apply Setup" na paleta: aplica no app as configurações de setup/*.lua (tema, fonte, cursor, abas, notificações).
-- O Rex só expõe isso como ações do cliente (client.setting.*), e uma ação pode pedi-las ao cliente. É idempotente.
-- Cada arquivo de setup/ devolve uma lista de { ação, argumentos }.

local files = { "theme", "font", "cursor", "layout", "notifications", "behavior" }

rex.action{
	name = "apply_setup",
	title = "Apply Setup (theme, font, cursor, tabs, notifications)",
	category = "Dotfiles",
	run = function()
		for _, name in ipairs(files) do
			for _, s in ipairs(require("setup." .. name)) do
				rex.client.queue(s[1], s[2])
			end
		end
	end,
}
