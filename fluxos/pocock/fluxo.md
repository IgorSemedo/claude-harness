# Fluxo Matt Pocock (plugin Skills For Real Engineers)

Vale na sessão em que foi escolhido (`fluxo@pocock`). As skills de outros fluxos ficam negadas nesta sessão
pelo hook `fluxo-skill.sh`. O processo é o do plugin; este arquivo só adapta ao meu ambiente.

## Fases

O roteiro é o fluxo principal da skill `ask-matt`. As fases são comandos que eu digito; o modelo não
consegue chamá-los. Ao fim de cada fase, diga em uma linha qual é o próximo comando e por quê.

1. Origem: o card do Azure DevOps (ler livremente, nunca alterar). Comece lendo o card e o código da área.
2. `/grill-with-docs`: escopo por entrevista, uma pergunta por vez, até fechar as dúvidas.
3. `/to-spec`: a spec, a partir da conversa.
4. `/to-tickets`: tickets verticais pequenos, cada um do tamanho de um PR do time, com as dependências.
5. `/implement` por ticket. Modo padrão (decidido em 16/12/2026): a sessão pai guarda a lógica (entrevista, spec,
   tickets, decisões, estado, diário, revisão do relatório) e cada ticket vai para um subagente `general-purpose`
   em sequência, com contexto limpo, que implementa, commita na branch e devolve o
   relatório. A skill `implement` do plugin tem `disable-model-invocation` (só eu a invoco), então o subagente usa a
   `implement-pocock`, cópia pessoal do mesmo roteiro sem a trava (`~/.claude/skills/implement-pocock`, criada por
   decisão minha em 16/12/2026; conferir a cópia se o plugin mudar o roteiro); o pai confere o commit e atualiza estado e diário. Sem `/clear` entre tickets: a sessão única mantém
   `/task` e `fluxo@pocock` e gera um bloco de diário por card. O gate de skills e de tarefa reconhece o
   subagente (sonda de 16/12). Sem `/implement-spec` (implementadores em paralelo, custo alto) sem eu pedir.
   Os comandos do plugin aparecem como `/mattpocock-skills:<skill>`. O `/clear` com redigitação manual continua
   possível, com o alerta de "Iniciar e retomar".
6. Revisão: o `/implement` chama a `code-review` do plugin. O Claude Code tem um `/code-review` nativo com o
   mesmo nome; ao revisar, diga qual das duas rodou.
7. Gate de testes manuais (decidido em 18/12/2026): depois do último ticket e antes do `/pr`, o `roteiro-manual.md` da
   tarefa é executado inteiro, item por item, com o status anotado (aprovado, ou falhou com o que se viu). Quem executa:
   eu, ou o Claude pelo navegador do app, conferindo pela imagem. Item que falha vira correção (no ticket de origem ou
   num ticket novo, com o meu ok) e o item é refeito. O desenvolvimento só é marcado como concluído com todos os itens
   aprovados. Proponha o gate sem eu pedir quando o último ticket fechar.
8. `/pr` para o texto do PR (no padrão dos PRs do time no repositório; a descrição cabe em 4000 caracteres, limite do campo do
   Azure DevOps, então escreva já dentro de 3800 e meça com `len()` antes de entregar) e `/retro` quando a tarefa fechar.

Tarefa pequena (cabe numa sessão, um PR): pode pular `/to-spec` e `/to-tickets` e ir de `/grill-with-docs`
direto a `/implement`, como a `ask-matt` prevê. Diga quando recomendar isso.

## Iniciar e retomar

Depois do protocolo comum (`/task`, `fluxo@pocock`, card):

- Iniciar: leia o card (só leitura), dê `git fetch` na VM, leia a área do código, crie
  `~/vault/Trabalho/10-Tarefas/<repo>/tarefa@<card>/estado.md` e proponha o primeiro comando, `/grill-with-docs`. Sugira o
  Opus para a entrevista, a `/to-spec` e os spikes; o `/implement` roda no modelo padrão.
- Retomar (inclusive depois de `/clear` entre tickets): leia o `estado.md` e só os arquivos que ele cita
  (`spec.md`, `issues/`, glossário, ADR). Briefing sem alterar nada: onde parou, o que mudou no repositório desde
  então e o próximo comando, que vem do "Próximo passo" do estado.
