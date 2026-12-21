# claude-harness

Meu harness pessoal do Claude Code, no escopo de usuário (`~/.claude`).
Vale em todos os projetos sem criar arquivos nos repositórios do time.

## O que é versionado

O `.gitignore` funciona como lista de permissões: ignora tudo e libera só o harness.

| Caminho | Para quê |
|---|---|
| `CLAUDE.md` | instruções globais, carregadas em toda sessão (manter curto) |
| `settings.json` | permissões, hooks, env (nunca tokens aqui) |
| `hooks/` | scripts chamados pelos hooks |
| `skills/` | playbooks carregados sob demanda |
| `agents/` | subagentes |
| `ambientes/` | regras do ambiente de trabalho, carregadas pelo link `~/projetos/CLAUDE.md` |
| `commands/` | comandos de barra (ainda sem nenhum) |

Fica **fora** do git: estado da ferramenta (`projects/`, `sessions/`, `cache/`,
histórico, credenciais). Detalhes de projetos da empresa ficam no vault (`~/vault/Trabalho/20-Areas/`), não aqui.

## Repositório

- Remoto: GitHub, repositório privado `claude-harness`, via **HTTPS**.
- Hash: **SHA-1**. Um remoto criado em SHA-256 recusa o push
  ("the receiving end does not support this repository's hash algorithm").
- Autenticação: PAT colado no lugar da senha. Se o token for fine-grained,
  ele precisa incluir este repositório com *Contents: Read and write*.
- Máquina da empresa: nunca chave SSH na conta do GitHub nem `credential.helper store`; no máximo `cache`
  com tempo limite. A conta pessoal não fica presa a esta máquina.

## Fluxo de mudança

Uma falha do agente, a menor mudança no lugar certo, um commit sem pedir. O push é meu.

- O plano fica nos Próximos passos, cada passo com status: `[ ]` pendente, `[~]` em andamento. Ao concluir, o
  passo sai da lista, com o commit citado no git e, se couber, em O que existe.
- Um passo por turno quando altera configuração; investigação só de leitura pode ir num turno só. "Seguir" na
  parada aprova o passo seguinte.
- Commit sem pedir ao fim de cada passo, só com os arquivos dele; antes de uma mudança grande, uma tag para o
  rollback.
- Passo concluído que deixa algo que a sessão precisa saber que existe (hook, agente, skill, regra, fluxo) vira
  uma linha em O que existe, com onde mora e o que faz; o detalhe de como foi feito fica no git. Passo que só
  corrigiu texto ou defeito não entra. Os Próximos passos guardam só o que está aberto.

## Contrato de um fluxo

Todo `fluxos/<nome>/fluxo.md` segue as mesmas seções, para os fluxos ficarem iguais de usar. O protocolo de
iniciar e retomar (`/task`, `fluxo@<nome>`, card) é global, está no `CLAUDE.md` e não se repete aqui.

1. Fases: cada uma com o comando que a roda; ao fim, a sessão diz o próximo comando.
2. Iniciar e retomar: só o que é do fluxo (o que ler primeiro, onde mora o estado, quando sugerir o Opus).
3. Estado: arquivo, pasta e formato (seção Continuidade entre sessões), atualizado no mesmo turno de cada fase.
4. Reforços: regras que o pacote não traz, uma linha cada, com o comando onde atuam.
5. Adaptações ao `CLAUDE.md`: onde o pacote conflita com as regras gerais; vale o `CLAUDE.md`.
6. Fim: quando anotar no diário, entrega, retro e o lembrete do esforço.

Mais o `manifesto.json` com as skills do fluxo (prefixo de plugin aceito). O `fluxo.md` do `pocock` é o exemplo.

## Instalar em outra máquina

Não substitua a pasta `~/.claude` de lá, porque ela tem o estado daquela instalação.
Clone em uma pasta temporária e mova a `.git` e os arquivos do harness para dentro de `~/.claude`.

## Decisões

Decisão tomada em conversa só vale para a próxima sessão se estiver aqui. Mudar uma delas exige o meu ok.

