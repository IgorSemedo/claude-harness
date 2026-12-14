---
name: comentario-card
description: Comentário para a PM num card do Azure DevOps, nos modos alinhamento (pontos de escopo antes de desenvolver), resposta (perguntas ou respostas da PM no card) e entrega (retorno de uma tarefa com os PRs concluídos). Use quando Igor pedir para comentar, responder ou dar o retorno de entrega num card, ou ao encerrar uma tarefa cujo card ainda não tem o retorno.
---

# comentario-card

Comentário para a PM num card do Azure DevOps, montado a partir do dossiê da tarefa. Cada modo tem um modelo fixo.
A PM lê o comentário sem o dossiê e sem o código, então o texto descreve o que o agente, o cliente e a implantação
percebem na tela.

## Modos

| Situação | Modo |
|---|---|
| Antes de desenvolver, com pontos de escopo a decidir | Alinhamento |
| A PM respondeu ou perguntou no card | Resposta |
| Tarefa entregue (PRs concluídos) | Entrega |

## Menção

A primeira linha de todo comentário é a menção à PM, sozinha, com os sinais `<>` e o GUID em maiúsculas:

```
@<133D9DAB-4D40-6755-A0AC-B7B9DB7B6CA8>
```

Nos modelos abaixo, `@<GUID-DA-PM>` é essa linha. O resto entre `<>` é para preencher.

## Modelo de alinhamento

```
@<GUID-DA-PM>

<Saudação curta: "Bom dia, tudo bem?">

<Uma frase: pede ajuda para alinhar N pontos antes de seguir e cita onde está o escopo aprovado.>

1. <Título curto do ponto>

<O que o sistema faz hoje, ou onde o escopo não fecha, em termos de tela e status.>

Sugestão: <a proposta>, porque <o motivo do ponto de vista do cliente ou do agente>.

<Pergunta fechada, respondível com sim, não ou escolha entre opções nomeadas: "Pode ser global ou mantemos por fila?">

2. ...

Entendimento do escopo atual

- <Uma regra por linha, como o agente vai perceber: "Chamada em espera silencia, porque o status continua 'Atendendo ligação'.">
```

- Item numerado é só o que precisa da decisão da PM. O que já está decidido vai para "Entendimento do escopo
  atual", uma linha cada.
- Cada item numerado tem as três partes: contexto, `Sugestão:` com motivo e a pergunta fechada.

## Modelo de resposta

```
@<GUID-DA-PM>

1. <Rótulo do ponto dela>: <resposta direta em uma ou duas frases>.

2. ...
```

A numeração segue a do comentário da PM. Sem saudação e sem "Entendimento".

## Modelo de entrega

```
@<GUID-DA-PM>

Desenvolvimento concluído e entregue na <linhas, ex.: master e na 6.3> (<repo> PRs <n> e <n>; <repo> PRs <n> e <n>).

1. O que foi entregue: <o que existe agora, onde fica na tela, quem vê, quando age e quando volta ao normal>.

2. Configuração na implantação: <o que a Omni ou a implantação precisa cadastrar em cada cliente, onde, e o que acontece se não fizer>.

3. Onde a entrega difere do card, para repassar ao cliente:

| Card | Entregue | Por quê |
|---|---|---|
| <o que o card pede, com o número do critério ou a data do combinado> | <o que a tela faz> | <o motivo, do ponto de vista do cliente> |

4. Decisão pendente do cliente: <o que espera o cliente e como fica se a resposta for não>.

5. Deploy: <passos na ordem, com o comando quando houver, e o que acontece se pular cada um>.

6. Horário do deploy: <o que trava ou demora durante a atualização, quem sente e se a duração foi medida>.

7. Não verificado: <o que não deu para testar e por quê; o que cobre o risco>.

8. Comportamento conhecido <do assunto>: <o que o agente ou o cliente pode estranhar no uso normal>.
```

- Os itens seguem esta ordem. Item sem conteúdo sai, e os seguintes são renumerados. A numeração continua depois
  do quadro (o Markdown do Azure retoma no número certo).
- Cada item é um parágrafo de até três frases, com rótulo e dois-pontos, e trata de um assunto só. Dois
  comportamentos conhecidos são dois itens, cada um com o assunto no rótulo.
- "O que foi entregue" descreve o resultado. O que continua igual já ficou no alinhamento e não se repete.
- "Configuração na implantação" entra quando a funcionalidade não funciona só com o deploy (cadastro, opção a marcar,
  configuração por instalação). Ação do servidor no deploy vai em "Deploy".
- Diferenças do card:
  - uma só: parágrafo "Mudança no <assunto>:", com o motivo e, se couber, "Vale incluir na orientação ao cliente";
  - duas ou mais: o quadro, uma linha por diferença, com o critério do card ou a data do combinado na coluna Card;
  - entra toda decisão que a `spec.md` marca para avisar no retorno de entrega, inclusive o efeito fora da
    funcionalidade (outra tela ou relatório que mudou junto).
