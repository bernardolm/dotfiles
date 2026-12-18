-- Lê uma variável de ambiente. O servidor do Rex é aberto pelo macOS, sem as variáveis do seu shell,
-- então, se ela não estiver no ambiente dele, pergunta a um zsh interativo (que lê ~/.zshenv, ~/.zshrc etc.).
return function(name)
	local value = os.getenv(name)
	if value and value ~= "" then
		return value
	end
	local r = rex.exec({ "/bin/zsh", "-ic", 'printf "<<%s>>" "$' .. name .. '"' }, { timeout = 5 })
	value = r and r.ok and r.stdout:match("<<(.-)>>") or ""
	return value ~= "" and value or nil
end
