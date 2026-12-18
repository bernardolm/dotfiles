-- Atividade de agentes nas abas (WezTerm attention; kitty bell_on_tab). Sem Dock, som nem notificação do sistema
-- (kitty macos_dock_badge_on_bell never, enable_audio_bell no, notify_on_cmd_finish never).
return {
	{ "client.setting.notifications.activity.tab_activity", { value = true } },
	{ "client.setting.notifications.activity.dock_badge", { value = false } },
	{ "client.setting.notifications.activity.sounds", { value = false } },
	{ "client.setting.notifications.activity.system_notifications", { value = false } },
}