- "Horário do deploy" entra só quando a atualização trava gravação, congela atendimento ou demora conforme o volume
  do cliente; senão, sai.

## Conteúdo para a PM

O texto contém só o que a PM usa para decidir ou para repassar ao cliente. O resto vai na conversa com Igor:

| Vai no comentário | Fica com Igor (resposta do turno ou "Pendências") |
|---|---|
| Nome de tela, menu, opção, status e canal, como aparecem para o usuário | Nome de classe, arquivo, função e hash de commit |
| Número de PR e linha (master, 6.3) | Achado técnico para outra tarefa, dívida, teste quebrado no dev |
| Comando de deploy e serviço a reiniciar | Contrato de código mudado e aviso para outro time de desenvolvimento (vão na descrição do PR) |
| Número do critério do card e data do combinado | Estimativa, horas e prazo, salvo quando a PM perguntou |
| Tempo como o usuário percebe ("em segundos") | Medida interna ("até 10 segundos", intervalo de polling) |

Sem travessão no texto: a frase quebra em duas ou usa vírgula, dois-pontos ou parênteses.

## Passos

1. **Ler o card.** `wit_work_item` com `action: get` (descrição e critérios) e com `action: list_comments`, no
   projeto do card (ex.: `CX-Omni`). Se o card tem algo que o dossiê não registra (resposta da PM, pedido em aberto,
   critério reescrito), dizer a Igor antes do rascunho.
2. **Achar o GUID da PM**, nesta ordem: `mentions[].artifactId` de comentário anterior de Igor para ela;
   `createdBy.id` de comentário dela; `core_get_identity_ids` com o nome dela. Não achou: deixar `@<GUID-DA-PM>` e
   perguntar.
3. **Ler o dossiê** em `~/vault/tarefas/<projeto>/tarefa@<id>/`:
   - alinhamento: "Em aberto", Escopo e "Como deve funcionar" da `spec.md`;
   - resposta: o comentário da PM e as Decisões da `spec.md`;
   - entrega: `estado.md` (PRs e onde parou), Decisões da `spec.md` (todas as que mandam avisar no retorno de
     entrega) e o "Pronto quando" do passo de textos de entrega no `plano.md`, quando houver.
4. **Conferir cada fato do texto** na `spec.md` ou no código antes de escrever: quem vê o quê, número de critério,
   data do combinado. O resumo de memória não basta.
5. **Gravar o rascunho** em `referencias/rascunho-card-<data>.md` do dossiê, com o cabeçalho do card, do modo e do
   molde, e commitar no vault.
6. **Mostrar e perguntar.** Explicar o rascunho ponto a ponto, marcar as escolhas que pedem atenção e perguntar se
   publica. Só publicar com o "sim" de Igor naquele momento.
7. **Publicar** com `wit_work_item_comment_write`, `action: add`, `project`, `workItemId`, `format: Markdown` e o
   texto do rascunho a partir da menção. Conferir no `renderedText` a menção ao nome da PM e o quadro.
8. **Registrar** no `estado.md` da tarefa o id do comentário e a data, e no cabeçalho do rascunho que foi publicado.
   Estado e campos do card não mudam; mudar o estado é outra pergunta, depois da publicação.

## Exemplos reais

CX-Omni, lidos pelo MCP:
- card 167307: alinhamento 20035759, resposta 20037024, entrega 20059499 (uma diferença, em parágrafo);
- card 165702: entrega 20137939 (configuração na implantação, quadro de diferenças, deploy em dois itens);
- card 167250: entrega 20024670, anterior a este modelo, longa e em seções. Dela vem só o quadro "Card | Entregue
  | Por quê"; seções em negrito, "Como usar" passo a passo e pendências fora do escopo não entram mais.

## Erros comuns

| Erro | Correção |
|---|---|
| Menção em HTML pelo nome, ou sem os sinais `<>` | `@<GUID>` em Markdown na primeira linha |
| Alinhamento como lista de "confirme ok ou corrija" | Só o que precisa de decisão vira item, com sugestão e pergunta fechada; o resto vai para "Entendimento" |
| Entrega em seções com título e negrito | Itens numerados na ordem do modelo; o quadro é a única tabela |
| Várias diferenças como "Mudança para repassar ao cliente, X" em parágrafos seguidos | Um quadro "Card \| Entregue \| Por quê" |
| Deploy espalhado em "Deploy, X" e "Deploy, Y" | Um item "Deploy" com os passos na ordem; o risco de trava ou demora vai em "Horário do deploy" |
| Item com sub-itens (a), (b), (c) ou com todos os efeitos de cada passo | Até três frases e um assunto por item; o resto vai para Igor |
| Linha de status sem número de PR | PRs por repositório e por linha, como no modelo |
| Fato que o rascunho repetiu de memória e a spec diz diferente | Passo 4: conferir antes de escrever |
| Achado técnico para outra tarefa no texto | Vai para "Pendências" na resposta a Igor |
