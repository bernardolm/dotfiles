-- Teclas herdadas do kitty e do WezTerm.

-- Uma aba do kitty é uma sessão do Rex: nova aba (kitty: cmd+t, ctrl+shift+t) é nova sessão.
-- cmd+n e ctrl+shift+n não são usados, então não há tecla para eles. Janela do app também é pouco usada
-- (o padrão do Rex continua em shift+cmd+n).
-- cmd+t (macOS) e ctrl+shift+t (padrão do kitty): cria uma sessão nova.
rex.bind("cmd+t", "session.new")
rex.bind("ctrl+shift+t", "session.new")

-- Fecha a sessão; se for a última, abre outra antes, e a janela nunca fecha (kitty: close_window.py).
rex.action{
	name = "close_session_keep_one",
	title = "Close Session (keep one open)",
	category = "Dotfiles",
	run = function()
		local list = rex.call("session.list")
		if #(list and list.sessions or {}) <= 1 then
			rex.client.queue("session.new", {})
		end
		rex.client.queue("session.close", {})
	end,
}
-- cmd+w: usa a ação acima em vez de fechar a aba/painel (padrão do Rex).
rex.bind("cmd+w", "close_session_keep_one")

-- Copiar e colar (kitty: cmd+c e cmd+v) já são nativos no Rex; copiar ao selecionar fica em setup.lua.
-- ctrl+cmd+, (kitty: no_op) não tem nenhuma ação no Rex, então não precisa de linha aqui.

-- Recarrega a config (kitty: ctrl+cmd+r).
-- ctrl+cmd+r: relê o init.lua e os arquivos de conf/ sem reiniciar o Rex (o mesmo que `rex config reload`).
rex.bind("ctrl+cmd+r", "client.config.reload")
