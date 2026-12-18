-- Margem interna da janela e barra de abas sempre visível, no topo
-- (kitty window_padding_width 5 10, tab_bar_edge top; WezTerm tab_bar_at_bottom = false).
return {
	-- Espaço, em pixels, à esquerda e à direita do texto (kitty: window_padding_width, segundo valor).
	-- { "client.setting.interface.pane_padding.horizontal", { value = 10 } },
	-- Espaço, em pixels, abaixo do texto e acima dele quando o cabeçalho do painel está oculto (kitty: primeiro valor).
	-- { "client.setting.interface.pane_padding.vertical", { value = 5 } },
	-- Onde ficam a barra de abas e a barra de ferramentas: above (acima dos painéis), left ou right.
	-- { "client.setting.interface.toolbar.layout", { value = "above" } },
	-- Barra sempre visível (always_show), só ao passar o mouse (on_hover) ou oculta (hidden).
	-- { "client.setting.interface.toolbar.auto_hide_toolbar", { value = "always_show" } },
	-- Quando os ícones das abas aparecem coloridos: always, active_panes, active_tabs ou never.
	-- { "client.setting.interface.tabs.color", { value = "always" } },
}
