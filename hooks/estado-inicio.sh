#!/usr/bin/env bash
# SessionStart: lembra os gatilhos no início e recarrega o fluxo e o estado ativo depois do compact.
# compact: reinjeta o fluxo da sessão e recarrega o README do harness, se foi o item ativo (estado-prompt.sh).
# startup/clear: só os gatilhos, sem carregar estado, mais as divergências do README (harness-check.py). resume: nada. Nunca bloqueia: sai com 0.
entrada=$(cat)
. "$HOME/.claude/hooks/fluxo-lib.sh"
sessao=$(jq -r '.session_id // "sem-sessao"' <<<"$entrada" 2>/dev/null)
sessao_valida "$sessao" || sessao=sem-sessao  # vira caminho de pasta: nunca com / ou ..
origem=$(jq -r '.source // ""' <<<"$entrada" 2>/dev/null)
marcas="${XDG_RUNTIME_DIR:-/tmp}/claude-estado/$sessao"
[ "$origem" = resume ] && exit 0
"$HOME/.claude/hooks/conferir-implement-pocock.sh"  # avisa se o plugin mudou o roteiro da implement copiada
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
    chave=harness; titulo=harness
    echo "Contexto compactado. O resumo é memória, não fonte da verdade: siga o estado abaixo e confira no código antes de agir."
    mostrar "$chave" "$ativo" "$titulo"
  fi
  exit 0
fi

# startup/clear: nunca carrega estado; só lembra os gatilhos.
echo "Nenhum fluxo de trabalho escolhido. fluxo@<nome> escolhe o desta sessão (disponíveis: $(fluxos_disponiveis))."
echo "Sem fluxo, as skills de fluxo ficam bloqueadas: pergunte qual seguir. harness@ carrega o README do harness."
[ -f "$HOME/.claude/hooks/harness-check.py" ] && python3 -I "$HOME/.claude/hooks/harness-check.py" 2>/dev/null  # README x disco
exit 0
