-- Líder ctrl+a (WezTerm: keys.lua). Ctrl+a duas vezes envia ctrl+a ao programa (readline: início da linha).
rex.bind("ctrl+a>ctrl+a", "pane.send_key", { key = "ctrl+a" })
rex.bind("ctrl+a>f", "session.switch") -- WezTerm: ShowLauncherArgs FUZZY|WORKSPACES
rex.bind("ctrl+a>t", "client.theme.change") -- WezTerm: modo de tema
