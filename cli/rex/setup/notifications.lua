-- Atividade de agentes nas abas (WezTerm attention; kitty bell_on_tab). Sem Dock, som nem notificação do sistema
-- (kitty macos_dock_badge_on_bell never, enable_audio_bell no, notify_on_cmd_finish never).
return {
	-- Mostra na aba o estado do programa (trabalhando, esperando você, terminou, erro), como o plugin attention do WezTerm.
	-- { "client.setting.notifications.activity.tab_activity", { value = true } },
	-- Contador de abas que precisam de atenção no ícone do Dock (kitty: macos_dock_badge_on_bell never).
	-- { "client.setting.notifications.activity.dock_badge", { value = false } },
	-- Som quando um programa fica bloqueado, dá erro ou termina (kitty: enable_audio_bell no).
	-- { "client.setting.notifications.activity.sounds", { value = false } },
	-- Notificação do macOS quando um programa muda de estado com o Rex em segundo plano (kitty: notify_on_cmd_finish never).
	-- { "client.setting.notifications.activity.system_notifications", { value = false } },
}
