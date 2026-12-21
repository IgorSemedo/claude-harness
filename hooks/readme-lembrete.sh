#!/usr/bin/env bash
# PostToolUse (Bash): depois de um git commit, se o último commit do harness (~/.claude) mexeu em hooks, skills,
# agentes, fluxos, ambientes ou settings.json sem tocar o README, lembra de atualizar O que existe.
# Não olha o diretório do comando: confere o HEAD do harness e só age se ele é recente (até 5 min), então um
# commit em outro repositório não dispara. Lembra uma vez por commit e por sessão. Alteração só em testes não
# conta. É lembrete: nunca falha nem bloqueia.
entrada=$(cat)
sessao=$(jq -r '.session_id // ""' <<<"$entrada" 2>/dev/null)
[[ "$sessao" =~ ^[A-Za-z0-9_-]+$ ]] || exit 0
comando=$(jq -r '.tool_input.command // ""' <<<"$entrada" 2>/dev/null)
re='(^|[^[:alnum:]_-])git[[:space:]]+([^|;&]*[[:space:]])?commit([[:space:]]|$)'
[[ "$comando" =~ $re ]] || exit 0
raiz="${HARNESS_DIR:-$HOME/.claude}"
git -C "$raiz" rev-parse --git-dir >/dev/null 2>&1 || exit 0
quando=$(git -C "$raiz" log -1 --format=%ct 2>/dev/null) || exit 0
(( $(date +%s) - quando <= 300 )) || exit 0
arquivos=$(git -C "$raiz" show --name-only --format= HEAD 2>/dev/null) || exit 0
grep -qx 'README.md' <<<"$arquivos" && exit 0
mexeu=$(grep -E '^(hooks|skills|agents|fluxos|ambientes)/|^settings\.json$' <<<"$arquivos" | grep -Ev '/testes/|_test\.py$')
[ -n "$mexeu" ] || exit 0
hash=$(git -C "$raiz" rev-parse --short HEAD 2>/dev/null)
estado="$HOME/.local/state/claude-esforco"
marca="$estado/readme-lembrete-$sessao"
[ "$(cat "$marca" 2>/dev/null)" = "$hash" ] && exit 0
mkdir -p "$estado" 2>/dev/null && printf '%s\n' "$hash" > "$marca" 2>/dev/null || exit 0
lista=$(head -4 <<<"$mexeu" | paste -sd, -)
texto="Commit no harness ($lista) sem o README. Se criou, removeu ou mudou o que um item faz, atualize O que existe no README neste turno e rode python3 -I ~/.claude/hooks/harness-check.py para conferir."
jq -nc --arg c "$texto" '{hookSpecificOutput:{hookEventName:"PostToolUse",additionalContext:$c}}'
exit 0