| Data | Decisão | Porquê |
|---|---|---|
| 12/12/2026 | `~/projetos` fica só com as montagens SSHFS e o link `~/projetos/CLAUDE.md`. O que sair de lá vai para o vault (`~/vault`) ou para o harness (`~/.claude`); não criar pasta ou raiz nova para isso | evitar um terceiro lugar genérico, como foram o `~/.claude-config` e o `~/projetos/claude`. Critério: README do vault, seção "O que vem para cá e o que não vem". O link é exceção porque carrega as regras de ambiente |
| 13/12/2026 | `~/projetos/claude/referencias` é avaliada arquivo por arquivo, como foi feito com o `MAPA.md` | cada arquivo tem destino diferente (vault, harness ou descarte) |
| 13/12/2026 | "tarefa" no lugar de "task" em nomes, pastas e textos novos (`~/vault/tarefas/`, `tarefa@<id>`); `harness@` ativa o harness | é como eu me refiro às tarefas. Caminhos antigos que ainda existem (`~/projetos/claude/tasks`, `task@` nos dossiês e no histórico do git) só mudam quando forem movidos |
| 13/12/2026 | Continuidade entre sessões por arquivo de estado e hooks, sem depender de memória da sessão nem de eu lembrar de pedir | uma sessão nova divergiu do plano (propôs `~/trabalho`) porque a decisão existia só no chat |
| 13/12/2026 | Duas camadas, nenhuma dependente de gatilho ou de pedido. Comportamento e regras de continuidade ficam no `CLAUDE.md` global; hooks garantem o estado no contexto no início e depois do compact; `harness@` é só atalho. O `Stop` fica adiado até o registro falhar no uso real | as regras de trabalho estavam neste README e só entravam com `harness@`, então sessões de tarefa ficavam sem elas |
| 13/12/2026 | Subagentes com modelo fixo: `Explore` (Sonnet com esforço medium, substitui o embutido; Haiku com low descartado porque em legado a lógica fica em caminhos indiretos e um chamador esquecido custa caro) e `testador` (Haiku). O modelo da sessão segue a decisão de 15/12 | sem configuração, subagentes herdam o modelo da sessão e o Explore embutido usa o alias `opus`; a documentação oficial recomenda modelos mais baratos para busca e tarefas delimitadas |
| 13/12/2026 | Antes de compactar, gravar no estado tudo que só existe na conversa e só então sugerir o `/compact` com texto de foco (fonte da verdade, próximo passo, regras de trabalho, o que não pode se perder). Regra na seção Continuidade do novo `CLAUDE.md`; a análise final avalia se um hook (`PreCompact`) pode reforçar | o compact resume a conversa sem controle sobre o que sobra; o que está em arquivo não depende dele |
| 13/12/2026 | Hook `PreCompact` imprime o foco do resumo do compact, sem bloquear | o stdout vira instrução do resumo, então o auto-compact deixa de rodar sem foco; bloquear o automático estouraria o contexto |
| 13/12/2026 | Tamanho do `CLAUDE.md` global segue a documentação oficial: abaixo de 200 linhas. A meta anterior de ~120 deixa de valer | a documentação diz que arquivo maior gasta contexto e reduz a aderência, e põe o limite em 200; chegar a 120 exigiria cortar a Postura, que é regra de correção repetida |
| 13/12/2026 | Direção do harness: reduzir aos poucos as paradas passo a passo e trabalhar cada vez mais em loop, com skills e subagentes. Hoje vale "commitar e seguir"; cada redução de parada é uma decisão nova, tomada com evidência do uso real | quero autonomia sem precisar monitorar o tempo todo; a confiança para tirar uma parada vem de medir quanto o revisor e os testes pegam sozinhos |
| 13/12/2026 | Dossiês copiados para o vault sem o histórico do repositório `~/projetos/claude/tasks` (532 commits); a origem fica como backup até a 165702 terminar | o histórico cobre todas as tarefas desde o início do git e não tem mais valor; o backup cobre a única tarefa aberta enquanto ela roda |
| 16/12/2026 | `~/projetos/claude` (inclusive `tasks/`) apagado antes de a 165702 terminar. Substitui a condição de 13/12 de manter a origem como backup. `~/projetos` fica só com as montagens SSHFS e o link `CLAUDE.md` | os dossiês estão no vault (165702 e 168914 na árvore; 167250 e 167307 e seus 99 e 11 arquivos no commit `1438ff9` do git do vault); duas cópias no mesmo lugar não servem. O histórico de 532 commits foi descartado de propósito |
| 16/12/2026 | Lembrete do diário também depois de gravar `estado.md` de tarefa ou este README por Edit/Write, dividindo o limite de 20 minutos com o do commit. Descartada a nota de abertura e de fechamento pelo `/task` e `/task-end` | o formato do diário exige resultado no passado (nota de abertura seria intenção), e o `/task-end` limpa a referência antes de o modelo agir, então a nota não cairia no bloco certo; os dois comandos são do plugin do time |
| 16/12/2026 | O processo de entrega do Igor (branch da `master`, merge da `master` na branch antes do push, PR com squash na `master`, cherry-pick do commit de squash para a versão pela interface do Azure) fica na seção Git de `ambientes/selbetti-desenvolvimento.md`, vale para nexus e monitoria e prevalece sobre o texto de fluxo das skills do time. O texto do PR segue o modelo da skill de cada repositório (`pr-nexus`, `pr-monitoria`), sem skill única no harness; `squash-nexus` não roda e `cherry-pick-nexus` só como plano B | as duas skills de PR têm o campo Impacto próprio (nexus: `admNcall bd`, `classes/local`; monitoria: `migrate`, `queue:restart`, `route:cache`), então uma só serviria mal aos dois; `squash-nexus` integra na `master` local e dá push direto, sem PR, contra a prática; o harness não altera arquivos dos repositórios do time |
| 16/12/2026 | As skills do time (`.claude/skills/` de cada repositório montado em `~/projetos`) são descobertas numa sessão aberta no `~`, depois de listar a pasta ou ler um `SKILL.md` pelo SSHFS; não é preciso abrir a sessão no repositório. Testado só na nexus (5 skills); na monitoria vale por inferência do Igor (repositórios criados da mesma forma), sem teste, porque a VM estava desligada | o mecanismo é por caminho, não por repositório; se na monitoria a skill não aparecer no primeiro uso, reabrir como pendência |
| 16/12/2026 | O conteúdo da empresa fica isolado em `~/vault/Trabalho/` desde já, como se o remoto existisse: o git da raiz do vault ignora `/Trabalho/` e só terá README, `Modelos/`, `.obsidian` e o pessoal (git novo, sem o histórico atual); `Trabalho/` tem git próprio, local, e herda o histórico atual. O diário e o status report ficam em `Trabalho/50-Diario/`. Substitui o "sem `Trabalho/` agora" da proposta de 15/12 e a parte "um git só" da Decisão de 13/12: passam a ser dois | evita migrar e reescrever as referências outra vez quando o remoto chegar; o histórico atual tem conteúdo da empresa e não pode ser empurrado, então ele acompanha o `Trabalho/`. Custo: o conteúdo da empresa segue sem backup (o remoto pessoal não o cobre) e a migração passa a mover também o `50-Diario` e a trocar o caminho nos scripts do diário |
| 17/12/2026 | Vault migrado. Dentro de `~/vault/Trabalho/`: `00-Inbox`, `10-Tarefas` (`pendencias.md` e `<repo>/tarefa@<card>/`), `20-Areas/<repo>/` (visão geral, notas de módulo, `GLOSSARY.md`, `adr/`) e `20-Areas/infraestrutura/`, `50-Diario`, `90-Arquivo`. Na raiz: README, `Modelos/`, `.obsidian` e git novo que ignora `/Trabalho/`. Glossário e ADR passam de `10-Tarefas/<repo>/` para `20-Areas/<repo>/`, o que substitui o local da Decisão de 15/12 sobre glossário e ADR. Os caminhos de decisões antigas (`~/vault/tarefas/`, `~/vault/projetos/`, `~/vault/50-Diario/`) são históricos | roteiro aprovado em 16/12; glossário e ADR descrevem o sistema e não a tarefa, então ficam junto das notas do repo. Commit do vault: `a6e2b26` (estrutura), tag `antes-da-reorganizacao` para rollback |
| 13/12/2026 | Um git só para as tarefas, o do vault; nada de `.git` por dossiê | repositório dentro do vault vira repositório embutido (o vault deixa de versionar o conteúdo) ou obriga a ignorar `tarefas/`, deixando o `pendencias.md` sem git; o `commit-ok.sh` precisaria liberar commit em qualquer pasta de tarefa; o histórico de uma tarefa sai com `git log -- tarefas/<projeto>/tarefa@<id>` |
| 14/12/2026 | Forma do código segue o vizinho (pasta, quantas classes e de que tamanho, arrays ou objetos); a boa prática vale dentro desse molde; sair dele só com o meu ok no plano, com o custo dito. O plano compara o tamanho previsto com os PRs do time no mesmo repositório. Descartado: adotar a skill ponytail | PRs do nexus (8 meses): time com mediana de 2 arquivos e 23 linhas, 90% abaixo de 9 arquivos e 544 linhas; 167250 com 137 arquivos e 20,7 mil linhas, 165702 com 80 e 12,2 mil. A causa é regra nossa (convenção perdia para a prática), então a correção é nossa; a ponytail entraria em conflito com a `padroes-de-codigo`, não limita arquivo novo e traz hooks e scripts de terceiro. Quanto teste escrever fica para decisão separada |
| 14/12/2026 | Teste primeiro continua, proporcional ao risco: automatizado para regra com ramo ou cálculo, dinheiro, permissão, segurança e banco; tela, texto e ligação entre camadas no roteiro manual. Por item do Pronto quando, o caso do exemplo; borda, erro e permissão só quando o item declara o risco. Caracterização só do código que o passo move ou reescreve. Estrutura de teste do vizinho; suíte, bootstrap ou trait novos pedem ok. O plano compara a razão teste/produção com a do time | no nexus, os PRs do time com teste têm razão de 0,1 a 0,8; 167250 ficou em 1,2 e 165702 em 2,2, e o repositório não tem CI. O volume vinha das regras: quatro casos por item, caracterização da área tocada inteira e estrutura de teste própria |
| 14/12/2026 | Princípio da modularidade dos fluxos: o `CLAUDE.md` guarda só regras gerais e de segurança (comunicação, postura, proibições, push e autoria dos commits meus); todo o processo (ritmo, plano, testes, granularidade de commit, agentes, estado) é do fluxo escolhido com `fluxo@`, seja um pacote pronto (Superpowers, Spec Kit, Matt Pocock), o Fluxo SDD da organização ou um próprio. Em processo, o fluxo manda; o `CLAUDE.md` só veta o que fere um invariante | regras de processo no `CLAUDE.md` passam por cima do fluxo do pacote, e skills de fluxos diferentes ligadas juntas disputam o mesmo momento; quero adotar processos prontos sem desmontar o harness |
| 14/12/2026 | Sai a seção Fechamento do turno do `CLAUDE.md` (seis seções fixas), sem formato substituto; o Igor volta ao assunto quando achar um formato que queira. Referências ajustadas no `CLAUDE.md` (pendência e hash citados "na resposta") e no foco do `PreCompact` | a caixa de próximo passo do app já mostra resumo e pergunta, e o formato repetia os dois; não há padrão da comunidade para isso, só princípios gerais |
| 14/12/2026 | Purga do fluxo de trabalho e instalação nova que conhece a máquina: saem a `sdd`, o fluxo pessoal, `tarefa@`, a lista de tarefas no início, o agente `revisor` e as skills `comentario-card` e `mapear-projeto`; a `padroes-de-codigo` fica desativada (`SKILL.md.desativada`) até o Igor refazê-la; um fluxo novo começa do zero. Na base ficam o `CLAUDE.md`, as regras de ambiente, `Explore`, `testador`, hooks de segurança, `harness@` e o `fluxo@`. Os dados em `~/vault/tarefas/` ficam como histórico. Recuperação pela tag `antes-da-purga` | a `sdd` nunca rodou numa tarefa real e o fluxo antigo gerou PRs fora do padrão do time; o Igor quer começar do zero, testando pacotes da comunidade e fluxos próprios com rollback. Ressalva registrada: a recomendação era manter `revisor` e `comentario-card` com ajustes, e as regras de tamanho e molde continuam no `CLAUDE.md` |
| 15/12/2026 | `notas/` extinta: conhecimento de projeto fica só no vault (`~/vault/projetos/<repo>/`), e o `CLAUDE.md` manda lê-lo em repositório sem harness | a pasta tinha um arquivo, de um repositório que tem harness próprio (nunca lido pela regra), e o dono dela (`mapear-projeto`) saiu na purga; manter criaria terceira raiz de conhecimento de projeto, vetada pela decisão de 12/12 |
| 15/12/2026 | Sem script nem token no host para git nas VMs: `~/projetos/ferramentas/git-vm` e o arquivo do PAT saem; a primeira operação com o remoto no dia é o `git fetch` que o Igor roda num terminal, e o cache de 10 h da VM serve ao ssh do Claude depois. Regra registrada em `ambientes/selbetti-desenvolvimento.md` (`410b112`) | o script só existia para o Claude autenticar sem o cache; o cache já cobre o uso (conferido com `git ls-remote` por ssh na nexus), e o token em texto puro no host ia contra a regra de não centralizar credenciais. Ressalva: monitoria não conferida (VM sem rota) |
| 15/12/2026 | O modelo padrão das sessões novas é definido pela organização e não é o Opus; o harness não o altera (nem `settings.json`, nem troca de modelo da sessão). Em tarefa que exige raciocínio, o agente sugere o Opus com `/model` e a troca é minha. Regra no `CLAUDE.md` (`ded30c9`). A chave `model: opus` do `settings.json` e a decisão de 13/12 sobre modelos (Opus na sessão, `CLAUDE_CODE_SUBAGENT_MODEL`) ficam desatualizadas e entram na classificação das Decisões | a organização fixou o padrão e eu não quero brigar com ele; o Opus continua valendo onde o raciocínio compensa o custo. Evidência local: esta sessão rodou em Sonnet com `model: opus` no `settings.json`; o mecanismo da organização não aparece em `policy-limits.json` |
| 15/12/2026 | Seção Reforços no `fluxos/pocock/fluxo.md`, com 5 regras que o plugin não traz: critério de aceite com exemplo concreto, tabela de cobertura decisão para ticket (com escopo congelado depois do ok), premissa não validada marcada na spec e nos tickets, spike para risco que só se resolve rodando, e condições de parada no `/implement`. Descartado: mais fases ou paradas | o `ask-matt` e as skills deixam de fora o critério verificável e a rastreabilidade (práticas de Specification by Example e do `/analyze` do Spec Kit); evidência de plano sem freio na 165702 (14 para 52 passos) e do risco da voz aberto na 168914. A `sdd` antiga falhou por excesso de cerimônia, então cada regra é de uma linha. Ainda não exercitadas: medir no primeiro ticket real |
| 15/12/2026 | Protocolo global de iniciar e retomar tarefa no `CLAUDE.md` (`/task`, `fluxo@<nome>`, card; briefing sem alterar nada na retomada; sem arquivo de prompt de retomada; próximo comando ao fim de cada fase; lembrete de `/esforco-do-dia` e `/task-end` ao entregar) e contrato de fluxo no README (6 seções iguais em todo `fluxo.md`). O `pocock` ganhou Iniciar e retomar e Fim. Descartado: arquivo modelo em `fluxos/`, porque o contrato só interessa a quem cria fluxo, que está em sessão de harness e já lê o README | padronizar o início e a retomada para eu não lembrar sequência diferente por fluxo; o `proxima-sessao.md` da 168914 era escrito à mão e repetia o `estado.md`. Não verificado: se `/task` e `fluxo@` sobrevivem a um `/clear` (assumo que precisam ser repetidos) |
| 15/12/2026 | Registro de tempo automático: o hook `hooks/esforco-registro.sh` (`UserPromptSubmit` e `Stop`) grava horário, sessão, pasta e tarefa, sem o texto das mensagens, em `~/.local/state/claude-esforco/`; `/esforco-do-dia` calcula janelas de atividade por tarefa (intervalo de até 30 minutos) com `janelas.py`, junta commits e vault e grava `~/vault/50-Diario/AAAA-MM-DD.md`. Substitui a decisão de 14/12 de entregar só na conversa. Sem commit automático do arquivo do dia | o Igor quer o dia registrado sem depender da memória dele nem minha, e só abrir o arquivo e copiar para o sistema de gestão; hook é determinístico, o modelo não. O tempo é estimativa de atividade na sessão, não cronômetro, e reunião ou trabalho fora do Claude entra só se informado. Premissa a calibrar: o intervalo de 30 minutos. Sessões anteriores ao hook entram pelas transcrições |
| 15/12/2026 | Diário central: as sessões, não o Igor, escrevem no `~/vault/50-Diario/AAAA-MM-DD.md`, um bloco por sessão e tarefa (card e título, início, bullets com a hora de cada um); sessões de tarefas diferentes escrevem em blocos diferentes ao mesmo tempo. Um script `diario` grava o bullet: acha a sessão por `CLAUDE_CODE_SESSION_ID` (conferido no ambiente do Bash, igual ao id de `~/.claude/session/<id>.json`, que traz a `/task`), usa `flock` e troca o arquivo de forma atômica, e recusa bullet com hash, caminho de arquivo ou termo interno de fluxo. O `estado.md` fica só com o progresso da tarefa. No fim do dia o agente `relator` lê o diário, valida contra as janelas do hook e os commits e grava `AAAA-MM-DD-status.md` no formato do Time Log, em arquivo separado para não sobrescrever o diário. O hook `esforco-registro.sh` fica, mas só como auditoria do tempo. Camadas para a nota não depender da boa vontade da sessão: (1) fallback do `relator` pelos commits do vault e do harness, pelas janelas e pela transcrição, com o bullet marcado como derivado; (2) medição diária de adesão (blocos com tempo e nota); (3) lembrete injetado logo depois de um `git commit`; (4) lembrete no início da sessão. O hook `Stop` que cobra a nota fica para depois da medição. Incorpora os 4 ajustes pendentes da `esforco-do-dia` (commits do vault e git do harness como fontes, pergunta card ou harness no Fechamento, intervalo de 60 min). Complementa a decisão de registro de tempo acima | o Igor não quer anotar nada: só ler o status report e copiar. A falha de 14/12 foi de fonte, não de hook (perdeu o harness, que era 55% do dia, e os PRs e o retorno no card, que só estavam nas mensagens de commit do vault); o `andamento.md` antigo, fonte do método manual, hoje equivale às mensagens de commit de `tarefas/`. Uma ferramenta que a sessão chama não garante nada sozinha, por isso as camadas. Não verificado: `PostToolUse` e `Stop` entregando contexto nesta instalação (suposição pelo Claude Code, testar em sessão nova), a adesão real das sessões, e o limite de 60 min (palpite). Risco: Obsidian aberto no arquivo do dia enquanto o script grava; regra: o dia é só leitura para o Igor, o ajuste vai no arquivo de status |
| 15/12/2026 | O `~/vault` vira o cérebro do Claude (ler e guardar informação), com pastas numeradas: `00-Inbox`, `10-Projetos` (a confirmar), `20-Areas`, `30-Recursos`, `50-Diario`, `90-Arquivo`. É um cofre só: o `~/claude-cerebro` (vazio, criado em 15/12) foi descartado pelo Igor. O vault do Windows (a estrutura numerada nasceu lá) será baixado para eu aproveitar boas ideias; ele é uma tentativa antiga de harness e será substituído pelo novo. O registro do dia vai em `50-Diario/AAAA-MM-DD.md` | um cérebro único e com histórico git, no lugar de dois cofres de papel parecido (veto de 12/12 à terceira raiz). Ressalvas: a reorganização mexe em 34 referências ao vault em 7 arquivos do harness e na tarefa 168914 ativa, então é feita por etapas e com ok próprio; o que eu leio e onde posso escrever sozinho ainda não foi definido |
| 15/12/2026 | O vault fica sem remoto por enquanto (git local). Lembrete e estratégia no `README.md` do vault: se um dia houver remoto pessoal, o conteúdo da empresa mora em `Trabalho/`, ignorado pelo git do vault; o histórico atual não pode ser empurrado porque já tem conteúdo da empresa | o `Trabalho/` do vault do Windows existe porque conteúdo da empresa no GitHub pessoal fere a política de segurança e fica no histórico mesmo depois de apagado; o `~/vault` daqui é quase todo da empresa. Risco aceito: perder o vault se a máquina falhar |
| 15/12/2026 | Glossário e ADR ficam no nível do repo, no vault: `~/vault/tarefas/<repo>/GLOSSARY.md` e `~/vault/tarefas/<repo>/adr/`, não dentro de `tarefa@<card>` e não no repositório do time. A tarefa fica em `tarefa@<card>` (`spec.md`, `issues/`, `estado.md`) | os dois descrevem o sistema e valem depois que a tarefa fecha (o ADR 0001 da nexus nasceu na 168914 e continua valendo); os repositórios do time não recebem arquivo de harness. Desvio do plugin, que grava na raiz e em `docs/adr/` do repositório |
| 16/12/2026 | `~/.claude-config` avaliado arquivo por arquivo: nada migra para o harness. Pasta apagada pelo Igor em 16/12/2026 (a cópia local de MAPA.md e settings.json, sem commit, já estava coberta pelo vault e pelo harness); o remoto `IgorSemedo/claude-config` no GitHub é o Igor quem exclui. Descartados o hook de travessão no chat (`aviso-travessao-chat.py`), a statusline, o resumo de turno, as skills `branch`, `commit` e `pr-monitoria`, os agentes, o `settings.json` e o instalador. A regra de travessão no chat segue só no `CLAUDE.md`, sem hook. Pendência: quando a VM da monitoria ligar, conferir se o formato de commit `task@<id> :: <tipo> :: <Módulo> :: <descrição>` está numa skill do repositório | tudo o que valia já está no harness (`guard-bash.sh`, `travessao.sh`, `Explore`, `testador`, `esforco-do-dia`, `ambientes/`), e o resto saiu na purga ou era do pacote da organização. O Igor decidiu não ter o hook de travessão no chat; o custo aceito é a regra depender só da aderência do modelo |
| 16/12/2026 | Os 13 min da 165702 no status de 15/12 não são divididos com outra tarefa | decisão do Igor; fecha o ponto que estava em aberto |
| 18/12/2026 | Fluxo pocock: roteiro manual acumulado por tarefa em `roteiro-manual.md` (o pai acrescenta a seção de cada ticket ao fechá-lo) e executado inteiro num gate de testes manuais, fase nova entre o `/implement` e o `/pr`; o desenvolvimento só é concluído com todos os itens aprovados (`fluxos/pocock/fluxo.md`, fase 7 e Adaptações) | pedido do Igor na 168914: conferir tela a cada ticket interrompe o ritmo e ele não quer pedir o gate em toda tarefa. Só no fluxo pocock; o fluxo `org` não foi alterado |
| 18/12/2026 | Playwright MCP no escopo do usuário (`claude mcp add playwright -s user`, `@playwright/mcp@0.0.88` fixado, Chrome do sistema, perfil em `~/.cache/playwright-mcp-perfil`, saída em `~/.cache/playwright-mcp-saida`, `--allowed-origins` só `local`, `local-1` e `local-2.cloudnexcore.com.br`), para a checagem de tela por ticket do fluxo pocock (Adaptações do `fluxo.md`) | pedido do Igor na 168914: o navegador do app pede permissão a cada clique, sem opção de liberar de vez. Login no dev pelo valor descartável que o modo dev aceita, nunca senha real. A liberação das ferramentas `mcp__playwright__*` nas permissões é do Igor |

