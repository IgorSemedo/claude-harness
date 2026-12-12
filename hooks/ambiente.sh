#!/usr/bin/env bash
# SessionStart: injeta as regras do ambiente de trabalho quando a sessão começa sob ~/projetos.
# Fora dessa pasta não imprime nada. A saída deste hook entra no contexto da sessão.
cwd=$(jq -r '.cwd // ""')
arquivo="$HOME/.claude/ambientes/selbetti-desenvolvimento.md"
case "$cwd" in
  "$HOME/projetos"|"$HOME/projetos/"*)
    [ -r "$arquivo" ] && cat "$arquivo" ;;
esac
exit 0
