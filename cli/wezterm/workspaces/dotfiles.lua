return {
	label = "Dotfiles",
	setup = function(_, pane)
		pane:send_text("cd ~/dotfiles\n")
	end,
}
