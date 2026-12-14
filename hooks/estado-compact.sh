#!/usr/bin/env bash
# PreCompact: a saída vira instrução para o resumo do compact (manual ou automático).
# Aponta a fonte da verdade (estado do item ativo, marcado pelo estado-prompt.sh) e diz o que o
# resumo precisa preservar. Também apaga as marcas carregado-*, porque o estado injetado antes
# some com o compact e precisa poder entrar de novo. Nunca bloqueia: sempre sai com 0.
entrada=$(cat)
fluxo=$(basename "$(readlink "$HOME/.claude/fluxos/ativo.md" 2>/dev/null)" .md); [ -n "$fluxo" ] || fluxo=pessoal
sessao=$(jq -r '.session_id // "sem-sessao"' <<<"$entrada" 2>/dev/null)
marcas="${XDG_RUNTIME_DIR:-/tmp}/claude-estado/$sessao"
ativo=""
[ -r "$marcas/ativo" ] && ativo=$(head -1 "$marcas/ativo")
rm -f "$marcas"/carregado-* 2>/dev/null

echo "Instruções para este resumo (hook PreCompact do harness):"
if [ -n "$ativo" ]; then
  echo "- Fonte da verdade do trabalho: $ativo. Diga no resumo que ele deve ser relido antes de agir."
else
  echo "- Fonte da verdade: o arquivo de estado do trabalho (estado.md da tarefa em ~/vault/tarefas/ ou"
  echo "  ~/.claude/README.md no harness). Se nenhum foi identificado nesta sessão, diga isso no resumo."
fi
cat <<'TXT'
- Não copie o conteúdo do arquivo de estado: ele está em disco. Aponte o caminho.
- Preserve o próximo passo combinado e o que está aguardando aprovação do usuário (pergunta feita e
  ainda sem resposta, commit proposto e não feito).
- Decisão, achado ou plano que aparece na conversa e não está no arquivo de estado: liste à parte,
  marcado como NÃO GRAVADO, para ser registrado no estado logo depois do compact.
- Arquivos alterados e ainda não commitados, com o repositório.
- Regras de trabalho do usuário: commit sem pedir, só com os arquivos do passo; push é dele;
  fechamento em Resultado/Precisa de você/Atenção/Evidência/Próximo passo/Pendências; uma pergunta por
  vez; sem travessão.
TXT
[ "$fluxo" = pessoal ] && echo "- Fluxo pessoal: um passo por turno, com parada ao fim de cada passo."
[ "$fluxo" = pessoal ] || echo "- Fluxo ativo: $fluxo (regras em ~/.claude/fluxos/$fluxo.md)."
exit 0