## Continuidade entre sessões

Vale para o harness e para as tarefas de desenvolvimento. A fonte da verdade é um arquivo de estado por item
de trabalho; a conversa e o resumo do compact não são.

| Item | Arquivo de estado |
|---|---|
| harness | este README (seções Decisões, Onde parou, Próximos passos e Pendências) |
| tarefa de desenvolvimento | onde o fluxo da sessão define; no `pocock`, `~/vault/Trabalho/10-Tarefas/<repo>/tarefa@<card>/estado.md` |

Formato do `estado.md`, curto e sempre com estas seções:

```markdown
# Objetivo
# Plano           (um passo por linha: [ ] pendente, [~] em andamento, [x] feito, com o commit)
# Decisões        (data | decisão | porquê; mudar uma exige o meu ok)
# Onde parou
# Próximo passo
# Não fazer       (caminhos já descartados e por quê)
```

Hooks que mantêm isso sem depender de alguém lembrar:

| Momento | Hook | O que faz |
|---|---|---|
| Primeira menção do harness (existe) | `UserPromptSubmit` | mensagem cita `harness@`: carrega este README e o marca como ativo na sessão. O gatilho `tarefa@<id>` saiu na purga de 14/12/2026: a tarefa é retomada pelo que o fluxo da sessão define |
| Antes do compact (existe) | `PreCompact` | imprime o foco do resumo: fonte da verdade (estado do item ativo), o que preservar e as regras de trabalho; apaga as marcas `carregado-*` |
| Início da sessão e depois do compact | `SessionStart` | início: lembra `fluxo@` e `harness@`, sem carregar estado; depois do compact: reinjeta o fluxo da sessão e o README do harness, se foi o item ativo |
| Fim do turno (adiado) | `Stop` | houve edição e o estado do item ativo não foi atualizado: impede o encerramento uma vez e manda atualizar |