- Sem card na mensagem, pergunte qual.
- Alerta do `/clear`: o `/clear` abre uma sessão nova (novo `session_id`), e tanto a referência do `/task` quanto a
  escolha do `fluxo@pocock` valem só por sessão (`fluxo-lib.sh` grava em `claude-fluxos/<session_id>`). Depois de
  cada `/clear` é preciso redigitar `/task [card] - título`, `fluxo@pocock` e o `/implement` do próximo ticket.
  O `SessionStart` com `source=clear` não recebe o id da sessão anterior, então um hook não restaura isso sozinho.

## Agent skills

Configuração que o `/setup-matt-pocock-skills` gravaria no repositório. Não rode o setup: os repositórios do
time não recebem arquivo de harness, e esta seção substitui o que ele gravaria.

### Issue tracker

Markdown local, fora do repositório, no vault: `~/vault/Trabalho/10-Tarefas/<repo>/tarefa@<card>/`, com todos os arquivos da tarefa dentro dela.

- A spec é `spec.md` nessa pasta.
- Um arquivo por ticket em `issues/<NN>-<slug>.md`, numerados a partir de `01` na ordem de dependência, com
  `Blocked by:` e `Status:` no topo e conversa em `## Comments` no fim.
- "Publicar no issue tracker" é criar o arquivo nessa pasta; "buscar o ticket" é ler o arquivo pelo caminho
  ou número que eu passar.
- `<card>` é o número do card do Azure DevOps; sem card, `tarefa@<slug>`.
- Nunca grave `.scratch/` nem nada disso dentro do repositório.

### Triage labels

Não configurado: o `/triage` não é usado neste fluxo.

### Domain docs

Single-context, fora do repositório: `~/vault/Trabalho/20-Areas/<repo>/GLOSSARY.md` e `~/vault/Trabalho/20-Areas/<repo>/adr/`.
Se o repositório já tiver `GLOSSARY.md` ou `docs/adr/` próprios, leia-os também, mas grave só no vault.

## Adaptações ao CLAUDE.md

- Teste: a `tdd` vale onde a regra tem ramo, cálculo, dinheiro, permissão, segurança ou banco. Tela, texto e
  ligação entre camadas ficam no roteiro manual. Teste na estrutura que o repositório já tem.
- Roteiro manual: não é executado ticket a ticket. O ticket fecha com código e testes automatizados, e o subagente
  devolve os passos manuais no relatório; o pai os acrescenta, no mesmo turno em que fecha o ticket, a
  `roteiro-manual.md` na pasta da tarefa (uma seção por ticket: ambiente, perfis, cada passo com o resultado esperado
  e caixa de status). O roteiro é executado no gate de testes manuais (fase 7).
- Checagem de tela por ticket (decidido em 18/12/2026, com agente desde 22/12/2026): ao aceitar um ticket que mexe em tela,
  o pai prepara os dados no banco do dev, despacha o agente `pocock-tela` com os itens do `roteiro-manual.md` (passo e
  resultado esperado), o repositório, o perfil e os dados preparados, confere o efeito no banco, restaura e marca os itens.
  Como entrar e navegar está em `~/vault/Trabalho/20-Areas/<repo>/teste-em-tela.md`, que o agente lê; o que ele apontar como falta
  no documento, o pai corrige lá. O subagente do ticket não usa o navegador. O gate da fase 7 segue
  com o roteiro inteiro, inclusive os itens já marcados.
- Commit: o `/implement` commita na branch atual ao fim do ticket; vale, com stage só dos arquivos da mudança.
  Push e PR são meus.
- Estado: `estado.md` na pasta da tarefa, no formato da seção "Continuidade entre sessões" do README do
  harness, atualizado no mesmo turno ao fim de cada fase e de cada ticket (decisões com o porquê, onde parou,
  próximo comando). Na entrevista, antes do `/to-spec`, é ele que guarda os fatos e as decisões.
- Retomada: ver Iniciar e retomar.
- Antes de ler o código da área, `git fetch` no repositório (via ssh na VM).
- Vault: ao fim de cada fase, commit no `~/vault/Trabalho` só dos arquivos da tarefa.
- Tamanho: ticket que passar do tamanho de PR do time volta para o `/to-tickets` dividir.
- Conflito entre uma skill do plugin e o `CLAUDE.md`: vale o `CLAUDE.md`; diga qual regra.

## Reforços

Regras que o plugin não traz. Cada uma entra no comando indicado, sem fase nova nem parada extra.

