# Coloca o `rex` no PATH. Dentro de um terminal do Rex, ele já define REX_BIN_DIR; nos outros terminais (kitty, WezTerm)
# usa o caminho fixo do servidor local (Versions/Current acompanha as atualizações). Vai à frente do PATH para casar com o servidor.
__rex_bin_dir="${REX_BIN_DIR:-$HOME/Library/Application Support/com.superlogical.rex/RexServer/Versions/Current/Rex Server.app/Contents/MacOS}"
if [[ -x "$__rex_bin_dir/rex" ]]; then
	path=("$__rex_bin_dir" ${path:#"$__rex_bin_dir"})
fi
unset __rex_bin_dir