## O que existe

O que já foi feito e está em uso, para a sessão não propor refazer. Instalação nova que conhece a máquina; o que
saiu na purga de 14/12/2026 está na tag `antes-da-purga`. O como foi feito fica no git (tag `readme-completo`
guarda este README antes do enxugamento de 15/12/2026).

| O quê | Onde | O que faz |
|---|---|---|
| Regras gerais e de segurança | `CLAUDE.md` | postura, comunicação, continuidade, código, git, proibições; o processo é do fluxo da sessão |
| Proteção de comandos | `hooks/guard-bash.sh`, `hooks/testes/guard_bash_test.py` | testes (bloqueios, push que pergunta e comandos que passam; um mutante sem a regra de force-push é detectado; editar o teste só por Write/Edit, o heredoc cai no próprio guard); bloqueia force-push em qualquer forma, leitura de `.env` e do token do Azure DevOps (inclusive via ssh), a suíte `testes/phpunit.xml` da nexus e a fila `default`, o cron e o worker da monitoria; devolve "ask" para todo push |
| Permissões | `settings.json` | `deny` de segredos e force-push, `ask` de push, instalação e `sudo`, `allow` de git de leitura, `add`, `commit` e phpunit da monitoria; atribuição de commit e PR vazia (o modelo padrão é da organização, ver Decisões de 15/12) |
| Avisos de escrita | `hooks/format.sh`, `hooks/travessao.sh` | formata só onde o projeto já formata; avisa travessão gravado por Write ou Edit |
| Escolha de fluxo | `hooks/estado-prompt.sh`, `fluxo-lib.sh`, `fluxo-skill.sh`, `fluxos/` | `fluxo@<nome>` fixa um fluxo por sessão e injeta o `fluxo.md`; skill de outro fluxo é negada; fluxos: `pocock` (plugin `mattpocock-skills`) e `org` (manifesto vazio, esperando o plugin da organização) |
| Continuidade | `hooks/estado-prompt.sh`, `estado-inicio.sh`, `estado-compact.sh` | `harness@` carrega este README; o início lembra `fluxo@` e `harness@`; o compact reinjeta o fluxo e o README e imprime o foco do resumo |
| Registro de tempo | `hooks/esforco-registro.sh`, `skills/esforco-do-dia` | a cada mensagem e fim de turno grava horário, sessão e tarefa em `~/.local/state/claude-esforco/AAAA-MM-DD.jsonl` (sem o texto das mensagens); `/esforco-do-dia` junta isso aos commits e ao vault e grava `~/vault/Trabalho/50-Diario/AAAA-MM-DD.md` |
| Diário das sessões | `skills/esforco-do-dia/diario.py`, `hooks/diario-lembrete.sh` | cada sessão anota bullets no próprio bloco de `~/vault/Trabalho/50-Diario/AAAA-MM-DD.md`; o hook lembra na primeira mensagem depois da `/task`, depois de um `git commit` e depois de gravar (por Edit ou Write) um `estado.md` de tarefa ou este README (os dois últimos dividem o limite de 1 vez a cada 20 minutos, e nunca logo depois de uma nota); edição por Bash não é vista; testes em `diario_test.py` e `lembrete_test.py`; o agente `relator` (`agents/relator.md`) valida e gera `AAAA-MM-DD-status.md` a partir do dossiê de `relatorio.py` (com testes), acionado pela `/esforco-do-dia` |
| Testes dos hooks | `hooks/testes/fluxo_estado_test.py`, `edicao_test.py` | cobrem `estado-prompt`, `estado-inicio`, `estado-compact`, `fluxo-skill`, `conferir-implement-pocock`, `travessao` e `format` em HOME falso com cópias dos hooks reais; mutantes (regra tirada de um hook) foram todos detectados; o `fluxo-lib.sh` é coberto pelos hooks que o carregam. Rodar: `python3 hooks/testes/<arquivo>.py` |
| Verificador do README | `hooks/harness-check.py`, `hooks/testes/harness_check_test.py` | no início da sessão (`startup` e `clear`), o `estado-inicio.sh` roda o verificador, que só lê e imprime as divergências entre este README e o disco: caminho citado em O que existe e Pendências que não existe, hook, agente, skill ou fluxo sem menção, hook do `settings.json` sem arquivo e "Atualizado em" de Onde parou mais de 2 dias atrás do último commit. Em dia, fica em silêncio. Decisões e Próximos passos não são conferidos; nada é corrigido sozinho. Dois mutantes detectados |
| Subagentes | `agents/Explore.md`, `agents/testador.md` | `Explore`: busca com `rg` e `grep` via ssh na VM (Sonnet, medium); `testador`: roda testes na VM e devolve contagem e falhas (Haiku) |
| Regras do ambiente selbetti | `ambientes/selbetti-desenvolvimento.md` | carregadas pelo link `~/projetos/CLAUDE.md` ao ler arquivos sob `~/projetos`: VMs, git via ssh e cache de credencial, proibições de deploy e banco |
| Vault | `~/vault` (raiz com git próprio, sem o conteúdo da empresa) e `~/vault/Trabalho` (git próprio, histórico antigo; tag `antes-da-reorganizacao`), sem remoto | `Trabalho/` tem `00-Inbox`, `10-Tarefas` (estado e pendências), `20-Areas` (`<repo>/` e `infraestrutura/`), `50-Diario` e `90-Arquivo`; a raiz tem README, `Modelos/` e `.obsidian`; aberto no Obsidian |
| Skills comuns | `skills/esforco-do-dia`, `skills/padroes-de-codigo`, `skills/implement-pocock` | `implement-pocock` é a cópia pessoal da `implement` do plugin sem a trava `disable-model-invocation`, para o subagente de ticket (`hooks/conferir-implement-pocock.sh`, chamado pelo `estado-inicio.sh`, avisa quando o plugin muda o roteiro); `esforco-do-dia` grava o registro do dia em `~/vault/Trabalho/50-Diario/` (tempo pelas janelas do hook `esforco-registro.sh`, atividades pelos commits e pelo vault; o cálculo está em `janelas.py`, com testes em `janelas_test.py`); `padroes-de-codigo` está desativada (`SKILL.md.desativada`) até o Igor refazê-la |
| MCPs do usuário | `~/.claude.json` (fora do git: não vem na instalação em outra máquina) | `playwright` (decisão de 18/12/2026) e `azure-devops` (leitura de cards); recriar com `claude mcp add -s user`, sem token no comando |
| Notificação | `settings.json` | `notify-send` quando o Claude precisa de atenção |

