# WezTerm

## Reference and copyleft

- <https://alexplescan.com/posts/2024/08/10/wezterm>
- <https://gist.github.com/alexpls/83d7af23426c8928402d6d79e72f9401>

## Install

```sh
brew install lua luarocks wezterm
luarocks install inspect
luarocks install wezterm-types # Global install
```

## Estrutura

- `wezterm.lua`: monta a config (merge de `behavior`, `keys`, `style`, `platform/*`) e termina chamando `plugins.lua`.
- `behavior/`, `lib/`, `platform/`: eventos, funções auxiliares (`lib/init.lua` junta tudo em `lib.module`) e ajustes por sistema.
- `plugins.lua`: só carrega e aplica os plugins, na ordem certa. Atalhos de plugin nunca sobrescrevem os de `keys.lua` (conflito vai para o log).
- `plugins/<owner>_<repo>/`: `init.lua` carrega o plugin (com os workarounds dele) e `config.lua` guarda as opções e atalhos dele.
- `plugins/bernardolm_*`: módulos próprios (temas e comandos de startup), registrados em `wezterm.lua`.

Só um renderer de barra/abas ativo por vez (todos usam os mesmos eventos):
`WEZTERM_STATUS_RENDERER=bar|tabline|mosaic|widgets|wezterm-status|quota-limit|agent-quota|agent-deck|theme-rotator`
(padrão: `bar`).

Validar a config (o `show-keys` esconde erros; use `ls-fonts`):

```sh
WEZTERM_LOG=info wezterm ls-fonts 2>&1 >/dev/null | grep -E 'ERROR|WARN'
```

## SSH pede senha mesmo com a chave no 1Password

```sh
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.1password.SSH_AUTH_SOCK.plist
```

Se persistir: item errado do 1Password mapeado pro host. Corrige no app,
ou fixa via `Host <nome>` em `~/.ssh/config`, antes do `Include`.

## `~/.ssh/authorized_keys`

Tem que ser arquivo local real, não symlink pro `$HOME/sync` (storage em nuvem) —
`sshd-session` (sandbox do macOS) não lê. Atualiza manual.

## Manter `wezterm-mux-server` sempre ligado (opcional)

```sh
mkdir -p ~/Library/LaunchAgents
ln -sf ~/dotfiles/cli/wezterm/com.wezterm.mux-server.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.wezterm.mux-server.plist
```
