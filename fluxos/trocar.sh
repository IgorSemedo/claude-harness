#!/usr/bin/env bash
# Troca o fluxo de trabalho: aponta fluxos/ativo.md para o fluxo pedido e liga ou desliga a skill sdd
# (Skill(sdd) no deny do settings.json). Vale para sessões novas. O plugin Fluxo SDD da organização é
# instalado e ligado pelo app, que guarda os plugins da organização fora do settings.json.
set -euo pipefail
dir="$HOME/.claude"; alvo=${1:-}
case "$alvo" in
  pessoal|org) ;;
  *) echo "uso: trocar.sh <pessoal|org>" >&2; exit 1 ;;
esac
[ -f "$dir/fluxos/$alvo.md" ] || { echo "falta $dir/fluxos/$alvo.md" >&2; exit 1; }

sem_sdd='.permissions.deny = ((.permissions.deny // []) | map(select(. != "Skill(sdd)")))'
if [ "$alvo" = org ]; then filtro="$sem_sdd | .permissions.deny += [\"Skill(sdd)\"]"; else filtro=$sem_sdd; fi
novo=$(jq --indent 2 "$filtro" "$dir/settings.json")
printf '%s\n' "$novo" > "$dir/settings.json"
ln -sfn "$alvo.md" "$dir/fluxos/ativo.md"

echo "Fluxo ativo: $alvo. Vale para sessões novas."
if [ "$alvo" = org ]; then
  echo "Confira no app se o plugin Fluxo SDD (dispatcher) está instalado e ligado."
else
  echo "Se o plugin Fluxo SDD estiver ligado no app, desligue para ele não disputar com a skill sdd."
fi