## Onde parou

Atualizado em 16/12/2026. Para retomar: diga `harness@` e peça o briefing.

- O que o harness já tem está na seção O que existe.
- Sessão de 15/12 (tarefa `[000] - analise e melhoria de harness`): README enxugado de 68,7 para cerca de 31 KB
  (tag `readme-completo` guarda o original), `notas/` e `git-vm` extintos, modelo padrão da organização
  registrado, 5 Reforços no fluxo `pocock`, protocolo global de iniciar e retomar, vault como cérebro (sem
  remoto) e o registro de tempo (ver Decisões de 15/12 e o item Esforço em Próximos passos).
- Registro de tempo: hook, `janelas.py` (9 testes) e skill prontos. O hook nunca gravou até 15/12 15:53 porque
  `hooks/esforco-registro.sh` estava sem permissão de execução (modo 644; os testes o chamavam por `bash`, o app
  não consegue). Corrigido (modo 755, teste novo que exige execução de todo hook do `settings.json`). A hipótese
  anterior, "o app só carrega hooks no início da sessão", era errada: o lembrete do diário disparou na sessão em
  que foi registrado. Confirmado em 15/12 16:10, em sessão nova: o hook gravou sozinho 15 linhas desde 15:53:41, inclusive `task`, `stop` e `prompt` da sessão do teste. Primeiro teste real para 14/12: `~/vault/50-Diario/2026-12-14.md`
  (sem commit).
