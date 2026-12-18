-- Líder ctrl+a (WezTerm: keys.lua). Aperta ctrl+a, solta, e aperta a próxima tecla.

-- ctrl+a duas vezes: envia um ctrl+a de verdade ao programa (zsh/readline: início da linha; tmux e screen: prefixo).
-- Necessário porque uma tecla que começa uma sequência não pode, sozinha, chegar ao terminal.
rex.bind("ctrl+a>ctrl+a", "pane.send_key", { key = "ctrl+a" })
-- ctrl+a, f: abre a lista de sessões para trocar de workspace (WezTerm: ShowLauncherArgs FUZZY|WORKSPACES).
rex.bind("ctrl+a>f", "session.switch")
-- ctrl+a, t: abre o seletor de tema (WezTerm: modo de tema).
rex.bind("ctrl+a>t", "client.theme.change")
