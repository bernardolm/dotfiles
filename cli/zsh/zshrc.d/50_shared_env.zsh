# Variáveis de ambiente compartilhadas entre as máquinas.
export GITHUB_ORG=acao-da-cidadania
export GITHUB_USER=bernardolm

# Outras variáveis, guardadas fora do repositório em ~/sync/shared/env (linhas `NOME=valor`; `set -a` exporta tudo).
[[ -r "$HOME/sync/shared/env" ]] || return 0

set -a
. "$HOME/sync/shared/env"
set +a
