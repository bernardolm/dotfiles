-- Teclas herdadas do kitty e do WezTerm.

-- cmd+t (macOS) e ctrl+shift+t (padrão do kitty): cria uma aba nova.
rex.bind("cmd+t", "client.tab.new")
rex.bind("ctrl+shift+t", "client.tab.new")

-- cmd+shift+t cria uma sessão nova e cmd+shift+w a fecha (substituem os atalhos nativos do Rex).
rex.bind("cmd+shift+t", "session.new")
rex.bind("cmd+shift+w", "session.close")

-- cmd+w: fecha a aba (no padrão do Rex ele fecha o painel; a aba fica em alt+cmd+w).
rex.bind("cmd+w", "client.tab.close")

-- Copiar e colar (kitty: cmd+c e cmd+v) já são nativos no Rex; copiar ao selecionar fica em setup.lua.
-- ctrl+cmd+, (kitty: no_op) não tem nenhuma ação no Rex, então não precisa de linha aqui.

-- Recarrega a config (kitty: ctrl+cmd+r).
-- ctrl+cmd+r: relê o init.lua e os arquivos de conf/ sem reiniciar o Rex (o mesmo que `rex config reload`).
rex.bind("ctrl+cmd+r", "client.config.reload")
