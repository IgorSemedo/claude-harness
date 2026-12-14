#!/usr/bin/env bash
# PreToolUse/Skill: nega a skill que pertence a outro fluxo que não o escolhido nesta sessão.
# Skill que nenhum manifesto reivindica sempre passa. Sessão sem fluxo nega toda skill de fluxo e pede a
# escolha. Sair com código 2 bloqueia; o texto em stderr volta ao modelo.
. "$HOME/.claude/hooks/fluxo-lib.sh"
entrada=$(cat)
skill=$(jq -r '.tool_input.skill // ""' <<<"$entrada" 2>/dev/null)
sessao=$(jq -r '.session_id // "sem-sessao"' <<<"$entrada" 2>/dev/null)
[ -n "$skill" ] || exit 0
dono=$(dono_da_skill "$skill")
[ -n "$dono" ] || exit 0
atual=$(fluxo_da_sessao "$sessao")
[ "$dono" = "$atual" ] && exit 0
if [ -z "$atual" ]; then
  echo "Bloqueado pelo harness (~/.claude/hooks/fluxo-skill.sh): a skill '$skill' é do fluxo '$dono' e nenhum fluxo foi escolhido nesta sessão. Pergunte ao usuário qual fluxo seguir; ele responde com fluxo@<nome> (disponíveis: $(fluxos_disponiveis))." >&2
else
  echo "Bloqueado pelo harness (~/.claude/hooks/fluxo-skill.sh): a skill '$skill' é do fluxo '$dono' e esta sessão segue o fluxo '$atual'. Siga o processo do fluxo '$atual'; para usar o '$dono', o usuário abre uma sessão nova com fluxo@$dono." >&2
fi
exit 2