- Vault do Windows clonado em `~/vault-windows` (só leitura, nada executado). Análise feita: aproveitar as
  regras do vault (AGENTS.md), pastas numeradas e Modelos, formato do status report, notas de módulo que crescem,
  checklist de impacto de legado e testes de hook versionados; descartar a skill `demanda` (é a `sdd` de novo),
  instaladores, hook de push em perl, `ai-config/` dentro do vault e o ambiente de casa.
- Fluxos: `org` (manifesto vazio, esperando o plugin da organização) e `pocock` (plugin `mattpocock-skills` 1.3.2).
  Tarefa 168914 parada antes do `/to-spec`, esperando a resposta da Julia (comentário 20144628); o estado está em
  `~/vault/Trabalho/10-Tarefas/nexus/tarefa@168914/estado.md`.
- Comparação com o registro manual de 14/12 (8h43; harness 4h51 = 55% do dia): o automático perdeu o harness,
  os PRs e o retorno no card, fragmentou blocos e atribuiu a 168914 ao card (o Igor a contou como harness).
  O `andamento.md` antigo (diário com hora por passo, `~/projetos/claude/tasks/nexus/task@*`) era a fonte do
  método manual; hoje o equivalente são as mensagens de commit do vault em `tarefas/` (22 commits da 165702 em
  14/12, com PR, 6.3 e retorno no card). A skill os subaproveitou no teste.
