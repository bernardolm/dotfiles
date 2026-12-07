# Plugins do WezTerm: o que cada um faz

Referência para entender cada plugin e ver cada um funcionando. A fonte é o README de cada repositório e os `config.lua` desta pasta. O que não foi confirmado está marcado.

## Como a config trata os plugins

- Cada plugin tem uma pasta `plugins/<owner>_<repo>/`. O `init.lua` carrega o plugin (com os workarounds dele). O `config.lua`, quando existe, guarda as opções e os atalhos que a config aplica.
- `plugins.lua` só orquestra: carrega e aplica na ordem certa.
- **Carregam sempre** todos os plugins que não competem entre si.
- **Competem** os que desenham a tela. Dois deles desenhando a mesma barra ou o mesmo título de aba se sobrescrevem, e o resultado é um pisca-pisca. Por isso esses só carregam quando são o escolhido:
  - barras e abas: `bar`, `tabline`, `mosaic`, `widgets`, `wezterm_status` + `wezterm_tabs`, `quota_limit`, `agent_quota`, `agent_deck`, `theme_rotator`;
  - `sync_panes`, que escreve no status e faz o mesmo papel do `panes_in_sync`.
- Escolher a barra: `WEZTERM_STATUS_RENDERER=bar|tabline|mosaic|widgets|wezterm-status|quota-limit|agent-quota|agent-deck|theme-rotator` (padrão `bar`). Exemplo para testar uma outra barra:

  ```sh
  WEZTERM_STATUS_RENDERER=tabline wezterm start
  ```

- Os temas e visuais também disputam a mesma coisa (cores, fundo): `kanagawa`, `neapsix`, `electric`, `window_tint`, `lantern`, `theme_rotator`. Ative um por vez. O seu `bernardolm_themes` já troca o esquema de cor a cada aba e sobrepõe `color_scheme`.
- Os atalhos de plugin nunca sobrescrevem os de `keys.lua`. Se houver conflito, o aviso vai para o log.
- Validar a config: `WEZTERM_LOG=info wezterm ls-fonts 2>&1 >/dev/null | grep -E 'ERROR|WARN'`.
- Mudou um `config.lua` de plugin: toque o `wezterm.lua` ou use `Ctrl+Shift+R` (o recarregamento automático não vê arquivos carregados por `dofile`).

## Ativar um plugin que ainda não está aplicado

1. Crie `plugins/<pasta>/config.lua` no formato `return function(config, plugin, plugins, bind) plugin.api.apply_to_config(config, {...}) end` (veja qualquer `config.lua` existente como modelo).
2. Em `plugins.lua`, adicione `configure("<alias>", "<pasta>")` na lista de `configure(...)`.
3. Se for uma barra, adicione também a entrada em `status_plugins` e use `WEZTERM_STATUS_RENDERER`.

Legenda: **ativo** = aplicado hoje pelo `plugins.lua`. **carregado** = carrega, mas ninguém o aplica. **sob demanda** = só carrega quando escolhido. O líder é `CTRL+a`.

---

## Barra de status e abas (um por vez)

