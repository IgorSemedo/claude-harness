#!/usr/bin/env bash
# UserPromptSubmit: fluxo@<nome> escolhe o fluxo da sessão e injeta as regras dele. harness@ injeta o
# README do harness uma vez por sessão e o marca como item ativo (lido pelos hooks PreCompact e SessionStart).
# A saída entra no contexto. Nunca bloqueia: sempre sai com 0.
entrada=$(cat)
. "$HOME/.claude/hooks/fluxo-lib.sh"
exemplos='id|nome|x|n|xxx'  # usados em texto de exemplo, nunca fluxo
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

carregar() {  # $1 = chave, $2 = arquivo de estado, $3 = título
  [ -e "$marcas/carregado-$1" ] && return
  touch "$marcas/carregado-$1"
  printf '%s\n' "$2" > "$marcas/ativo"
  echo "## Estado de $3 ($2)"
  echo "Fonte da verdade deste item. Proposta que contraria uma decisão daqui: diga isso e pergunte."
  echo "Decisão nova: registre neste arquivo no mesmo turno."
  cat "$2"
}

if grep -qi 'harness@' <<<"$prompt"; then
  carregar harness "$HOME/.claude/README.md" "harness"
fi

exit 0
