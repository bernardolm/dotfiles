#!/bin/zsh
# Script para abrir nova aba do Kitty na mesma pasta da aba anterior
# Usa o comando 'pwd' da aba anterior e executa o terminal nela

# Pega a lista de abas e suas pastas do comando 'kitty --list-sessions'
# O formato é: <session_id>:<working_directory>
sessions=$(kitty --list-sessions 2>/dev/null)

# Encontra a aba anterior (a última que não é a atual)
# O comando 'kitty' sem args mostra a aba atual
current_session=$(kitty --list-sessions 2>/dev/null | tail -1 | cut -d: -f1)

# Pega todas as abas exceto a atual
other_sessions=$(echo "$sessions" | grep -v "^${current_session}:" | tail -1)

if [ -n "$other_sessions" ]; then
    # Extrai a pasta da aba anterior
    prev_dir=$(echo "$other_sessions" | cut -d: -f2)
    # Abre nova aba na mesma pasta
    kitty --title "Nova aba" "$prev_dir"
else
    # Se não houver outras abas, abre na pasta do home
    kitty --title "Nova aba" ~
fi