#!/usr/bin/env bash
# UserPromptSubmit e PostToolUse (Bash, Edit, Write): lembra a sessão de anotar no diário do dia (diario.py).
# - UserPromptSubmit: na primeira mensagem depois que a sessão tem /task, uma linha com o card e o comando.
# - PostToolUse/Bash: depois de um git commit, uma linha pedindo a nota.
# - PostToolUse/Edit|Write: depois de gravar um estado.md de tarefa ou o README do harness (onde a sessão
#   registra decisão e análise sem commit). Edição por Bash (heredoc, python) não é vista; o commit cobre.
#   Os dois dividem o limite: no máximo uma vez a cada 20 minutos por sessão, e nunca se a sessão anotou nesse
#   intervalo (diario.py marca a nota em nota-<sessao>).
#   No estado.md de tarefa, a mesma linha lembra também da skill lembrar (conhecimento que serve a outra tarefa).
# É lembrete, não bloqueio: nunca falha nem impede nada. Não olha o texto das mensagens.
entrada=$(cat)
estado="$HOME/.local/state/claude-esforco"
evento=$(jq -r '.hook_event_name // ""' <<<"$entrada" 2>/dev/null)
sessao=$(jq -r '.session_id // ""' <<<"$entrada" 2>/dev/null)
[[ "$sessao" =~ ^[A-Za-z0-9_-]+$ ]] || exit 0
cmd='python3 ~/.claude/skills/esforco-do-dia/diario.py "<bullet>"'
agora=$(date +%s)
intervalo=${DIARIO_LEMBRETE_INTERVALO:-1200}
mtime() { stat -c %Y "$1" 2>/dev/null || echo 0; }

case "$evento" in
  UserPromptSubmit)
    prompt=$(jq -r '.prompt // ""' <<<"$entrada" 2>/dev/null)
    case "${prompt:0:200}" in "Another Claude session sent a message:"*|*"<agent-message from="*) exit 0 ;; esac
    marca="$estado/lembrete-inicio-$sessao"
    [ -e "$marca" ] && exit 0
    task=$(jq -r '.task // ""' "$HOME/.claude/session/$sessao.json" 2>/dev/null)
    [ -n "$task" ] || exit 0
    mkdir -p "$estado" 2>/dev/null && touch "$marca" 2>/dev/null || exit 0
    echo "Diário: esta sessão ($task) anota no diário do dia, sem o usuário pedir, ao fim de cada fase, ticket ou entrega: $cmd"
    ;;
  PostToolUse)
    case "$(jq -r '.tool_name // ""' <<<"$entrada" 2>/dev/null)" in
      Bash)
        comando=$(jq -r '.tool_input.command // ""' <<<"$entrada" 2>/dev/null)
        re='(^|[^[:alnum:]_-])git[[:space:]]+([^|;&]*[[:space:]])?commit([[:space:]]|$)'
        [[ "$comando" =~ $re ]] || exit 0
        texto="Commit feito. Se ele fechou uma fase, ticket ou entrega, anote no diário neste turno: $cmd"
        ;;
      Edit|Write)
        arquivo=$(jq -r '.tool_input.file_path // ""' <<<"$entrada" 2>/dev/null)
        case "$arquivo" in
          */tarefa@*/estado.md) lembrar=' Descobriu e conferiu na fonte algo que serve a outra tarefa? Grave com a skill lembrar. Se não, siga.' ;;
          */.claude/README.md) lembrar= ;;
          *) exit 0 ;;
        esac
        texto="Estado atualizado. Se registrou decisão, análise ou fase concluída, anote no diário neste turno: $cmd$lembrar"
        ;;
      *) exit 0 ;;
    esac
    (( agora - $(mtime "$estado/nota-$sessao") < intervalo )) && exit 0
    (( agora - $(mtime "$estado/lembrete-commit-$sessao") < intervalo )) && exit 0
    mkdir -p "$estado" 2>/dev/null && touch "$estado/lembrete-commit-$sessao" 2>/dev/null || exit 0
    jq -nc --arg c "$texto" '{hookSpecificOutput:{hookEventName:"PostToolUse",additionalContext:$c}}'
    ;;
esac
exit 0
