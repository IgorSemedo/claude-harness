# Análise do modelo de entrega no card (para revisar com Igor)

Escrita em 14/12/2026, depois do retorno da tarefa 165702. Base: as três entregas de Igor no CX-Omni (card 167307,
comentário 20059499; card 167250, comentário 20024670; card 165702, comentário 20137939) e o modelo da `SKILL.md`.
Não é regra: é o material para decidir o que muda no modelo.

## As três entregas lado a lado

| | 167307 (silenciar sons) | 167250 (edição em massa de filas) | 165702 (consumo de tokens) |
|---|---|---|---|
| Tamanho | 6 itens, cerca de 300 palavras (estimativa) | 8 seções com títulos, cerca de 2.000 palavras (estimativa) | 8 itens e um quadro de 5 linhas, 723 palavras (contado) |
| Forma | itens numerados, rótulo e dois-pontos | seções `##`, negrito, listas e tabela | itens numerados e um quadro |
| Diferenças do card | 1, em parágrafo | quadro de 10 linhas "Escopo, Entregue, Por quê" | quadro de 5 linhas "Card, Entregue, Por quê" |
| Como usar | uma frase em "O que foi entregue" | passo a passo de 6 etapas | "Configuração na implantação", 3 frases |
| Deploy | 1 item | dentro de "Situação" | 2 itens (passos e horário) |
| Validação feita | só "Não verificado" | medições citadas (3.000 filas, tempos) | só "Não verificado" |
| Pendências fora do escopo | nenhuma | seção com segurança, funcionamento, desempenho e melhorias | nenhuma no card (estão no dossiê) |
| Decisão pendente do cliente | sim (Entrante) | não | não |

## O que funciona

- Abertura com linhas e PRs por repositório: a PM sabe na primeira linha se está em produção possível e onde.
- Item curto com rótulo: a PM acha o assunto sem ler tudo, e cada item cabe num repasse ao cliente.
- O quadro de diferenças: cinco desvios do card, cada um com o critério e o motivo, leem melhor que cinco parágrafos.
  Foi o ganho mais claro do 167250 sobre o 167307.
- "Não verificado" explícito: deixa o risco com nome e com o que cobre.

## Problemas observados

1. **O quadro não separa o combinado do decidido sem a PM.** Na 165702, "Aplicar ao período desmarcado" e "duas casas"
   contrariam o que a Julia aprovou (critérios 13 e 18, confirmação de 07/12), e a decisão foi de Igor. O quadro mostra
   isso no mesmo tom de "cabeçalhos como nos outros relatórios", que não tem consequência para o cliente. A PM
   descobre na entrega uma decisão que era dela. Caminhos: uma coluna ou marca "combinado em <data>" e "decisão do
   desenvolvimento, a confirmar"; ou levar a decisão ao card quando ela é tomada, e a entrega só referencia.
2. **Sem lugar para o requisito não funcional medido.** A meta da 165702 era até 15 s por página com 1 milhão de
   consumos no mês (`spec.md`, "Relatório responde com volume"), e o card não diz se foi atingida. A descrição do PR
   cita a massa de cerca de 1 milhão. O 167250 trazia as medições. Caminho: item "Desempenho medido" quando o card
   ou a spec tem meta de tempo ou volume.
3. **Sem "o que foi validado".** Só o "Não verificado" aparece; a PM não sabe se houve roteiro em tela, em quais
   perfis, claro e escuro. Isso está no PR, que ela não lê. Caminho: uma frase "Validado:" antes do "Não verificado",
   ou juntar os dois num item "Validação".
4. **Pendências fora do escopo sem canal.** O modelo manda o achado técnico para Igor, mas falha de segurança em
   código legado (o 167250 listou sete) precisa chegar a quem prioriza. Hoje fica no dossiê, que ninguém além de Igor
   lê. Caminhos: card próprio para cada achado de prioridade, citado na entrega numa linha; ou item "Pendências
   registradas" só com os números dos cards.
5. **"Em aberto" do card não é fechado.** A descrição da 165702 ainda lista três pontos "Em aberto" (consumo fora da
   entrega com chave da Omni, "Sem fila" no centro de custo, chat e e-mail como protocolo). Dois foram respondidos em
   comentários; o primeiro não. A entrega não diz o que foi feito de cada um. Caminho: a entrega fecha cada "Em
   aberto" do card numa linha, ou diz que segue aberto.
6. **Deploy repetido no card e no PR.** O mesmo aviso de deploy está nos dois, escrito duas vezes, com risco de
   divergir. O público é diferente (implantação e suporte no card, revisor no PR). Pergunta: o card cita "aviso
   completo na descrição do PR" e fica só com o que a implantação executa?
7. **Configuração densa demais em três frases.** Na 165702 o item 2 junta três ações (origem, preço, marcar o
   "Aplicar ao período") e um caso de instalação (OpenRouter). Para funcionalidade com cadastro, o passo a passo do
   167250 é mais fácil de seguir. Pergunta: lista curta numerada dentro do item, contra a regra "um parágrafo"?
8. **O 167250 não tem lugar no modelo.** A funcionalidade nova grande pediu "Como usar", "Limitação da arquitetura" e
   recomendação de reestruturação. O modelo atual não diz se isso some, vai para outro comentário ou para documentação
   (wiki ou `docs/` do repositório).

## Perguntas para a revisão

1. A entrega distingue "combinado com a PM" de "decidido no desenvolvimento"? Como?
2. Entram "Validado" e "Desempenho medido" como itens do modelo?
3. Onde vão os achados fora do escopo: card próprio citado na entrega, item no comentário ou só no dossiê?
4. A entrega fecha os "Em aberto" do card?
5. O deploy fica completo no card ou só o que a implantação executa?
6. Funcionalidade nova grande tem um modelo próprio (com "Como usar") ou o mesmo modelo com documentação à parte?
