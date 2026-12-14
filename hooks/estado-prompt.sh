#!/usr/bin/env bash
# UserPromptSubmit: quando a mensagem cita tarefa@<id> ou harness@, injeta o arquivo de estado
# desse item uma vez por sessão e o marca como item ativo (lido pelos hooks PreCompact e SessionStart).
# harness@ não tira o lugar de uma tarefa já ativa.
# Tarefa sem estado.md só gera aviso; o item ativo não muda até existir um estado para carregar.
# A saída entra no contexto. Nunca bloqueia: sempre sai com 0.
entrada=$(cat)
# tarefa@ é do fluxo pessoal; harness@ vale com qualquer fluxo.
fluxo=$(basename "$(readlink "$HOME/.claude/fluxos/ativo.md" 2>/dev/null)" .md); [ -n "$fluxo" ] || fluxo=pessoal
sessao=$(jq -r '.session_id // "sem-sessao"' <<<"$entrada" 2>/dev/null)
prompt=$(jq -r '.prompt // ""' <<<"$entrada" 2>/dev/null)
marcas="${XDG_RUNTIME_DIR:-/tmp}/claude-estado/$sessao"
mkdir -p "$marcas" || exit 0

carregar() {  # $1 = chave, $2 = arquivo de estado, $3 = título
  [ -e "$marcas/carregado-$1" ] && return
  touch "$marcas/carregado-$1"
  # harness@ no meio de uma tarefa carrega o README, mas a tarefa continua sendo o foco da sessão.
  if [ "$1" != harness ] || ! grep -q '/vault/tarefas/' "$marcas/ativo" 2>/dev/null; then
    printf '%s\n' "$2" > "$marcas/ativo"
  fi
  echo "## Estado de $3 ($2)"
  echo "Fonte da verdade deste item. Proposta que contraria uma decisão daqui: diga isso e pergunte."
  echo "Decisão nova: registre neste arquivo no mesmo turno."
  cat "$2"
}

if grep -qi 'harness@' <<<"$prompt"; then
  carregar harness "$HOME/.claude/README.md" "harness"
fi

[ "$fluxo" = pessoal ] || exit 0
for id in $(grep -oiE 'tarefa@[A-Za-z0-9._-]*[A-Za-z0-9]' <<<"$prompt" | cut -d@ -f2 | sort -u); do
  case "${id,,}" in id|numero|número|x|n|xxx) continue ;; esac  # ids de exemplo, não tarefas
  pasta=$(ls -d "$HOME"/vault/tarefas/*/tarefa@"$id" 2>/dev/null | head -1)
  if [ -n "$pasta" ] && [ -r "$pasta/estado.md" ]; then
    carregar "$id" "$pasta/estado.md" "tarefa@$id"
  elif [ ! -e "$marcas/aviso-$id" ]; then
    touch "$marcas/aviso-$id"
    if [ -n "$pasta" ]; then
      echo "tarefa@$id ainda não tem estado.md. Antes de trabalhar nela, crie $pasta/estado.md"
      echo "no formato do README do harness."
    else
      echo "tarefa@$id ainda não tem estado.md. Antes de trabalhar nela, pergunte o projeto"
      echo "(nexus, monitoria...) e crie ~/vault/tarefas/<projeto>/tarefa@$id/estado.md no formato do README do harness."
    fi
  fi
done
exit 0
