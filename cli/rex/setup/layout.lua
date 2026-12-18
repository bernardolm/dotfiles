-- Margem interna da janela e barra de abas sempre visível, no topo
-- (kitty window_padding_width 5 10, tab_bar_edge top; WezTerm tab_bar_at_bottom = false).
return {
	{ "client.setting.interface.pane_padding.horizontal", { value = 10 } },
	{ "client.setting.interface.pane_padding.vertical", { value = 5 } },
	{ "client.setting.interface.toolbar.layout", { value = "above" } },
	{ "client.setting.interface.toolbar.auto_hide_toolbar", { value = "always_show" } },
	{ "client.setting.interface.tabs.color", { value = "always" } },
}
