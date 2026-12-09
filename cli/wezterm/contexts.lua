local wezterm = require "wezterm"
local act = wezterm.action

-- Um workspace por contexto de trabalho (baseado no uso real):
--   acao        -> repositórios da Ação da Cidadania (reflex-apps, acao-lib, data-hub, cloud...)
--   bernardolm  -> projetos pessoais e dotfiles
--   infra       -> VPN, VMs e servidores (ssh, gcloud, terraform), a partir do home
local home = wezterm.home_dir

local contexts = {
	{ name = "bernardolm", key = "1", cwd = home .. "/dotfiles" },
	{
		name = "plataforma",
		key = "2",
		cwd = home,
		tabs = {
			{ title = "github",      args = { "zsh", "-ic", "gh dash" } },
			{ title = "acao-lib",    cwd = home .. 'workspaces/acao-da-cidadania/acao-lib' },
			{ title = "reflex-apps", cwd = home .. 'workspaces/acao-da-cidadania/reflex-apps' },
			{ title = "plataforma",  cwd = home .. 'workspaces/acao-da-cidadania/reflex-apps/internal/plataforma' },
		},
	},
	{
		name = "cloud",
		key = "3",
		cwd = home,
		tabs = {
			{ title = "github",     args = { "zsh", "-ic", "gh dash" } },
			{ title = "gcp",        cwd = home .. 'workspaces/acao-da-cidadania/cloud/gcp/terraform' },
			{ title = "cloudflare", cwd = home .. 'workspaces/acao-da-cidadania/cloud/cloudflare/terraform' },
			{ title = "cloud",      cwd = home .. 'workspaces/acao-da-cidadania/cloud' },
			{ title = "vm-04",      args = { "zsh", "-ic", "ssh vm-04; exec zsh" } },
		},
	},
	{
		name = "network",
		key = "4",
		cwd = home,
		tabs = {
			{ title = "vpn", args = { "zsh", "-ic", "read -q '?Iniciar a VPN? [y/N] ' && { echo; source ~/dotfiles/cli/bin/vpn.zsh && vpn; }; exec zsh" } },
		},
	},
}

-- Cria o workspace (com as abas definidas em `tabs`) se ele ainda não existe.
local function ensure(ctx)
	local mux = wezterm.mux
	for _, name in ipairs(mux.get_workspace_names()) do
		if name == ctx.name then
			return
		end
	end
	local tabs = ctx.tabs or { {} }
	local first, _, mux_window = mux.spawn_window { workspace = ctx.name, cwd = ctx.cwd, args = tabs[1].args }
	if tabs[1].title then
		first:set_title(tabs[1].title)
	end
	for i = 2, #tabs do
		local tab = mux_window:spawn_tab { cwd = ctx.cwd, args = tabs[i].args }
		if tabs[i].title then
			tab:set_title(tabs[i].title)
		end
	end
	first:activate()
end

return function(config)
	config.default_workspace = contexts[1].name
	config.keys = config.keys or {}

	-- CTRL+ALT+1/2/3: vai para o contexto (cria o workspace se ainda não existe).
	for _, ctx in ipairs(contexts) do
		table.insert(config.keys, {
			key = ctx.key,
			mods = "CTRL|SUPER",
			action = wezterm.action_callback(function(window, pane)
				ensure(ctx)
				window:perform_action(act.SwitchToWorkspace { name = ctx.name }, pane)
			end),
		})
	end

	-- CTRL+ALT+w: lista fuzzy dos workspaces existentes.
	table.insert(config.keys, {
		key = "w",
		mods = "CTRL|SUPER",
		action = act.ShowLauncherArgs { flags = "FUZZY|WORKSPACES" },
	})

	-- CTRL+ALT+n: cria um workspace com o nome digitado.
	table.insert(config.keys, {
		key = "n",
		mods = "CTRL|SUPER",
		action = act.PromptInputLine {
			description = "Nome do novo workspace",
			action = wezterm.action_callback(function(window, pane, line)
				if line and #line > 0 then
					window:perform_action(act.SwitchToWorkspace { name = line }, pane)
				end
			end),
		},
	})

	-- Ao abrir o WezTerm: cria os três contextos e deixa o primeiro ativo.
	wezterm.on("gui-startup", function(cmd)
		local mux = wezterm.mux
		if #mux.all_windows() > 0 then
			return
		end
		for i = #contexts, 1, -1 do
			ensure(contexts[i])
		end
		mux.set_active_workspace(contexts[1].name)
	end)

	return config
end
