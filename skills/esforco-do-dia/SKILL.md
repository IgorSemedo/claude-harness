---
name: esforco-do-dia
description: Fecha o dia do Igor, o status report. Valida o diário que as sessões escreveram em ~/vault/Trabalho/50-Diario/AAAA-MM-DD.md contra o hook de tempo e os commits, e gera ~/vault/Trabalho/50-Diario/AAAA-MM-DD-status.md (blocos de tempo por tarefa com bullets, no formato do Time Log do card no Azure DevOps) pelo agente relator. Usar quando o Igor pedir o esforço, o status report, o registro ou o time log do dia, as horas, "o que fiz hoje/ontem", e ao encerrar o dia. Não grava no card.
argument-hint: "[dia] [atividades avulsas ou reatribuições, ex.: reunião 14:00-15:00 sobre 168914]"
allowed-tools: Bash(python3 ~/.claude/skills/esforco-do-dia/relatorio.py *), Bash(jq *), Bash(date *), mcp__azure-devops__wit_work_item, Agent
---

# Esforço do dia

Fecha o dia: o Igor abre o `AAAA-MM-DD-status.md`, copia e cola no sistema de gestão. Quem escreve é o agente
`relator`; esta skill só prepara o pedido e relata o resultado.

Como o dia chega até aqui: cada sessão anota bullets no próprio bloco de `~/vault/Trabalho/50-Diario/AAAA-MM-DD.md`
(`diario.py`, sem o Igor pedir), o hook de tempo grava os horários em `~/.local/state/claude-esforco/` e o
`relatorio.py` junta tudo com os commits e confere. Gravar no card só com pedido do Igor naquele momento (regra
do Azure DevOps do `CLAUDE.md`).

## Entrada

`/esforco-do-dia [dia] [avulsas] [reatribuições]`. Sem dia, hoje.

- Avulsa: o que não deixa rastro (reunião, leitura do card, conversa). Ex.: "reunião 14:00-15:00 sobre 168914".
  Entra marcada "(informado)".
- Reatribuição: o que o Igor corrige. Ex.: "a sessão da 168914 foi trabalho de harness".

## Passos

1. Cards do dia: `python3 ~/.claude/skills/esforco-do-dia/relatorio.py <dia> | jq -r '.tarefas[].chave'`.
   Número de 5 a 7 dígitos é card; `000`, `outros` e `sem-task` não são.
2. Título oficial de cada card, só leitura: `mcp__azure-devops__wit_work_item` com `get_batch`, campos
   `System.Id` e `System.Title`, copiado como está.
3. Se `~/vault/Trabalho/50-Diario/AAAA-MM-DD-status.md` já existir, pergunte ao Igor antes se pode sobrescrever (ele pode
   ter editado).
4. Chame o agente `relator` (Agent, `subagent_type: relator`) com: o dia, os títulos oficiais, as avulsas e
   reatribuições, e se pode sobrescrever. Não repita no pedido as regras de formato: estão no agente.
5. Responda ao Igor só com: o caminho do arquivo, o total por tarefa, a fonte do tempo e, numa única pergunta, o que
   o agente apontou que precisa de resposta (bloco com muito tempo e pouca nota, sobreposição entre tarefas, sessão sem `/task`,
   atribuição duvidosa). Bloco com pouca nota vem primeiro: a resposta do Igor entra como avulsa e o status é gerado de novo.
   O resto está no arquivo, na seção "Conferir antes de copiar".

Não faça commit (o vault só recebe commit a pedido). Não grave no card. O tempo é estimativa de atividade na sessão,
não cronômetro; em dia sem hook ele vem das transcrições ou do intervalo das notas, e a resposta diz isso.
