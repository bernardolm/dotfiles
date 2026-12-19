-- Teclado, seleção e links (kitty macos_option_as_alt yes, copy_on_select yes, allow_hyperlinks, open_url_with).
return {
	-- Tecla Option envia Alt (Esc+tecla) em vez de digitar caracteres especiais. Necessário para atalhos do readline,
	-- do tmux e de editores, como alt+b e alt+f (kitty: macos_option_as_alt yes).
	{ "client.setting.terminal.keyboard.option", { value = "sends_alt" } },
	-- Copia para a área de transferência assim que você seleciona texto com o mouse (kitty: copy_on_select yes).
	{ "client.setting.terminal.selection.copy_on_select", { value = true } },
	-- Links que abrem outros apps (ex.: zoommtg://, slack://): pergunta antes de abrir. Valores: ask, always, never.
	{ "client.setting.terminal.links.custom_schemes", { value = "ask" } },
	-- Fechar a última aba mantém a sessão aberta, sem abas, em vez de fechá-la. Valores: close_session, keep_session.
	{ "client.setting.interface.tab_closing.last_tab", { value = "keep_session" } },
}
