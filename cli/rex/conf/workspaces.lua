-- Workspaces: no WezTerm são workspaces, no kitty são sessões (workspaces.conf).
-- No Rex cada workspace é uma sessão, e cada aba do workspace é uma janela da sessão. Os dados ficam em workspaces_data.lua.

local home = os.getenv("HOME")
local shell = "com.superlogical.terminal.shell"
local workspaces = require("conf.workspaces_data")

local function tab_window(ws, tab)
	local options = { cwd = tab.cwd or ws.cwd }
	if tab.command then
		options.command = tab.command
		options.shell = "none"
	end
	return {
		window_label = tab.title,
		layout = rex.layout.block { flavor = shell, options = options },
	}
end

local function find_session(label)
	local list = rex.call("session.list")
	for _, s in ipairs(list and list.sessions or {}) do
		if s.label == label then
			return s.session_id
		end
	end
end

-- Vai para a sessão do workspace, criando-a (com as abas definidas) se ainda não existe.
local function open_workspace(ws)
	local session_id = find_session(ws.name)
	if not session_id then
		local windows = {}
		for _, tab in ipairs(ws.tabs or { {} }) do
			windows[#windows + 1] = tab_window(ws, tab)
		end
		local created, err = rex.call("session.create", { label = ws.name, initial_windows = windows })
		if not created then
			rex.log("error", "session.create " .. ws.name .. ": " .. tostring(err))
			return
		end
		session_id = created.session_id
	end
	rex.client.queue("session.select", { session_id = session_id })
end

-- ctrl+cmd+1..4: vai para o workspace (kitty: goto_session; WezTerm: SwitchToWorkspace).
for _, ws in ipairs(workspaces) do
	local name = "workspace_" .. ws.name
	rex.action {
		name = name,
		title = "Workspace: " .. ws.name,
		category = "Dotfiles",
		run = function()
			open_workspace(ws)
		end,
	}
	rex.bind("ctrl+cmd+" .. ws.key, name)
end

-- ctrl+cmd+w e ctrl+cmd+h: lista fuzzy das sessões existentes.
rex.bind("ctrl+cmd+w", "session.switch")
rex.bind("ctrl+cmd+h", "session.switch")

-- ctrl+cmd+n: cria uma sessão com o nome digitado (WezTerm: PromptInputLine).
rex.action {
	name = "workspace_new",
	title = "Workspace: new (ask name)",
	category = "Dotfiles",
	run = function()
		local label = rex.ui.input { title = "Nome do novo workspace" }
		if not label or #label == 0 then
			return
		end
		open_workspace { name = label, cwd = home }
	end,
}
rex.bind("ctrl+cmd+n", "workspace_new")
