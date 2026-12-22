#!/usr/bin/env bash
# PreToolUse/Agent: nega o agente que pertence a outro fluxo que não o escolhido nesta sessão. O dono está na lista
# "agentes" do manifesto.json do fluxo; a pasta em agents/ não isola nada. Agente que nenhum manifesto reivindica
# (Explore, testador, relator, os embutidos) sempre passa. Falha fechado, como o fluxo-skill.sh.
# Não alcança agente aberto por script da ferramenta Workflow, que não passa por aqui.
# Sair com código 2 bloqueia; o texto em stderr volta ao modelo.
nega() { echo "Bloqueado pelo harness (~/.claude/hooks/fluxo-agente.sh): $1" >&2; exit 2; }
command -v jq >/dev/null || nega "jq não está instalado; avise o usuário."
# shellcheck source=fluxo-lib.sh
. "$HOME/.claude/hooks/fluxo-lib.sh" 2>/dev/null || nega "falta ~/.claude/hooks/fluxo-lib.sh; avise o usuário."
entrada=$(cat)
agente=$(jq -r '.tool_input.subagent_type // ""' <<<"$entrada" 2>/dev/null)
sessao=$(jq -r '.session_id // ""' <<<"$entrada" 2>/dev/null)
[ -n "$agente" ] || exit 0  # sem tipo, é o general-purpose
invalidos=$(manifestos_invalidos agentes)
[ -z "$invalidos" ] || nega "manifesto inválido ($invalidos): \"agentes\" precisa ser uma lista de textos. Avise o usuário."
donos=$(donos_do_item agentes "$agente")
[ -n "$donos" ] || exit 0
atual=$(fluxo_da_sessao "$sessao")
[ -n "$atual" ] && item_do_fluxo agentes "$atual" "$agente" && exit 0
if [ -z "$atual" ]; then
  nega "o agente '$agente' é do fluxo '$donos' e nenhum fluxo foi escolhido nesta sessão. Pergunte ao usuário qual fluxo seguir; ele responde com fluxo@<nome> (disponíveis: $(fluxos_disponiveis))."
fi
nega "o agente '$agente' é do fluxo '$donos' e esta sessão segue o fluxo '$atual'. Não faça o trabalho dele com outro agente para contornar; avise o usuário."
