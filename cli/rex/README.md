# rex

Config do [Rex](https://www.superlogical.com/rex/docs), linkada em `~/.config/rex` pelo bootstrap. Dividida por assunto, como o kitty.

```text
init.lua              só carrega os módulos de conf/
conf/keys.lua         nova e fechar sessão (aba do kitty), recarregar config
conf/leader.lua       líder ctrl+a
conf/env.lua          lê variáveis de ambiente (ex.: GITHUB_ORG), mesmo fora do ambiente do servidor
conf/workspaces_data.lua  dados dos workspaces (sessões e abas)
conf/workspaces.lua   ações e teclas dos workspaces (ctrl+cmd+1..4, w, h, n)
conf/status.lua       status na paleta (ctrl+cmd+s)
conf/setup.lua  ação "Apply Setup" (paleta) que aplica setup/*.lua no app
setup/                um arquivo por assunto: theme, font, cursor, layout, notifications, behavior
themes/               tema importado no app
```

- `conf/` é lido pelo servidor: `rex config reload` recarrega e `rex config check` valida.
- Para aplicar o `setup/`: paleta do Rex (`shift+cmd+p`) → "Apply Setup", ou `rex do apply_setup`. É idempotente.
- `setup/` existe porque o Rex só expõe aparência e comportamento como ações do app, não como `rex.set`.
- Fonte: foram usados os valores do kitty. Os do WezTerm (Bold, tamanho 20, line_height 40) estão comentados em `setup/font.lua`.
