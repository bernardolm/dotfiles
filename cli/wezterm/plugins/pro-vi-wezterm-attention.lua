local tab_title_handler = require "lib.tab_title_handler"

return {
	-- Mantém o título das abas de lib/tab_title_handler (app|diretório|host);
	-- o plugin acrescenta o indicador do agente e a cor da aba.
	title_formatter = function(tab)
		return tab_title_handler(tab)
	end,
	-- Robô fixo em vez de piscando: evita redesenhar a barra a cada poll.
	indicators = {
		thinking_frames = { "\u{f167a} " },
	},
}
