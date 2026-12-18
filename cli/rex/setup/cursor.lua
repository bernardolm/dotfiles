-- Cursor: bloco, piscando, com rastro (kitty cursor_trail; WezTerm piscava sem suavização).
return {
	{ "client.setting.terminal.cursor.style", { value = "block" } },
	{ "client.setting.terminal.cursor.blink", { value = "normal" } },
	{ "client.setting.terminal.cursor.shaders", { value = true } },
	{ "client.setting.terminal.cursor.shader", { value = "comet" } },
}
