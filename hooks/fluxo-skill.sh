#!/usr/bin/env bash
# PreToolUse/Skill: nega a skill que pertence a outro fluxo que não o escolhido nesta sessão.
# Skill que nenhum manifesto reivindica sempre passa. Sessão sem fluxo nega toda skill de fluxo e pede a
# escolha. Falha fechado: sem jq, sem a biblioteca ou com manifesto inválido, nega.
# Sair com código 2 bloqueia; o texto em stderr volta ao modelo.
nega() { echo "Bloqueado pelo harness (~/.claude/hooks/fluxo-skill.sh): $1" >&2; exit 2; }
command -v jq >/dev/null || nega "jq não está instalado; avise o usuário."
# shellcheck source=fluxo-lib.sh
. "$HOME/.claude/hooks/fluxo-lib.sh" 2>/dev/null || nega "falta ~/.claude/hooks/fluxo-lib.sh; avise o usuário."
entrada=$(cat)
skill=$(jq -r '.tool_input.skill // ""' <<<"$entrada" 2>/dev/null)
sessao=$(jq -r '.session_id // ""' <<<"$entrada" 2>/dev/null)
[ -n "$skill" ] || exit 0
invalidos=$(manifestos_invalidos skills)
[ -z "$invalidos" ] || nega "manifesto inválido ($invalidos): \"skills\" precisa ser uma lista de textos. Avise o usuário."
donos=$(donos_do_item skills "$skill")
[ -n "$donos" ] || exit 0
atual=$(fluxo_da_sessao "$sessao")
[ -n "$atual" ] && item_do_fluxo skills "$atual" "$skill" && exit 0
if [ -z "$atual" ]; then
  nega "a skill '$skill' é do fluxo '$donos' e nenhum fluxo foi escolhido nesta sessão. Pergunte ao usuário qual fluxo seguir; ele responde com fluxo@<nome> (disponíveis: $(fluxos_disponiveis))."
fi
nega "a skill '$skill' é do fluxo '$donos' e esta sessão segue o fluxo '$atual'. Siga o processo do fluxo '$atual'; para usar outro, o usuário abre uma sessão nova com fluxo@<nome>."