- Critério de aceite (`/to-tickets`): todo ticket traz critérios observáveis, cada um com um exemplo concreto
  (dado, quando, então) tirado do card ou da spec. Descreve resultado, nunca solução. Ticket que toca banco,
  implantação ou tela traz também critério de prontidão de produção (implantação pelo `diffBD` ou `migrate` numa
  instalação existente, volume, falha, réplica) e de experiência (a tela usada de verdade), porque 3 dos 4 defeitos
  que escaparam na 168914 estavam aí sem critério. Cada critério diz como será conferido (nome do teste automatizado,
  item do roteiro manual ou checagem de tela), e a caixa só é marcada com essa evidência.
- Cobertura (`/to-tickets`): antes de pedir o meu ok, mostre uma tabela decisão da spec para ticket, com a
  verificação de cada critério. Decisão sem ticket, ticket sem decisão que o justifique e critério sem verificação
  voltam para ajuste. Depois da aprovação, ticket novo só com o meu ok.
- Premissa não validada (`/to-spec` e `/to-tickets`): dúvida aberta com a PO entra na spec como "Premissa não
  validada", e o ticket que depende dela leva a mesma marca e o nome da dúvida.
- Spike (antes do `/to-tickets`): risco técnico que só se resolve rodando vira spike curto na VM com a `prototype`,
  com a pergunta e o critério de resposta escritos antes. O resultado entra na spec como decisão.
- Revisores (`code-review`): os 2 subagentes (Standards e Spec) saem com `subagent_type` `general-purpose` e `model`
  `sonnet`, para não herdarem o Opus quando eu troquei a sessão para ele. Cada um traz o diff e as fontes no prompt;
  eu confiro o trecho citado antes de afirmar.
- Relatório do ticket (`/implement`): o subagente devolve, nesta ordem: hash do commit, contagem dos testes, passos
  manuais, achados da `code-review` (cada um com a fonte, Standards ou Spec, e o tratamento) e obstáculos: o que o
  bloqueou, o que contornou, o que não fez e por quê, e todo arquivo fora do ticket que tocou.
- Destino dos achados (`code-review`): depois de conferir o trecho citado, o pai grava no arquivo do ticket a seção
  `## Achados da revisão`, com um destino por achado: corrigido (virou ajuste commitado), descartado (real, fora do
  escopo; vira pendência com o motivo) ou falso alarme (o trecho não confirma, ou não é defeito). Ao fechar a
  tarefa, o pai grava no `confiabilidade.md` uma linha com o total e a divisão (ex.: 12 achados: 7 corrigidos, 2
  descartados, 3 falsos alarmes).
- Registro de confiabilidade (todas as fases): o pai mantém `confiabilidade.md` na pasta da tarefa, no molde do
  `roteiro-manual.md` e fora do `estado.md` (que guarda só o progresso), com a tabela (quando, ticket, tipo, etapa que
  pegou, lente, commit) e uma linha no mesmo turno de cada evento. Tipo: decisão
  (eu decidi algo que só eu podia), mecânica (eu fiz algo que o harness poderia ter feito) ou defeito (algo errado
  achado depois que o subagente deu o ticket por pronto). Etapa: testes do subagente, revisão, aceite pelo diff,
  checagem de tela, gate manual, Igor, PR do time ou depois do merge. Lente, só para defeito: integridade funcional,
  prontidão de produção, adequação ao problema ou experiência. Ao fechar a tarefa, o pai soma a tabela numa linha e
  eu confiro a classificação. Intervenção mecânica que aparecer duas vezes vira proposta de automação.
- Aceite do ticket (`/implement`): antes de dar o ticket por fechado, o pai lê o diff, não só o relatório. Ele anota
  o hash do HEAD antes de despachar o subagente e, na VM, roda `git diff --stat <base>..HEAD` e `git status`; confere
  que só há arquivos do ticket (inclusive os novos e os sem commit), que nenhum teste foi enfraquecido, que o relatório
  não omite nada e que todo critério tem a verificação marcada. Diff acima de 544 linhas de produção: `--stat` primeiro
  e leitura só do que o relatório não explica. Ao aceitar, grava no `Status:` do ticket os hashes de todos os commits
  dele, inclusive os de ajuste; correção posterior entra na mesma linha e no registro como defeito.