| Plugin | Estado | O que faz |
| --- | --- | --- |
| `bar` (adriankarlen/bar.wezterm) | **ativo**, no topo | Barra de abas inspirada no tmux do Rosé Pine. Mostra workspace, programa e abas à esquerda; usuário, host, hora e diretório à direita. Exige `enable_tab_bar = true`. Opção `position = "top"\|"bottom"`. |
| `tabline` (michaelbrusegard/tabline.wez) | sob demanda | Barra de abas configurável, inspirada no lualine do Neovim, com seções e temas. |
| `mosaic` (sravioli/mosaic.wz) | sob demanda | Barra de abas e status modular (presets como `powerline`), com módulos. |
| `widgets` (usrivastava92/widgets.wez) | sob demanda | Widgets de CPU, RAM, bateria, rede, disco, para encaixar no status. |
| `wezterm_status` + `wezterm_tabs` (yriveiro) | sob demanda | Barra de status (modo, bateria, host, diretório, data) e barra de abas configurável. Os dois vão juntos. |
| `quota_limit` (edengibson/wezterm-quota-limit) | sob demanda | Mostra no status o consumo do Claude (janela de 5h e de 7d, com previsão de esgotar). Exige Claude Code autenticado. |
| `agent_quota` (m-marbouh/agent-quota.wezterm) | sob demanda | Mostra no status o uso de Claude e Codex (e outros, opcionais), com contagem regressiva. Exige Claude Code e/ou Codex autenticados. |
| `agent_deck` (eric162/wezterm-agent-deck) | sob demanda | Pontos de status nas abas para agentes de IA (Claude Code, OpenCode, Aider) e notificações quando um precisa de você. |
| `theme_rotator` (koh-sh/wezterm-theme-rotator) | sob demanda | Troca entre todos os temas nativos por atalho e mostra o nome do tema no status. As teclas são configuráveis (`next_theme_key`, `prev_theme_key`, `random_theme_key`); `Cmd+Shift+D` volta ao tema padrão. |
| `attention` (pro-vi/wezterm-attention) | **ativo** | Marca a aba conforme o agente: robô piscando (trabalhando), check (terminou), exclamação (precisa de você). Funciona com Claude Code, Codex, Pi e `agy`. Já tem o CLI compilado e os hooks registrados em `~/.claude/settings.json` e `~/.codex/hooks.json`. `Alt+b` marca a aba para revisão e `Alt+m` silencia. Compõe com o seu `format-tab-title`. |

## Workspaces e sessões

| Plugin | Estado | O que faz | Como ver |
| --- | --- | --- | --- |
| `workspace_manager` (ryanmsnyder) | **ativo** | Seletor unificado de workspaces com busca, ordem por uso recente e salvamento em disco. | `LEADER+s` abre o seletor; `LEADER+Shift+s` volta ao workspace anterior. |
| `harbor` (sravioli/harbor.wz) | **ativo** | Seletor de workspaces e projetos, com salvar e restaurar sessão. | `LEADER+Shift+P` abre; `LEADER+Alt+s` salva; `LEADER+Alt+r` restaura. |
| `sessionizer` (mikkasendke) | **ativo** | Menu configurável para trocar de workspace ou abrir projetos, inspirado no tmux-sessionizer. | `LEADER+e`. Usa `~/dotfiles` e `~/workspaces/bernardolm`. |
| `workspacesionizer` (vieitesss) | **ativo** | Escolhe workspace a partir de pastas, como o tmux-sessionizer. | `LEADER+o`. |
| `workspace_picker` (isseii10) | **ativo** | Seletor de workspaces com busca; integra com zoxide (não instalado aqui). | `LEADER+w`. |
| `wsinit` (juanracm) | **ativo** | Workspaces definidos em arquivos Lua, com acesso à API `wezterm.mux`. | `LEADER+i`. Os arquivos ficam em `workspaces/` (há `dotfiles.lua`). |
| `sessions` (abidibo/wezterm-sessions) | **ativo** | Salva, carrega, restaura, edita e apaga sessões (layout, diretórios, processos). | `Alt+s` salva, `Alt+l` carrega, `Alt+r` restaura, `Alt+a` liga/desliga autosave, `Alt+f` duplica. |
| `resurrect` (MLFlexer) | **ativo** | Salva e restaura janelas, abas, painéis e texto, como o tmux-resurrect. O projeto está arquivado. | `Alt+Shift+w` salva; `Alt+Shift+r` abre o seletor para restaurar. |
| `tabsets` (srackham) | **ativo** | Salva e carrega conjuntos de abas com nome. Não é mais mantido. | `LEADER+Shift+S` salva, `L` carrega, `D` apaga, `R` renomeia. |
| `pinned_tabs` (selectnull) | **ativo** | Associa uma tecla a uma aba (em um diretório, ou rodando um programa); a mesma tecla sempre volta a ela. | `Ctrl+Alt+1` (`dotfiles`) e `Ctrl+Alt+2` (`workspaces`). |
| `quick_domains` (davidrr-f) | **ativo** | Busca e anexa a domínios (SSH) rapidamente. Marcado como obsoleto pelo autor. | `LEADER+d` anexa; `LEADER+Shift+v/h` divide. Usa o seu `~/.ssh/config`. |
| `smart_workspace_switcher` (MLFlexer) | carregado | Troca de workspace com busca difusa e zoxide. Arquivado. Precisa do `zoxide` (não instalado). | Não confirmado o atalho padrão; veja `apply_to_config` no README. |

