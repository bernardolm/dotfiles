-- Fonte. Valores do kitty (VictorMono Thin, 16, cell_height 180%).
-- WezTerm usava Bold, tamanho 20 e line_height 1.4 (line_height 40 abaixo).
return {
	-- Família da fonte do terminal (kitty: font_family; WezTerm: font_with_fallback).
	{ "client.setting.terminal.typography.font",               { value = "VictorMono Nerd Font" } },
	-- Estilo (peso) da fonte: Thin, Light, Regular, Medium, Bold... (WezTerm usava Bold).
	-- { "client.setting.terminal.typography.style", { value = "Thin" } },
	-- Tamanho do texto, em pontos (kitty: font_size 16; WezTerm: 20).
	{ "client.setting.terminal.typography.size",               { value = 16 } },
	-- Espaço extra entre as linhas, em % da altura da célula: 0 é o padrão, 80 equivale ao cell_height 180% do kitty
	-- (WezTerm: line_height 1.4 = 40). O Rex aceita no máximo 100.
	-- { "client.setting.terminal.typography.line_height", { value = 80 } },
	-- Fontes usadas para os caracteres que a principal não tem (símbolos, ícones Nerd Font), em ordem.
	{ "client.setting.terminal.advanced_fonts.fallback_fonts", { value = "Agave, Monaco, Symbols Nerd Font Mono" } },
	-- Junta sequências como -> e != em um símbolo só, se a fonte tiver ligaduras.
	{ "client.setting.terminal.advanced_fonts.ligatures",      { value = true } },
}
