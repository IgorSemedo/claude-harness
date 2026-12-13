#!/usr/bin/env bash
# SessionStart: põe o estado do trabalho no contexto sem depender de gatilho.
# compact: recarrega o estado do item ativo (marcado pelo estado-prompt.sh).
# startup/clear: carrega a tarefa pela branch com id (lida do .git/HEAD, sem rodar git) ou lista até
# 8 tarefas com estado.md. Sempre lembra os gatilhos. resume: nada. Nunca bloqueia: sai com 0.
entrada=$(cat)
sessao=$(jq -r '.session_id // "sem-sessao"' <<<"$entrada" 2>/dev/null)
origem=$(jq -r '.source // ""' <<<"$entrada" 2>/dev/null)
pasta=$(jq -r '.cwd // ""' <<<"$entrada" 2>/dev/null); [ -n "$pasta" ] || pasta=$PWD
marcas="${XDG_RUNTIME_DIR:-/tmp}/claude-estado/$sessao"
[ "$origem" = resume ] && exit 0
mkdir -p "$marcas" 2>/dev/null

mostrar() {  # $1 = chave, $2 = arquivo, $3 = título
  touch "$marcas/carregado-$1" 2>/dev/null
  printf '%s\n' "$2" > "$marcas/ativo" 2>/dev/null
  echo "## Estado de $3 ($2)"
  echo "Fonte da verdade deste trabalho. Proposta que contraria uma decisão daqui: diga isso e pergunte."
  echo "Decisão nova, passo concluído, onde parou e próximo passo: registre neste arquivo no mesmo turno."
  cat "$2"
}

if [ "$origem" = compact ]; then
  ativo=$(head -1 "$marcas/ativo" 2>/dev/null)
  if [ -n "$ativo" ] && [ -r "$ativo" ]; then
    case "$ativo" in
      */vault/tarefas/*) chave=$(basename "$(dirname "$ativo")"); chave=${chave#tarefa@}; titulo="tarefa@$chave" ;;
      *) chave=harness; titulo=harness ;;
    esac
    echo "Contexto compactado. O resumo é memória, não fonte da verdade: siga o estado abaixo e confira no código antes de agir."
    mostrar "$chave" "$ativo" "$titulo"
  fi
  exit 0
fi

# startup/clear: branch do repositório em que a sessão abriu
branch=""; d=$pasta
while [ -n "$d" ] && [ "$d" != / ]; do
  if [ -f "$d/.git/HEAD" ]; then head_arq="$d/.git/HEAD"; break; fi
  if [ -f "$d/.git" ]; then g=$(sed -n 's/^gitdir: //p' "$d/.git"); case "$g" in /*) ;; *) g="$d/$g" ;; esac; head_arq="$g/HEAD"; break; fi
  d=$(dirname "$d")
done
[ -n "${head_arq:-}" ] && branch=$(sed -n 's#^ref: refs/heads/##p' "$head_arq" 2>/dev/null)
carregou=""
for id in $(grep -oE '[0-9]{5,}' <<<"$branch"); do
  estado=$(ls -d "$HOME"/vault/tarefas/*/tarefa@"$id"/estado.md 2>/dev/null | head -1)
  if [ -n "$estado" ] && [ -r "$estado" ]; then
    mostrar "$id" "$estado" "tarefa@$id (branch $branch)"
    echo
    echo "Primeiro turno desta sessão: só o briefing, sem alterar nada (objetivo, onde parou, estado conferido"
    echo "no código e no git, decisões esperando e o próximo passo)."
    carregou=1; break
  fi
done
if [ -z "$carregou" ]; then
  lista=$(ls -t "$HOME"/vault/tarefas/*/tarefa@*/estado.md 2>/dev/null | head -8)
  if [ -n "$lista" ]; then
    echo "Tarefas com estado (mais recentes primeiro). Se o pedido for sobre uma delas, leia o estado antes de agir:"
    while IFS= read -r e; do
      t=$(basename "$(dirname "$e")"); p=$(basename "$(dirname "$(dirname "$e")")")
      prox=$(awk '/^# Próximo passo/{f=1;next} /^# /{f=0} f&&NF{print;exit}' "$e")
      echo "- $t ($p): ${prox:-sem próximo passo anotado}"
    done <<<"$lista"
  fi
fi
echo "Atalhos: tarefa@<id> carrega o estado de uma tarefa; harness@ carrega o README do harness."
exit 0