## Painéis

| Plugin | Estado | O que faz | Como ver |
| --- | --- | --- | --- |
| `panes_in_sync` (agergec) | **ativo** | Tudo o que você digita vai para todos os painéis da aba (como `synchronize-panes` do tmux), com cor própria e marca na aba. Também move painéis. | `Ctrl+Shift+F9` liga/desliga a sincronia; `F10` exclui um painel; `F11` abre o mover. Está com `layout = "us"`. |
| `sync_panes` (annie444) | sob demanda | Faz o mesmo que `panes_in_sync`, com distintivo `SYNC` no status. Use um dos dois, não os dois. | Padrão `Ctrl+Shift+E` (se ativado). |
| `cmd_sender` (aureolebigben) | **ativo** | Envia um comando para vários painéis. | `Ctrl+Shift+F8`. |
| `stack` (bad-noodles/stack.wez) | **ativo** | Modo "pilha": vários painéis, mas só um visível por vez. | `Ctrl+Shift+Alt+s` cria, `j` próximo, `k` anterior. |
| `pivot_panes` (chrisgve) | **ativo** | Alterna painéis adjacentes entre divisão horizontal e vertical. | `Ctrl+Shift+Alt+p`. |
| `wez_pain_control` (sei40kr) | **ativo** | Atalhos do tmux-pain-control: navegar, redimensionar e dividir painéis. | `LEADER+h/j/k/l` navega; `LEADER+Shift+H/J/K/L` redimensiona (5 células); `LEADER+-` e `LEADER+Shift+\|` dividem. |
| `wez_tmux` (sei40kr) | carregado | Porta os atalhos do tmux (só teclas, sem sessões). O prefixo padrão é `Ctrl+b`. Pode conflitar com as teclas de outros plugins de painéis. | Veja o README do repositório. |
| `toggle_terminal` (zsh-sage) | **ativo** | Abre e fecha um terminal pequeno embaixo da aba (20% da altura). | `Ctrl+;`. |

## Comandos, busca e utilidades

| Plugin | Estado | O que faz | Como ver |
| --- | --- | --- | --- |
| `cmdpicker` (abidibo) | **ativo** | Paleta de comandos com busca difusa em todos os seus atalhos. | `LEADER+Space`. |
| `quickselect` (quantonganh) | **ativo** | Abre no Helix os erros de build que aparecem no terminal. Precisa do `hx`. | `LEADER+q`. |
| `replay` (btrachey) | **ativo** | Lê a saída de comandos e cola no próximo prompt algo útil (ex.: o URL do pull request depois de `git push`, já com `open`). | `LEADER+y`. |
| `gist_sync` (dfsramos/wezterm-sync) | **ativo** | Sincroniza a config com um Gist privado do GitHub entre máquinas. Pede um token na primeira vez. | Paleta de comandos (`Ctrl+Shift+P`), digite "Sync". Dependência: `curl`. |
| `passrelay` (dfaerch) | **ativo** | Busca senhas em um gerenciador externo (1Password via `op`) e as digita no terminal. | `Ctrl+Alt+p`. Lista os itens com a tag `wezterm`. |
| `keys_bypass` (KawaiiSelbst) | **ativo** | Quando `tmux` ou `zellij` está em primeiro plano, o WezTerm ignora algumas teclas para elas chegarem ao programa. | Automático (`Ctrl+b`, `Alt+q`, `Ctrl+q`, `Ctrl+Shift+h`). |
| `nu_utf8_hack` (KawaiiSelbst) | **ativo** | Corrige letras maiúsculas cirílicas no Nushell. Só tem efeito com o `nu` em primeiro plano (não instalado aqui). | Automático. |
| `presentation` (xarvex) | carregado | Modo apresentação que liga e desliga, e depois volta às suas configurações. | Atalho padrão `Ctrl+Alt+p` (conflita com `passrelay`). Veja o README. |
| `battery` (rootiest/battery.wez) | **ativo** | Módulo de bateria (carga e tempo restante) para usar em barras. Sozinho não desenha nada. | Aparece em barras que o usem. |

