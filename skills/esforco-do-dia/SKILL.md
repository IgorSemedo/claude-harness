---
name: esforco-do-dia
description: Monta e grava o registro do dia (atividades e tempo por tarefa) em ~/vault/50-Diario/AAAA-MM-DD.md, no formato do Time Log Entries do card no Azure DevOps. O tempo vem dos horários que o hook esforco-registro.sh grava; as atividades, dos commits do Igor nas VMs e do que mudou no vault. Usar quando o Igor pedir o esforço, o registro do dia, o time log, as horas ou "o que fiz hoje/ontem", e ao encerrar o dia. Não grava no card.
argument-hint: "[dia] [atividades avulsas, ex.: reunião 14:00-15:00 sobre 168914]"
allowed-tools: Bash(ssh *), Bash(git -C ~/vault log *), Bash(date *), Bash(python3 ~/.claude/skills/esforco-do-dia/janelas.py *), Write(~/vault/50-Diario/*), mcp__azure-devops__wit_work_item
---

# Esforço do dia

Monta o registro de um dia e grava em `~/vault/50-Diario/AAAA-MM-DD.md`. O Igor abre o arquivo, copia e cola no
sistema de gestão. Não depende do fluxo da sessão: as fontes são o hook de tempo, o git das VMs e o vault.
Gravar no card só com pedido dele naquele momento (regra do Azure DevOps do `CLAUDE.md`).

## Entrada

`/esforco-do-dia [dia] [atividades avulsas]`. Sem dia, hoje. Avulsa é o que não deixa rastro (reunião,
leitura do card, conversa): o Igor informa na chamada ou na conversa, e entra marcada "(informado)".

## Tempo

Rode `python3 ~/.claude/skills/esforco-do-dia/janelas.py <AAAA-MM-DD> --json`. Ele devolve janelas de atividade
por tarefa (mensagens da mesma sessão e tarefa com até 30 minutos entre elas), o total por tarefa, as
sobreposições e se a fonte foi o hook ou a transcrição (sessão anterior ao hook).

- É estimativa de atividade na sessão, nunca cronômetro. Diga isso no fechamento.
- Nunca deduza horário pela hora dos commits. Horário que o Igor corrigir ("comecei às 8h", "almocei 12h às 13h")
  vale no lugar da janela, e o ajuste vai anotado no fechamento.
- Avulsa dentro de uma janela da mesma tarefa não soma de novo; fora dela vira bloco próprio.
- Sobreposição entre tarefas: não divida sozinho. Liste no fechamento e pergunte ao Igor numa linha.
- Sessão `(sem task)` ou tarefa `[000]` não é card: entra como "Sem card" com o título da `/task`.

## Atividades

1. Commits do Igor no dia, em cada VM, com a hora:

   ```bash
   ssh -o BatchMode=yes -o ConnectTimeout=5 <vm> 'for r in /sistema/*/ /usr/src/nexomni/; do
     [ -d "$r/.git" ] || continue
     git -C "$r" log --all --no-merges --author="$(git -C "$r" config user.email)" \
       --since="<dia> 00:00" --until="<dia> 23:59" --date=format:%H:%M \
       --format="$(basename "$r")|%ad|%D|%s"
   done' | sort -u
   ```

   VMs: `nexus` e `monitoria`. VM fora do ar: diga qual e siga com as outras fontes.
2. O que mudou no vault no dia: `git -C ~/vault log --since=... --until=... --name-only --format='%ad|%s'`.
   Pastas de tarefa (`tarefas/<repo>/...<card>...`) dizem em que card houve análise sem commit de código.
3. Título do card: `mcp__azure-devops__wit_work_item` (só leitura), copiado como está.

Card do commit: o prefixo `task@NNNNNN ::` da mensagem; sem ele, o número no nome da branch (`%D`). Commit
sem card vai para "Sem card" no fechamento, nunca para um card por suposição. Merge de PR de outra pessoa
não conta. O bullet vai sob o bloco de tempo da mesma tarefa em que o commit cai; fora de qualquer bloco, sob o
mais próximo, e o fechamento avisa.

## Formato do arquivo

```
---
tipo: diario
data: AAAA-MM-DD
---

# AAAA-MM-DD

## DD/MM

- HH:MM - HH:MM (XhYY) | TASK@NNNNNN: Título do card como está
  - Bullet com um assunto, resultado primeiro.

## Fechamento

- Total do dia, por tarefa.
- O que conferir.
```

- Um bloco por janela de tempo da tarefa; tarefa com duas janelas tem duas linhas. Duração calculada, em minutos
  exatos.
- Bullets em primeira pessoa, pretérito, um assunto cada, até cerca de 30 palavras, no vocabulário do
  produto (tela, campo, agente, fila). Resultado primeiro, com o motivo quando houver ("defini X porque Y").
- Fora do texto: nada de hash, nome de arquivo, número de passo ou termo interno de fluxo (`T3`, ticket,
  ADR).
- Commits do mesmo assunto viram uma frase. Correção de algo feito no mesmo dia não vira bullet próprio.
- O Fechamento lista: a premissa do tempo (estimativa de atividade, intervalo de 30 minutos), sobreposições,
  sessões sem tarefa, commits sem card, VM que não respondeu, bullets que vieram só do vault, ajustes de horário
  do Igor e uma pergunta se houve reunião ou trabalho fora do Claude.

## Gravar

- Crie `~/vault/50-Diario/` se não existir. Se o arquivo do dia já existir, pergunte antes de sobrescrever: o
  Igor pode ter editado.
- Não faça commit: o vault só recebe commit a pedido.
- Na conversa, só o caminho do arquivo, o total por tarefa e o que precisa de decisão. O texto completo está no
  arquivo.