- Diário central construído em 15/12 (ver Decisões e O que existe), passos 1 a 5 feitos. Achado: as transcrições NÃO são fonte confiável nem no dia seguinte (a janela da 168914 de 14/12 achada de manhã sumiu à tarde; o arquivo da sessão hoje só tem 15/12), então hook e diário são as fontes; a transcrição é só último recurso. No teste de 14/12 o agente trouxe a 168914 como card, enquanto o Igor a contou como harness: a pergunta card ou harness passou a ser fixa no Fechamento do `relator`.
- Feito em 15/12 e 16/12, com commit: testes do `guard-bash.sh` (89 comandos), revisores da `code-review` do pocock em `general-purpose` e `sonnet`, hook de tempo e lembrete de início confirmados, lembrete do diário também depois de gravar `estado.md` ou este README (Edit/Write), link do ambiente corrigido, `~/projetos` reduzido às montagens e ao link `CLAUDE.md` (`referencias` excluído, `claude/tasks` apagado, `atualizar-clientes` no vault), processo de entrega do nexus e da monitoria documentado no ambiente, e o desenho do vault aprovado (Decisões de 15/12 e 16/12).
- Feito em 16/12 (tarde): leva do `implement-pocock` commitada, 42 testes novos dos hooks (9 mutantes detectados), `~/.claude-config` avaliado e apagado (nada migrou), guia corrigido, decisões do Igor registradas (pocock em teste, Superpowers depois, Playwright em aberto, 13 min sem dividir). O status de 16/12 foi gerado pela sessão da 165702.
- 17/12: sessões antigas conferidas paradas, vault limpo e migrado (decisão de 17/12; tag `antes-da-reorganizacao`, commits `a6e2b26` e raiz nova `20a22e1`), caminhos trocados em scripts, testes (47 do esforço e 47 dos hooks) e docs, `diario.py` real provado no novo caminho. O lembrete de Edit/Write não veio na migração porque o README foi editado por Bash (o hook só vê Edit e Write) e as notas recentes seguravam o limite de 20 min; o lembrete chegou à sessão num Edit real do README às 08:47, fora do limite. Falta: a análise do `/esforco-do-dia` no Azure DevOps e o resto da lista.

## Próximos passos

O que já está feito e em uso está em O que existe; o como foi feito está no git (tag `readme-completo` guarda a
versão com todos os passos). Aqui ficam só os itens abertos, com `[ ]` pendente e `[~]` em andamento.

