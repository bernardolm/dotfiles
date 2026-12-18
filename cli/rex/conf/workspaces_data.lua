-- Workspaces (dados). Cada workspace vira uma sessão do Rex e cada aba, uma janela da sessão.

local home = os.getenv("HOME")
local env = require("conf.env")

-- username é o usuário do GitHub (GITHUB_USER), não o usuário do macOS ($USER). Sem a variável, o nome é "home".
local username = env("GITHUB_USER") or "home"

-- Pasta da organização do GitHub em ~/workspaces. Sem GITHUB_ORG definida, cai em ~/workspaces.
local org = env("GITHUB_ORG")
local work = home .. "/workspaces" .. (org and "/" .. org or "")

return {
	{ name = username, key = "1", cwd = home .. "/dotfiles" },
	{
		name = "plataforma",
		key = "2",
		cwd = home,
		tabs = {
			{ title = "github",      command = { "zsh", "-ic", "gh dash" } },
			{ title = "acao-lib",    cwd = work .. "/acao-lib" },
			{ title = "reflex-apps", cwd = work .. "/reflex-apps" },
			{ title = "plataforma",  cwd = work .. "/reflex-apps/internal/plataforma" },
		},
	},
	{
		name = "cloud",
		key = "3",
		cwd = home,
		tabs = {
			{ title = "github",     command = { "zsh", "-ic", "gh dash" } },
			{ title = "gcp",        cwd = work .. "/cloud/gcp/terraform" },
			{ title = "cloudflare", cwd = work .. "/cloud/cloudflare/terraform" },
			{ title = "cloud",      cwd = work .. "/cloud" },
			{ title = "vm-04",      command = { "zsh", "-ic", "ssh vm-04; exec zsh" } },
		},
	},
	{
		name = "network",
		key = "4",
		cwd = home,
		tabs = {
			{
				title = "vpn",
				command = {
					"zsh", "-ic",
					"read -q '?Iniciar a VPN? [y/N] ' && { echo; source ~/dotfiles/cli/bin/vpn.zsh && vpn; }; exec zsh",
				},
			},
		},
	},
}
