#!/usr/bin/env bash
# UserPromptSubmit: fluxo@<nome> escolhe o fluxo da sessão e injeta as regras dele. Quando a mensagem cita
# tarefa@<id> ou harness@, injeta o arquivo de estado desse item uma vez por sessão e o marca como item
# ativo (lido pelos hooks PreCompact e SessionStart).
# harness@ não tira o lugar de uma tarefa já ativa.
# Tarefa sem estado.md só gera aviso; o item ativo não muda até existir um estado para carregar.
# A saída entra no contexto. Nunca bloqueia: sempre sai com 0.
entrada=$(cat)
. "$HOME/.claude/hooks/fluxo-lib.sh"
sessao=$(jq -r '.session_id // "sem-sessao"' <<<"$entrada" 2>/dev/null)
prompt=$(jq -r '.prompt // ""' <<<"$entrada" 2>/dev/null)
marcas="${XDG_RUNTIME_DIR:-/tmp}/claude-estado/$sessao"
mkdir -p "$marcas" || exit 0

# fluxo@<nome> escolhe o fluxo da sessão; um fluxo por sessão, porque as regras do anterior ficariam no contexto.
fluxo=$(fluxo_da_sessao "$sessao")
pedido=$(grep -oiE 'fluxo@[a-z0-9_-]+' <<<"$prompt" | head -1 | cut -d@ -f2 | tr 'A-Z' 'a-z')
case "$pedido" in nome|x|n|id) pedido="" ;; esac  # exemplos, não fluxos
if [ -n "$pedido" ]; then
  if ! fluxo_existe "$pedido"; then
    echo "fluxo@$pedido não existe. Disponíveis: $(fluxos_disponiveis). Avise o usuário."
  elif [ -z "$fluxo" ]; then
    gravar_fluxo "$sessao" "$pedido"; fluxo=$pedido; mostrar_fluxo "$fluxo"
  elif [ "$pedido" != "$fluxo" ]; then
    echo "Esta sessão já segue o fluxo '$fluxo'; fluxo@$pedido foi ignorado. Avise o usuário: para trocar de fluxo, abra uma sessão nova com fluxo@$pedido."
  fi
fi

# tarefa@ e harness@ sem fluxo escolhido: o fluxo pessoal, que é o do vault e o do harness.
if [ -z "$fluxo" ] && grep -qiE 'harness@|tarefa@' <<<"$prompt" && fluxo_existe pessoal; then
  gravar_fluxo "$sessao" pessoal; fluxo=pessoal; mostrar_fluxo pessoal
fi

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

if [ "$fluxo" != pessoal ]; then
  grep -qiE 'tarefa@[A-Za-z0-9]' <<<"$prompt" && echo "tarefa@ é do fluxo pessoal e esta sessão segue o fluxo '$fluxo': o estado da tarefa não foi carregado. Avise o usuário."
  exit 0
fi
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