- [~] Primeiro fluxo da comunidade: testar o `pocock` numa tarefa real de ponta a ponta
  - Feito: plugin instalado (1.3.2), `fluxos/pocock/` criado e testado até a entrevista na tarefa 168914; o
    `fluxo.md` já recebeu as correções do teste.
  - [~] Numa sessão nova com `fluxo@pocock`: seguir até `/to-spec` e `/to-tickets` na 168914 (a sessão da tarefa está nisso; não mexo). Conferido em 15/12: as 7 skills do `fluxo.md` existem no plugin 1.3.2 (`grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `retro` com `disable-model-invocation`, só por barra; `pr`, `code-review` normais); falta ver o formato de `tool_input.skill` no hook da `Skill`.
  - [ ] Decidir se o `pocock` vira o fluxo padrão. Em 16/12 o Igor disse que ainda não terminou de testar o `pocock` e quer montar também um fluxo com o Superpowers (`fluxos/superpowers/`, seguindo o contrato de fluxo), depois do teste do `pocock`; a decisão de padrão fica para depois dos dois. Superpowers é o
    segundo da lista: plugin, mas injeta a `using-superpowers` em toda sessão, impõe TDD para todo código
    (contra teste proporcional ao risco) e grava planos em `docs/superpowers/`, que entrariam no PR do time.
    Spec Kit, OpenSpec e BMAD gravam pastas e skills no repositório; o GSD traz hooks que disputam com os nossos.
  - [ ] Medir as 6 regras da seção Reforços (a dos revisores da `code-review` entrou em 15/12) do `fluxo.md` no primeiro ticket real: quais o agente seguiu, quais
    geraram ruído e se alguma precisa virar mais curta ou sair.
- [~] Fluxo da organização (`org`): em espera desde 14/12/2026 porque os devs do plugin Fluxo SDD pediram para não
  usá-lo ainda. Falta conferir numa sessão nova com `fluxo@org` (`/context`) que o `fluxo.md` entra; subagente não
  serve de prova, recebe o `CLAUDE.md` do início da sessão que o criou. O manifesto está sem skills até o plugin voltar.
- [~] Autonomia de permissões: repetir o `fewer-permission-prompts` depois de umas duas semanas de tarefas reais
  nas VMs. A primeira varredura (12 transcrições, quase só harness) não liberou nada: os comandos frequentes já
  passam, e `ssh` não entra em regra com curinga porque executa qualquer coisa na VM.
- [ ] Vault como cérebro (Decisões de 15/12/2026), em etapas, cada uma com ok:
  - [~] Esforço e diário: construído em 15/12 (script `diario`, regra no `CLAUDE.md` e no pocock, hooks de lembrete, `relatorio.py`, agente `relator`, skill reescrita). Provado ao vivo: lembretes de início e pós-commit chegaram à sessão; outra sessão escreveu no próprio bloco do diário. Teste com 14/12 (agente geral seguindo o `relator.md`): bullets de 165702 e do harness bateram com o registro manual do Igor; sem tempo nelas, porque 14/12 é anterior ao hook (`HH:MM (a informar)`). Falta: (a) rodar o `relator` de verdade pela `/esforco-do-dia` (ele já aparece entre os agentes da sessão nova; o hook de tempo gravando sozinho e o lembrete de início chegando foram confirmados em 15/12 16:10; falta ver o lembrete pós-commit nessa sessão); (b) um dia inteiro com hook e notas, comparando com o registro manual; (c) medir a adesão (blocos com nota) e só então decidir o hook `Stop`; (d) o intervalo de 60 min e o de 20 min dos lembretes são palpites; (e) dia de transição (hoje): sessão com hook só da tarde perde a manhã, porque `janelas.py` só usa transcrição para sessão sem nenhum evento do hook; (f) o `2026-12-14.md` antigo (saída do teste, formato anterior) foi apagado a pedido do Igor; o status de 14/12 é `2026-12-14-status.md`, sem commit.
  - [ ] Fechar a pendência da promoção de fatos (vira a caixa de entrada `00-Inbox` e as notas de módulo em `20-Areas`). O remoto fica adiado, com lembrete e estratégia no `README.md` do vault.
- Adiado: hook `Stop` que impede encerrar sem atualizar o estado do item ativo; só se o registro falhar no uso real.

## Pendências

Questões abertas que não são passos do roteiro. Item resolvido ou descartado sai da lista: o git guarda o
histórico, e a decisão que importar vai para Decisões.

| Pendência | Onde | Situação |
|---|---|---|
| Analisar por que o `/esforco-do-dia` vai ao Azure DevOps (passo 2 da skill: `wit_work_item` `get_batch` para o título oficial de cada card) se o diário local do vault já traz as anotações do dia e o título que a `/task` gravou no bloco. Perguntas: o título do bloco basta? o Azure serve só para conferir o título? vale tirar o passo e deixar a consulta opcional? Origem: primeiro `/esforco-do-dia` real, 15/12/2026 | `skills/esforco-do-dia/SKILL.md` | aberta, só análise (nada alterado) |
| Conferir se o `admNcall bd` (CLAUDE.md do nexus) e a sequência manual do `diffBD.php` (ambiente) são o mesmo fluxo | `ambientes/selbetti-desenvolvimento.md` | aberta |
| Decidir se o harness terá o MCP do Playwright para teste em tela. O Igor já usa a extensão Claude in Chrome; falta comparar as duas para teste em tela (16/12: deixada em aberto de propósito) | `settings.json` | aberta |
| Automatizar a troca de ticket no fluxo `pocock`: o `/clear` muda o `session_id` e apaga `/task` e `fluxo@pocock`, então o Igor redigita quatro comandos por ticket. Caminhos: (1) um subagente por ticket, em sequência, dentro de uma sessão só, que mantém tarefa e fluxo (a confirmar que os hooks dos subagentes usam o `session_id` do pai); (2) hook que restaura o fluxo no `SessionStart` (`source=clear`), que não resolve o `/task` porque o gate da tarefa é do plugin da organização, não inspecionável aqui. Efeito colateral: cada `/clear` abre outro bloco do mesmo card no diário (em 16/12, três blocos da 165702, com comentários de `/task` diferentes) e outra sessão no hook de tempo; o `/esforco-do-dia` agrupa por card, mas o diário e o tempo ficam fragmentados. Origem: sessão da 165702, 16/12/2026 | `fluxos/pocock/fluxo.md`, `hooks/` | decidido em 16/12/2026: um subagente por ticket, sessão pai com a lógica (registrado no `fluxo.md`); sonda confirmou que o gate reconhece o subagente; a skill `implement` não é invocável por subagente (`disable-model-invocation`); criada a cópia pessoal `implement-pocock` sem a trava (16/12), reivindicada pelo `manifesto.json` do pocock, e o subagente usa ela; `hooks/conferir-implement-pocock.sh` (chamado pelo `estado-inicio.sh`) avisa quando o `SKILL.md` do plugin mudar; diário por passo de ticket também decidido (a confirmar que o `diario.py` do subagente cai no bloco do pai) |
| Lembrete: o vault não tem backup (sem remoto, decisão de 15/12/2026). Reavaliar quando o cérebro tiver conteúdo que não se refaz; a estratégia do `Trabalho/` está no `README.md` do vault | `~/vault/README.md` | aberta, adiada por decisão |
| Promoção de fatos ao fim da tarefa: o que uma tarefa descobre e vale além dela (ambiente, projeto) não tem passo que leve ao vault. O passo é do fluxo (no `pocock`, a `/retro` propõe mudanças no ambiente). Sobra concreta da 165702: levar a `~/vault/Trabalho/20-Areas/nexus/visao-geral.md` os fatos dos bancos da VM nexus (`ncall` do dev, `ncall_teste` do Laravel, escolha do banco pelo `res_pgsql.conf` da `BASECONFS`, suítes de integração gravando no banco principal), hoje só no dossiê `tarefa@165702` e em `10-Tarefas/pendencias.md`. Revisada em 14/12/2026 (antes falava do dossiê da `sdd`) | fluxo da sessão, `~/vault/Trabalho/20-Areas/nexus/` | aberta; a proteção no `testador` foi feita em 14/12/2026 |
| Analisar e propor uma regra para o agente escolher sozinho o modelo e o effort de cada ticket no `/implement` do fluxo `pocock`, com critério escrito (banco, concorrência ou regra central levam ao Opus; molde com critério fechado, tela e texto levam ao Sonnet), justificativa de uma linha no despacho e veto do Igor. Hoje o effort do subagente só pode ser definido por instrução explícita, nunca por julgamento do agente. Falta medir se o `high` muda o resultado. Origem: tarefa 168914, 21/12/2026; enquanto isso, lá vale Sonnet em `high` e Opus no padrão | `fluxos/pocock/fluxo.md` | aberta, só análise |
| Separar `~/vault/Trabalho/50-Diario/` em duas subpastas: uma para o diário do dia (`AAAA-MM-DD.md`, gravado pelo `diario.py` ao longo do dia) e outra para os status reports (`AAAA-MM-DD-status.md`, gravados pelo `relator`). Hoje os dois ficam misturados na mesma pasta. Ao mexer: ajustar os caminhos no `diario.py`, no `relatorio.py`, na skill `esforco-do-dia` e no agente `relator`, e decidir se os arquivos já existentes são movidos. Origem: fim do dia da tarefa 168914, 17/12/2026 | `skills/esforco-do-dia/`, `agents/relator.md`, `~/vault/Trabalho/50-Diario/` | aberta, só registrada |
| Padrão global para dúvidas de produto: registro das dúvidas que surgem durante uma tarefa (por card) e modelo de como montar e enviar a mensagem ao PO no card do Azure DevOps. Vale para qualquer fluxo. Relacionado à `comentario-card` (purgada em 14/12). Até decidir, a lista provisória da 168914 fica em `~/vault/Trabalho/10-Tarefas/nexus/tarefa@168914/duvidas-po.md`. Origem: tarefa 168914 (fluxo pocock), 14/12/2026 | `CLAUDE.md` ou skill global | aberta |