- Lote (`/implement`, só quando eu pedir um intervalo, como "do 12 ao 16"): o pai despacha um ticket por vez, em
  ordem de dependência, com o aceite pelo diff e o registro de cada um, sem esperar meu pedido entre eles. Antes de
  cada despacho lê os limites do plano com `mcp__ccd_session_mgmt__get_usage` e não despacha se o uso mais o custo do
  último ticket passar de 80% da janela de 5 h ou de 70% da semanal; o custo de cada ticket (percentual antes e depois)
  vai para o `confiabilidade.md`. Para também numa parada do subagente, numa regra de Parada ou num defeito achado no
  aceite (sem seguir para quem depende dele). Sem a ferramenta, sem lote. No fim, um resumo por ticket.
- Parada (`/implement`): pare e pergunte se a spec for ambígua, se precisar alterar arquivo fora do ticket, se o
  mesmo teste falhar duas vezes pelo mesmo motivo ou se o ticket passar do tamanho de PR do time.

### Escada de confiança

Quanto o pai faz sem mim depende da categoria do ticket, e cada categoria sobe ou desce um degrau só com a evidência
do `confiabilidade.md`. Categorias: regra (lógica e banco), tela, implantação (script, migração, cron, `diffBD`) e
relatório. No `/to-tickets`, cada ticket ganha `Categoria:` no topo, ao lado de `Status:`, com uma ou mais; ticket
criado antes desta regra recebe a dele no aceite. Vale o degrau mais baixo entre as categorias do ticket.

| Degrau | O pai faz sem mim | Eu ainda faço |
|---|---|---|
| 0 | implementa, testa, revisa e aceita o ticket que eu disparo, ou o intervalo que eu peço (regra Lote) | disparo cada fase e cada ticket, aprovo spec e tickets, executo o gate manual inteiro, reviso antes do PR |
| 1 | encadeia os tickets desbloqueados da categoria sem eu pedir o intervalo, com as travas da regra Lote | aprovo spec e tickets, gate manual inteiro |
| 2 | tira do gate manual o que a checagem de tela e os testes já conferiram | aprovo spec e tickets, o resto do gate |
| 3 | segue do `/to-tickets` ao `/implement` se a tabela de Cobertura fechar sem lacuna | aprovo a spec, reviso o PR |

Degrau atual de cada categoria (mudar exige o meu ok, registrado nas Decisões do README do harness):

| Categoria | Degrau | Desde |
|---|---|---|
| regra | 0 | 21/12/2026 |
| tela | 0 | 21/12/2026 |
| implantação | 0 | 21/12/2026 |
| relatório | 0 | 21/12/2026 |

- Ticket limpo: nenhum defeito dele no `confiabilidade.md` com etapa gate manual, Igor, PR do time ou depois do
  merge. Defeito pego pelos testes do subagente, pela revisão, pelo aceite pelo diff ou pela checagem de tela não conta
  contra: é o harness contendo.
- Subida: 5 tickets limpos seguidos na categoria desde a última mudança de degrau (ponto de partida, sem medição). Na
  soma do fim da tarefa, o pai conta por categoria, lendo o `confiabilidade.md` e a `Categoria:` dos tickets das
  tarefas desde a data da tabela, e propõe a subida.
- Descida: defeito pego no gate manual, por mim ou depois zera a contagem e desce a categoria um degrau. Vale na hora
  na tarefa em andamento; o pai avisa e propõe a mudança da tabela.
- Teto: degrau 2 em diante só com o verificador de contexto limpo, ou outra checagem que pegue defeito de implantação
  e de tela antes de mim. Até lá, o máximo é o 1.

## Fim

Diário por passo de ticket (decidido em 16/12/2026, para não perder o fio da história): no `/implement`, cada passo
(teste escrito e visto falhar, código que o faz passar, suíte rodada, commit, revisão, ajuste da revisão) ganha um
bullet no diário, no mesmo turno em que termina. O subagente do ticket grava os bullets com o `diario.py` (o script
usa a sessão e a tarefa do pai) e a sessão pai confere que caíram no bloco certo.

Diário: uma nota ao fim de cada fase (`/grill-with-docs`, `/to-spec`, `/to-tickets`), de cada ticket do `/implement`
e do `/pr`, no mesmo turno em que atualiza o `estado.md`. O estado guarda só o progresso da tarefa; o registro do que
foi feito e quando vai para o diário.

Ticket pronto: `/pr` para o texto e, ao fechar a tarefa, `/retro`. Lembre `/esforco-do-dia` (Time Log do card) e
`/task-end`. Marque o `estado.md` como encerrado (Próximo passo "Nenhum").
