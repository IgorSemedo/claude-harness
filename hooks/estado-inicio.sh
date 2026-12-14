#!/usr/bin/env bash
# SessionStart: lista as tarefas abertas no início e recarrega o estado ativo depois do compact.
# compact: reinjeta o fluxo da sessão e recarrega o estado do item ativo (marcado pelo estado-prompt.sh).
# startup/clear: lista até 8 tarefas abertas, sem carregar estado; a branch do diretório só rotula a linha.
# Sempre lembra os gatilhos. resume: nada. Nunca bloqueia: sai com 0.
entrada=$(cat)
. "$HOME/.claude/hooks/fluxo-lib.sh"
sessao=$(jq -r '.session_id // "sem-sessao"' <<<"$entrada" 2>/dev/null)
sessao_valida "$sessao" || sessao=sem-sessao  # vira caminho de pasta: nunca com / ou ..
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
  fluxo=$(fluxo_da_sessao "$sessao")
  [ -n "$fluxo" ] && fluxo_existe "$fluxo" && { mostrar_fluxo "$fluxo"; echo; }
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

# startup/clear: nunca carrega estado (só entra quando o usuário diz a tarefa ou usa tarefa@<id>).
# Lista até 8 tarefas abertas; encerrada = Próximo passo "Nenhum". A branch do diretório só rotula a linha.
branch=""; d=$pasta
while [ -n "$d" ] && [ "$d" != / ]; do
  if [ -f "$d/.git/HEAD" ]; then head_arq="$d/.git/HEAD"; break; fi
  if [ -f "$d/.git" ]; then g=$(sed -n 's/^gitdir: //p' "$d/.git"); case "$g" in /*) ;; *) g="$d/$g" ;; esac; head_arq="$g/HEAD"; break; fi
  d=$(dirname "$d")
done
[ -n "${head_arq:-}" ] && branch=$(sed -n 's#^ref: refs/heads/##p' "$head_arq" 2>/dev/null)
ids_branch=" $(grep -oE '[0-9]{5,}' <<<"$branch" | tr '\n' ' ')"
linhas=""; n=0
while IFS= read -r e; do
  [ -n "$e" ] || continue
  prox=$(awk '/^# Próximo passo/{f=1;next} /^# /{f=0} f&&NF{print;exit}' "$e")
  case "$prox" in [Nn]enhum|[Nn]enhum.) continue ;; esac
  t=$(basename "$(dirname "$e")"); p=$(basename "$(dirname "$(dirname "$e")")")
  [ -n "$prox" ] || prox="sem próximo passo anotado"
  [ ${#prox} -gt 80 ] && prox="${prox:0:80}..."
  rotulo=""; case "$ids_branch" in *" ${t#tarefa@} "*) rotulo=" (branch atual)" ;; esac
  linhas+="- $t ($p)$rotulo: $prox"$'\n'; n=$((n+1)); [ $n -ge 8 ] && break
done < <(ls -t "$HOME"/vault/tarefas/*/tarefa@*/estado.md 2>/dev/null)
if [ -n "$linhas" ]; then
  echo "Tarefas abertas. Estado só é lido quando o usuário disser a tarefa:"
  printf '%s' "$linhas"
fi
echo "Nenhum fluxo de trabalho escolhido. fluxo@<nome> escolhe o desta sessão (disponíveis: $(fluxos_disponiveis));"
echo "tarefa@<id> e harness@ escolhem o pessoal. Sem fluxo, as skills de fluxo ficam bloqueadas: pergunte qual seguir."
echo "Atalhos: tarefa@<id> carrega o estado de uma tarefa; harness@ carrega o README do harness."
exit 0
