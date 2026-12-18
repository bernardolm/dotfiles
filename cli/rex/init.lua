-- Rex: configuração do usuário. Carregada pelo servidor do Rex; recarregue com `rex config reload`.
-- Cada assunto fica em um arquivo de conf/ (como o kitty faz com conf/*.conf).
-- Aparência, fonte, cursor, notificações e afins não ficam aqui (o Rex só as expõe como ações do app):
-- elas estão em setup/*.lua, aplicadas pela ação "Apply Setup" (conf/setup.lua).
-- Docs: https://www.superlogical.com/rex/docs/customize/config

require("conf.keys") -- nova e fechar sessão (aba do kitty), recarregar
require("conf.leader") -- líder ctrl+a
require("conf.workspaces") -- workspaces como sessões (dados em conf/workspaces_data.lua)
require("conf.status") -- status na paleta
require("conf.setup") -- ação que aplica setup/*.lua no app
