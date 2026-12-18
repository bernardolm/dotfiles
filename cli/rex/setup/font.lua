-- Fonte. Valores do kitty (VictorMono Thin, 16, cell_height 180%).
-- WezTerm usava Bold, tamanho 20 e line_height 1.4 (line_height 40 abaixo).
return {
	{ "client.setting.terminal.typography.font", { value = "VictorMono Nerd Font" } },
	{ "client.setting.terminal.typography.style", { value = "Thin" } },
	{ "client.setting.terminal.typography.size", { value = 16 } },
	{ "client.setting.terminal.typography.line_height", { value = 80 } }, -- % a mais que a altura da célula
	{ "client.setting.terminal.advanced_fonts.fallback_fonts", { value = "Agave, Monaco, Symbols Nerd Font Mono" } },
	{ "client.setting.terminal.advanced_fonts.ligatures", { value = true } },
}