## Temas e visual (um por vez)

| Plugin | Estado | O que faz |
| --- | --- | --- |
| `lantern` (sravioli/lantern.wz) | **ativo** | Seletores interativos de esquema de cor, fonte e tamanho da fonte, com escolha persistida. `LEADER+Shift+T` (cores), `F` (fonte), `Z` (tamanho). |
| `kanagawa` (kanagawa-community) | carregado | Tema Kanagawa (variantes como wave). Veja o README para ativar. |
| `neapsix` (neapsix/wezterm) | carregado | Tema Rosé Pine, variantes `main`, `moon` e `dawn`. |
| `electric` (Tomauskasz/electric-control-room.wez) | carregado | Tema animado "sala de controle elétrica": ciano e preto, cursor elétrico e fundo animado (APNG). Opção `pause_when_idle`. Pesa 108 MB. |
| `window_tint` (william-ricchiuti) | carregado | Pinta a janela conforme o projeto (raiz do git) da aba ou painel ativo; cores mudam a cada início. |

## Bibliotecas para quem escreve plugins (sem efeito visual sozinhas)

| Plugin | O que é |
| --- | --- |
| `lib` (chrisgve/lib.wezterm) | Funções comuns: arquivos, strings, tabelas, caminhos. O `pivot_panes` depende dele (o workaround está em `chrisgve_pivot_panes.wezterm/init.lua`). |
| `dev` (chrisgve/dev.wezterm) | Descobre onde um plugin está instalado, em desenvolvimento ou em produção. |
| `listeners` (chrisgve/listeners.wezterm) | Registro de ouvintes de eventos com estado persistente. |
| `warp` (sravioli/warp.wz) | Pacote de utilitários (listas, matemática, tabelas, arquivos, `log`, `ribbon`). |
| `log` (sravioli/log.wz) | Log com tags e destinos configuráveis (overlay de debug, arquivo, memória). Hoje faz parte do `warp`. |
| `ribbon` (sravioli/ribbon.wz) | Monta texto formatado encadeando segmentos, para compor barras e títulos. Hoje faz parte do `warp`. |
| `memo` (sravioli/memo.wz) | Cache e estado com expiração, guardado em `wezterm.GLOBAL`. |
| `warden` (sravioli/warden.wz) | Validação de tipos e asserções (string, number, tabelas, enums, uniões...). |
| `sigil` (sravioli/sigil.wz) | Registro de ícones e cores com nome, para renderizar com `wezterm.format`. |
| `beacon` (sravioli/beacon.wz) | Verifica se há atualizações nos repositórios dos plugins instalados. |
| `stargaze` (sravioli/stargaze.wz) | Dá estrela no GitHub aos plugins instalados e remove a estrela dos removidos. É uma ação externa na sua conta: não ative sem querer. Tem `dry_run`. |

## Dependências que faltam nesta máquina

`zoxide` (`workspace_picker`, `smart_workspace_switcher`, e o `workspace_manager` está com `get_choices = false`), `fd` (`FdSearch` do `sessionizer`) e `nu` (`nu_utf8_hack`). Disponíveis: `hx` (`quickselect`), `op` (`passrelay`) e `curl` (`gist_sync`).
