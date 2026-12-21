#!/usr/bin/env bash
# PostToolUse (Bash): depois de um git commit dado por ssh numa VM (nexus, monitoria), mede o commit e avisa se
# passou do p90 dos PRs do time (9 arquivos ou 544 linhas adicionadas; mediana 2 e 23, medidos no nexus em
# 14/12/2026, ver 20-Areas/nexus/tamanho-dos-prs.md). O código fica na VM, então a medida é um segundo ssh
# (git show --numstat HEAD). Avisa uma vez por commit e por sessão. É aviso: nunca falha nem bloqueia, e qualquer
# falha (VM fora do ar, saída estranha, commit antigo) cala o hook.
MAX_ARQUIVOS=9
MAX_LINHAS=544
entrada=$(cat)
sessao=$(jq -r '.session_id // ""' <<<"$entrada" 2>/dev/null)
[[ "$sessao" =~ ^[A-Za-z0-9_-]+$ ]] || exit 0
comando=$(jq -r '.tool_input.command // ""' <<<"$entrada" 2>/dev/null)
re_commit='(^|[^[:alnum:]_-])git[[:space:]]+([^|;&]*[[:space:]])?commit([[:space:]]|$)'
re_ssh='(^|[^[:alnum:]_-])ssh[[:space:]]+([^|;&]*[[:space:]])?(nexus|monitoria)[[:space:]]'
re_repo='/sistema/([A-Za-z0-9_.-]+)'
[[ "$comando" =~ $re_commit ]] || exit 0
[[ "$comando" =~ $re_ssh ]] || exit 0
vm="${BASH_REMATCH[3]}"
[[ "$comando" =~ $re_repo ]] || exit 0
repo="${BASH_REMATCH[1]}"
# vm e repo só têm caracteres validados acima, então entram no comando remoto sem risco de injeção.
saida=$(timeout 10 ssh -o BatchMode=yes -o ConnectTimeout=3 "$vm" \
  "cd /sistema/$repo && git show --numstat --format='H:%h %ct' HEAD && echo NOW:\$(date +%s)" 2>/dev/null) || exit 0
hash=$(sed -n 's/^H:\([0-9a-f]\{4,40\}\) [0-9]*$/\1/p' <<<"$saida" | head -1)
criado=$(sed -n 's/^H:[0-9a-f]* \([0-9]*\)$/\1/p' <<<"$saida" | head -1)
agora=$(sed -n 's/^NOW:\([0-9]*\)$/\1/p' <<<"$saida" | tail -1)
[ -n "$hash" ] && [ -n "$criado" ] && [ -n "$agora" ] || exit 0
(( agora - criado <= 300 )) || exit 0
# Só produção: a régua do time quase não tem teste (14 de 212 commits de PR trazem teste novo), e na 168914 os testes
# eram 2/3 das linhas, então contá-los fazia o aviso disparar em ticket de tamanho normal.
read -r arquivos linhas < <(awk -F'\t' 'NF>=3 && $1 ~ /^([0-9]+|-)$/ && $3 !~ /(^|\/)(tests?|testes?)\// {f++; if ($1 != "-") a+=$1} END {print f+0, a+0}' <<<"$saida")
(( arquivos > MAX_ARQUIVOS || linhas > MAX_LINHAS )) || exit 0
estado="$HOME/.local/state/claude-esforco"
marca="$estado/commit-tamanho-$sessao"
[ "$(cat "$marca" 2>/dev/null)" = "$hash" ] && exit 0
mkdir -p "$estado" 2>/dev/null && printf '%s\n' "$hash" > "$marca" 2>/dev/null || exit 0
texto="Commit $hash em $repo ($vm): $arquivos arquivos e $linhas linhas adicionadas de produção (sem as pastas de teste), acima do p90 dos PRs do time no nexus ($MAX_ARQUIVOS arquivos, $MAX_LINHAS linhas; mediana 2 e 23). Se este commit é um ticket, ele passou do tamanho de PR: avise o usuário e volte ao /to-tickets para dividir, ou diga por que não cabe dividir. É só aviso."
jq -nc --arg c "$texto" '{hookSpecificOutput:{hookEventName:"PostToolUse",additionalContext:$c}}'
exit 0
