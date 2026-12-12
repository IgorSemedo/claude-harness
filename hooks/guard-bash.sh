#!/usr/bin/env bash
# PreToolUse/Bash: bloqueia comandos destrutivos antes de rodar.
# Sair com código 2 bloqueia a ação; o texto em stderr volta ao modelo.
cmd=$(jq -r '.tool_input.command // ""')
perigo='rm -rf? +(/|~|\*|\$HOME)( |$)|git push .*(-f|--force)( |$)|git reset --hard|git clean -[a-z]*f|DROP +(TABLE|DATABASE)|TRUNCATE +TABLE|chmod -R 777|(curl|wget)[^|]*\| *(sudo +)?(ba)?sh|(cat|less|head|tail|more) +[^|;]*\.env( |$)'
if printf '%s' "$cmd" | grep -Eiq "$perigo"; then
  echo "Bloqueado pelo harness (~/.claude/hooks/guard-bash.sh): '$cmd'. Explique ao usuário por que precisa disso ou use uma alternativa segura." >&2
  exit 2
fi
exit 0
