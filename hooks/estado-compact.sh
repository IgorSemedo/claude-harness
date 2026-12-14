#!/usr/bin/env bash
# PreCompact: a saída vira instrução para o resumo do compact (manual ou automático).
# Aponta a fonte da verdade (estado do item ativo, marcado pelo estado-prompt.sh) e diz o que o
# resumo precisa preservar. Também apaga as marcas carregado-*, porque o estado injetado antes
# some com o compact e precisa poder entrar de novo. Nunca bloqueia: sempre sai com 0.
entrada=$(cat)
. "$HOME/.claude/hooks/fluxo-lib.sh"
sessao=$(jq -r '.session_id // "sem-sessao"' <<<"$entrada" 2>/dev/null)
sessao_valida "$sessao" || sessao=sem-sessao  # vira caminho de pasta: nunca com / ou ..
fluxo=$(fluxo_da_sessao "$sessao")
marcas="${XDG_RUNTIME_DIR:-/tmp}/claude-estado/$sessao"
ativo=""
[ -r "$marcas/ativo" ] && ativo=$(head -1 "$marcas/ativo")
rm -f "$marcas"/carregado-* 2>/dev/null

echo "Instruções para este resumo (hook PreCompact do harness):"
if [ -n "$ativo" ]; then
  echo "- Fonte da verdade do trabalho: $ativo. Diga no resumo que ele deve ser relido antes de agir."
else
  echo "- Fonte da verdade: o arquivo de estado do trabalho (~/.claude/README.md no harness; numa tarefa, onde"
  echo "  o fluxo da sessão define). Se nenhum foi identificado nesta sessão, diga isso no resumo."
fi
cat <<'TXT'
- Não copie o conteúdo do arquivo de estado: ele está em disco. Aponte o caminho.
- Preserve o próximo passo combinado e o que está aguardando aprovação do usuário (pergunta feita e
  ainda sem resposta, commit proposto e não feito).
- Decisão, achado ou plano que aparece na conversa e não está no arquivo de estado: liste à parte,
  marcado como NÃO GRAVADO, para ser registrado no estado logo depois do compact.
- Arquivos alterados e ainda não commitados, com o repositório.
- Regras de trabalho do usuário: stage só dos arquivos da mudança; push é dele; uma pergunta por vez;
  sem travessão. O resto do processo vem do fluxo da sessão.
TXT
if [ -n "$fluxo" ]; then
  echo "- Fluxo desta sessão: $fluxo (regras em ~/.claude/fluxos/$fluxo/fluxo.md, reinjetadas depois do compact)."
else
  echo "- Nenhum fluxo de trabalho escolhido nesta sessão."
fi
exit 0
