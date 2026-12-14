---
name: esforco-do-dia
description: Monta o texto do esforço de um dia para o Time Log Entries do card no Azure DevOps, a partir dos commits do Igor nas VMs e do que mudou no vault. Usar quando o Igor pedir o esforço, o registro de horas, o time log ou "o que fiz hoje/ontem". Não grava no card.
argument-hint: "[dia] [períodos, ex.: 08:30-12:00 13:00-18:10]"
allowed-tools: Bash(ssh *), Bash(git -C ~/vault log *), Bash(date *), mcp__azure-devops__wit_work_item
---

# Esforço do dia

Transforma o que ficou registrado num dia em blocos para o Time Log Entries do card. Não depende do fluxo
da sessão: as fontes são o git das VMs e o vault, que existem em qualquer fluxo. Devolve o texto; quem
cola no card é o Igor. Gravar no card só com pedido dele naquele momento (regra do Azure DevOps do
`CLAUDE.md`).

## Entrada

`/esforco-do-dia [dia] [períodos]`. Sem dia, hoje. Os períodos (início, almoço, fim) são dado do Igor:
se não vierem, pergunte numa linha antes de montar. Período nunca é deduzido da hora dos commits.

## Fontes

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
não conta.

## Formato

```
## DD/MM

- HH:MM - HH:MM (XhYY) | TASK@NNNNNN: Título do card como está
  - Bullet com um assunto, resultado primeiro.
```

- Um bloco por período do Igor. Dois cards no mesmo período: dois blocos, com a divisão das horas
  perguntada ao Igor, nunca inventada.
- Bullets em primeira pessoa, pretérito, um assunto cada, até cerca de 30 palavras, no vocabulário do
  produto (tela, campo, agente, fila). Resultado primeiro.
- Fora do texto: nada de hash, nome de arquivo, número de passo ou termo interno de fluxo (`T3`, ticket,
  ADR).
- Commits do mesmo assunto viram uma frase. Correção de algo feito no mesmo dia não vira bullet próprio.

## Fechamento

Depois do texto, separado: dias ou períodos sem material, commits sem card, VM que não respondeu e
qualquer bullet que veio só do vault (análise sem código), para o Igor conferir.
