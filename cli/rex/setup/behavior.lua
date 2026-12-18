-- Teclado, seleção e links (kitty macos_option_as_alt yes, copy_on_select yes, allow_hyperlinks, open_url_with).
return {
	{ "client.setting.terminal.keyboard.option", { value = "sends_alt" } },
	{ "client.setting.terminal.selection.copy_on_select", { value = true } },
	{ "client.setting.terminal.links.custom_schemes", { value = "ask" } },
}
