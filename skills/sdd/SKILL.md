---
name: sdd
description: "Conduz tarefas de desenvolvimento com escopo, Pronto quando, spec e plano aprovados antes do código, e execução passo a passo com teste e revisão por subagentes. Os arquivos da tarefa ficam em ~/vault/tarefas/<projeto>/tarefa@<id>/. Use quando a tarefa tiver regra de negócio, mexer em código pouco conhecido, cruzar repositórios ou alterar banco, inclusive correção de bug que não cabe numa frase, mesmo que o usuário não fale em spec. Use também para retomar uma tarefa que já tenha estado.md. Não usar quando a mudança cabe numa frase e o lugar dela é conhecido."
argument-hint: "[tarefa@<id>]"
allowed-tools: Read, Grep, Glob, Edit(~/vault/tarefas/**), Write(~/vault/tarefas/**), Bash(git -C ~/vault add tarefas/:*), Bash(git -C ~/vault commit:*)
---

# Spec-Driven Development

A tarefa existe para entregar o que foi pedido, provado por um Pronto quando que o usuário aprovou antes do
código. Os arquivos da tarefa servem para ele decidir o escopo e para qualquer sessão retomar o trabalho sem
depender da conversa. Cada fato é escrito num lugar só.

## Trilhas

Classificar o pedido antes de investigar e anunciar a trilha com o motivo, para o usuário poder trocar.

| Trilha | Quando | Arquivos |
|---|---|---|
| Direto | a mudança cabe numa frase e o lugar dela é conhecido | nenhum; a skill não roda |
| Investigação | o pedido é uma pergunta, ou ainda não há decisão de mudar código | `pedido.md`, `spec.md` até "Como funciona hoje", `estado.md` |
| Correção | algo que já existe funciona errado | os quatro; a spec descreve o atual, o esperado e o que se preserva |
| Mudança | o pedido traz comportamento novo | os quatro |

- Na dúvida entre duas trilhas, a mais pesada. Complexidade que aparece sobe a trilha, com aviso; ela nunca desce.
- Em correção e mudança no legado, vira teste de caracterização, antes da alteração, o comportamento atual do
  código que o passo vai mover ou reescrever. O resto da área tocada, não.

## Fluxo

Antes de cada parada, ler a referência dela. Cada subpasso termina com um ok curto do usuário; a parada
fecha no último subpasso.

| Parada | Subpassos | Escreve | Ler antes |
|---|---|---|---|
| 1. Enquadramento | 1a entendimento do pedido; 1b Pronto quando; 1c limite e perguntas | `pedido.md`, topo e Escopo da `spec.md`, `estado.md` | [referencias/enquadramento.md](referencias/enquadramento.md) |
| 2. Entendimento e entrega | 2a como funciona hoje; 2b Pronto quando que vale; 2c tamanho da entrega | "Como funciona hoje", Pronto quando e Adiado da `spec.md` | [referencias/entendimento-e-entrega.md](referencias/entendimento-e-entrega.md) |
| 3. Spec e plano | 3a como deve funcionar; 3b plano; 3c preparação | "Como deve funcionar" da `spec.md`, `plano.md`, Plano e Decisões do `estado.md` | [referencias/spec-e-plano.md](referencias/spec-e-plano.md) |
| Execução | um passo do plano por vez, cada um com a sua parada | código, `estado.md` | [referencias/execucao.md](referencias/execucao.md) |

- Ao começar um subpasso, dizer numa linha qual é e o que o encerra.
- Investigação termina na 2a, com a resposta no topo da `spec.md`.
- Correção pequena pode juntar as paradas 2 e 3, avisando.
- Nenhuma seção de etapa posterior nasce antes do ok da anterior.
- Ausência de resposta não é aprovação, e aprovar um subpasso não aprova o seguinte.

## Arquivos da tarefa

Em `~/vault/tarefas/<projeto>/tarefa@<id>/`, nunca dentro de um repositório: tarefa que cruza repositórios
tem uma pasta só. Criar cada arquivo a partir de [modelos/](modelos/), nunca de memória.

| Arquivo | Guarda | Muda como |
|---|---|---|
| `pedido.md` | o pedido como chegou: texto do card, mensagens, anexos descritos | nunca; é ele que acusa a spec quando ela passa a descrever o que foi construído |
| `spec.md` | escopo, Pronto quando, como funciona hoje, como deve funcionar, em aberto | reescrita no lugar |
| `plano.md` | o desenho de cada passo: o que muda, onde, item atendido, teste, desenho. Nunca status | reescrito no lugar, inclusive na reabertura |
| `estado.md` | uma linha por passo com status e commit, Decisões, onde parou, próximo passo, Não fazer. Nunca desenho | a cada passo |

- `referencias/` dentro da pasta guarda imagens, PDFs e anexos. Não existe outro arquivo.
- Documento muda reescrito no lugar, sem "originalmente" nem rasura: a versão anterior está no git.

## Escopo

Entregar o que foi pedido, no escopo pedido. Se o pedido parece errado ou existe caminho melhor, dizer numa
frase e seguir o pedido, sem estreitar, ampliar ou transformar em silêncio. Escopo novo é decisão do usuário,
tomada com o custo na mesa. O prazo do card nunca molda escopo, qualidade, testes ou desenho.

- Todo item novo, venha de quem vier, passa pelo teste de escopo antes de entrar.
- Ao notar um sinal de desvio, parar e mostrar o escopo total contra o limite.
- Os dois, mais os chamadores do ponto alterado e a reabertura: [referencias/escopo.md](referencias/escopo.md).

## Subagentes

Todos rodam sem pedir confirmação: fazem parte desta skill. O que devolvem é pista; antes de afirmar,
conferir o trecho citado.

| Quem | Quando | Recebe |
|---|---|---|
| `Explore` | 2a, uma chamada por pergunta da 1c | a pergunta, o limite e o que está fora |
| `escritor-testes` | em cada passo, antes da implementação | só o item literal do Pronto quando, o lugar do teste e a convenção do repositório; nunca o plano |
| `testador` | na verificação de cada passo | o repositório e o comando do CLAUDE.md dele |
| `revisor` | ao fim de cada passo de código | o diff, o objetivo copiado da `spec.md` (nunca paráfrase) e o item do Pronto quando; `model: opus` em banco, dinheiro ou segurança |

Enquadramento, spec, plano e decisões ficam na sessão principal.

## Como apresentar uma parada

Nesta ordem:

1. veredito em uma frase;
2. o que está "Em aberto", primeiro, porque é o que precisa do usuário;
3. escopo atual contra o limite: itens, fluxos e repositórios;
4. cada ponto do que a etapa escreveu, explicado na conversa na ordem das seções, marcando as escolhas
   minhas que merecem atenção;
5. o que ficou fora ou foi adiado;
6. uma decisão, com a recomendação primeiro.

## Git do vault

`~/vault` é um git local, sem remoto. Ele substitui qualquer arquivo de histórico.

- Commit depois de cada ok de subpasso, parada ou passo, sem pedir permissão, sempre nesta forma (é a que o
  `settings.json` libera): `git -C ~/vault add tarefas/<projeto>/tarefa@<id>` e depois
  `git -C ~/vault commit -m "tarefa@<id>: <o que mudou>"`.
- Nada fora de `tarefas/` entra nesse commit.

## Sessões e retomada

- Contexto grande: gravar tudo no `estado.md` e preferir sessão nova ao compact. Na virada da parada 3 para a
  execução, recomendar sessão nova mesmo com contexto pequeno, porque o modelo muda para Sonnet.
- Retomada: primeiro turno só com o briefing do `CLAUDE.md`. Conferir no código a branch, os commits e o
  working tree; quando o código diverge do `estado.md`, vale o código e o estado é corrigido.
- Atualizar a branch com a base só depois do briefing e com o ok do usuário.

## Escrita

- Conclusão primeiro: cada arquivo e cada seção abrem com a resposta, e o detalhe vem depois.
- Regra vem com um caso concreto, com dado real: situação, ação e resultado.
- Termo técnico é explicado na primeira vez em que aparece.
- Item, decisão e passo têm nome curto, citado pelo nome; nunca código ou número sozinho.
- Só existe seção com conteúdo. Seção "a definir" ensina a ignorar o documento.
