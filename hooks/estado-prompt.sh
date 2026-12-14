#!/usr/bin/env bash
# UserPromptSubmit: fluxo@<nome> escolhe o fluxo da sessão e injeta as regras dele. Quando a mensagem cita
# tarefa@<id> ou harness@, injeta o arquivo de estado desse item uma vez por sessão e o marca como item
# ativo (lido pelos hooks PreCompact e SessionStart).
# harness@ não tira o lugar de uma tarefa já ativa.
# Tarefa sem estado.md só gera aviso; o item ativo não muda até existir um estado para carregar.
# A saída entra no contexto. Nunca bloqueia: sempre sai com 0.
entrada=$(cat)
. "$HOME/.claude/hooks/fluxo-lib.sh"
exemplos='id|nome|numero|número|x|n|xxx'  # usados em texto de exemplo, nunca fluxo nem tarefa
sessao=$(jq -r '.session_id // "sem-sessao"' <<<"$entrada" 2>/dev/null)
sessao_valida "$sessao" || sessao=sem-sessao  # vira caminho de pasta: nunca com / ou ..
prompt=$(jq -r '.prompt // ""' <<<"$entrada" 2>/dev/null)
# Relatório de subagente chega como mensagem, mas não é do usuário: os gatilhos citados nele não valem.
case "${prompt:0:200}" in "Another Claude session sent a message:"*|*"<agent-message from="*) exit 0 ;; esac
marcas="${XDG_RUNTIME_DIR:-/tmp}/claude-estado/$sessao"
mkdir -p "$marcas" || exit 0

# fluxo@<nome> escolhe o fluxo da sessão; um fluxo por sessão, porque as regras do anterior ficariam no contexto.
fluxo=$(fluxo_da_sessao "$sessao")
pedido=$(grep -oiE 'fluxo@[a-z0-9_-]+' <<<"$prompt" | cut -d@ -f2 | tr 'A-Z' 'a-z' | grep -vxE "$exemplos" | head -1)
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
ids=$(grep -oiE 'tarefa@[A-Za-z0-9._-]*[A-Za-z0-9]' <<<"$prompt" | cut -d@ -f2 | grep -viE -x "$exemplos" | sort -u)
if [ -z "$fluxo" ] && { grep -qi 'harness@' <<<"$prompt" || [ -n "$ids" ]; } && fluxo_existe pessoal; then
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
  [ -n "$ids" ] && echo "tarefa@ é do fluxo pessoal e esta sessão segue o fluxo '$fluxo': o estado da tarefa não foi carregado. Avise o usuário."
  exit 0
fi
for id in $ids; do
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
