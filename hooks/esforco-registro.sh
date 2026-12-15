#!/usr/bin/env bash
# UserPromptSubmit e Stop: grava uma linha por evento em ~/.local/state/claude-esforco/AAAA-MM-DD.jsonl
# (horário local, sessão, pasta, tipo e, no /task, o card). É a base do /esforco-do-dia: o tempo vem destes
# horários, não da memória de ninguém. Não grava o texto das mensagens. Nunca escreve na saída nem falha.
entrada=$(cat)
dir="$HOME/.local/state/claude-esforco"
evento=$(jq -r '.hook_event_name // ""' <<<"$entrada" 2>/dev/null)
sessao=$(jq -r '.session_id // ""' <<<"$entrada" 2>/dev/null)
cwd=$(jq -r '.cwd // ""' <<<"$entrada" 2>/dev/null)
[[ "$sessao" =~ ^[A-Za-z0-9_-]+$ ]] || exit 0

tipo="" task=""
case "$evento" in
  Stop) tipo=stop ;;
  UserPromptSubmit)
    prompt=$(jq -r '.prompt // ""' <<<"$entrada" 2>/dev/null)
    # Relatório de subagente chega como mensagem, mas não é atividade do usuário.
    case "${prompt:0:200}" in "Another Claude session sent a message:"*|*"<agent-message from="*) exit 0 ;; esac
    if [[ "$prompt" =~ ^/([a-z0-9-]+:)?task-end([[:space:]]|$) ]]; then
      tipo=task-end
    elif [[ "$prompt" =~ ^/([a-z0-9-]+:)?task[[:space:]]+(\[[0-9]{3,7}\][[:space:]]-[[:space:]][^[:cntrl:]]+) ]]; then
      tipo=task; task=${BASH_REMATCH[2]}
    else
      tipo=prompt
    fi ;;
  *) exit 0 ;;
esac

mkdir -p "$dir" 2>/dev/null || exit 0
jq -nc --arg ts "$(date +%Y-%m-%dT%H:%M:%S%z)" --arg s "$sessao" --arg c "$cwd" --arg t "$tipo" --arg k "$task" \
  '{ts:$ts, sessao:$s, cwd:$c, tipo:$t} + (if $k != "" then {task:$k} else {} end)' \
  >> "$dir/$(date +%F).jsonl" 2>/dev/null
exit 0
