-- Cursor: bloco, piscando, com rastro (kitty cursor_trail; WezTerm piscava sem suavização).
return {
	-- Formato do cursor: block, bar ou underline (kitty: cursor_shape block).
	-- { "client.setting.terminal.cursor.style", { value = "block" } },
	-- Velocidade do piscar: off, slow, normal, fast ou custom (normal = 500 ms).
	-- { "client.setting.terminal.cursor.blink", { value = "normal" } },
	-- Liga o rastro desenhado atrás do cursor quando ele se move (kitty: cursor_trail).
	-- { "client.setting.terminal.cursor.shaders", { value = true } },
	-- Efeito do rastro: warp, sweep, comet, blaze, rainbow etc. O kitty usava um rastro verde, que aqui não é configurável.
	{ "client.setting.terminal.cursor.shader", { value = "comet" } },
}
