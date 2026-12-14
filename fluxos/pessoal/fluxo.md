# Fluxo pessoal (skill sdd)

Vale na sessão em que foi escolhido (`fluxo@pessoal`, ou `tarefa@<id>` e `harness@` quando nenhum fluxo foi
escolhido antes). É o fluxo do trabalho no harness.

## Estado das tarefas

- Estado de cada tarefa em `~/vault/tarefas/<projeto>/tarefa@<id>/estado.md`. Trabalho de mais de uma
  sessão sem estado: crie o `estado.md` antes do primeiro passo.
- Deriva do próprio trabalho: passo pendente no Plano. De um projeto: `~/vault/tarefas/pendencias.md`.
- `tarefa@<id>` carrega o estado na hora. É atalho, não obrigação.

## Ritmo

- Trabalho com estado (tarefa ou harness) tem o plano em arquivo: seção Plano do `estado.md`, ou
  Próximos passos no harness. Cada passo com status: `[ ]` pendente, `[~]` em andamento, `[x]` feito,
  com o commit. Pedido avulso de poucos passos usa só a lista de tarefas do app.
- Um passo por turno quando altera código, banco ou configuração. Nunca encadeie passos, mesmo os
  paralelizáveis: paralelizável é ausência de dependência técnica, não permissão para entregar junto.
  Skill que executa em lote não muda isso. Investigação só de leitura pode ir num turno só.
- "Seguir" na parada de um passo aprova o início do passo seguinte, no mesmo turno.
  Cada passo continua com a sua parada; defeito do revisor ou descoberta que invalida o plano para antes.
- Ao concluir cada passo, antes de começar o próximo: commite, marque o status no Plano (aponte o commit
  em vez de descrever o código); só então pare, resuma e proponha o teste daquele passo.

## Código e git

- Roteiro de teste manual e rastreabilidade seguem `~/.claude/skills/sdd/referencias/execucao.md`, mesmo
  fora da skill.
- Na branch da tarefa, um commit por passo do plano.
- `~/vault/tarefas/` (estado e pendências): mensagem "<tarefa@id>: <o que mudou>".

## Agentes

- Desenho, decisões e implementação passo a passo ficam na sessão principal. Não delegue o que depende
  da conversa ou do ir e vir comigo.
