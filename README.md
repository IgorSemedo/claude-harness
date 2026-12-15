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
| `commands/` | comandos de barra |

Fica **fora** do git: estado da ferramenta (`projects/`, `sessions/`, `cache/`,
histórico, credenciais). Detalhes de projetos da empresa ficam no vault (`~/vault/projetos/`), não aqui.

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

- O plano fica nos Próximos passos, cada passo com status: `[ ]` pendente, `[~]` em andamento, `[x]` feito, com o
  commit.
- Um passo por turno quando altera configuração; investigação só de leitura pode ir num turno só. "Seguir" na
  parada aprova o passo seguinte.
- Commit sem pedir ao fim de cada passo, só com os arquivos dele; antes de uma mudança grande, uma tag para o
  rollback.

## Instalar em outra máquina

Não substitua a pasta `~/.claude` de lá, porque ela tem o estado daquela instalação.
Clone em uma pasta temporária e mova a `.git` e os arquivos do harness para dentro de `~/.claude`.

## Decisões

Decisão tomada em conversa só vale para a próxima sessão se estiver aqui. Mudar uma delas exige o meu ok.

| Data | Decisão | Porquê |
|---|---|---|
| 12/12/2026 | `~/projetos` fica só com as montagens SSHFS e o link `~/projetos/CLAUDE.md`. O que sair de lá vai para o vault (`~/vault`) ou para o harness (`~/.claude`); não criar pasta ou raiz nova para isso | evitar um terceiro lugar genérico, como foram o `~/.claude-config` e o `~/projetos/claude`. Critério: README do vault, seção "O que vem para cá e o que não vem". O link é exceção porque carrega as regras de ambiente |
| 13/12/2026 | Os dossiês de `~/projetos/claude/tasks` vão para o vault | o critério harness × vault não cobria trabalho em andamento; decidido pelo vault |
| 13/12/2026 | `~/projetos/claude/referencias` é avaliada arquivo por arquivo, como foi feito com o `MAPA.md` | cada arquivo tem destino diferente (vault, harness ou descarte) |
| 13/12/2026 | "tarefa" no lugar de "task" em nomes, pastas e textos novos (`~/vault/tarefas/`, `tarefa@<id>`). `tarefa@<id>` na mensagem é o gatilho que ativa uma tarefa de desenvolvimento na sessão, e `harness@` ativa o harness | é como eu me refiro às tarefas; um gatilho explícito evita falso positivo (número solto, ou a palavra harness falando de outro projeto). Caminhos antigos que ainda existem (`~/projetos/claude/tasks`, `task@` nos dossiês e no histórico do git) só mudam quando forem movidos |
| 13/12/2026 | Continuidade entre sessões por arquivo de estado e hooks, sem depender de memória da sessão nem de eu lembrar de pedir | uma sessão nova divergiu do plano (propôs `~/trabalho`) porque a decisão existia só no chat |
| 13/12/2026 | Duas camadas, nenhuma dependente de gatilho ou de pedido. Comportamento (como trabalho e respondo) e regras de continuidade (identificar o trabalho, ler o estado, registrar decisões no mesmo turno, avisar divergência, anotar melhoria do harness sem trocar de foco) ficam no `CLAUDE.md` global. Hooks garantem o estado no contexto no início e depois do compact. `tarefa@<id>` e `harness@` são só atalhos. O `Stop` fica adiado até o registro falhar no uso real | as regras de trabalho estavam neste README e só entravam com `harness@`, então sessões de tarefa ficavam sem elas; um único item ativo misturava foco da sessão com anotação de passagem |
| 13/12/2026 | Todo trabalho anda passo a passo com rastreio: o `estado.md` ganha a seção Plano, com cada passo e o status (pendente, em andamento, feito) atualizado a cada passo. No harness, o papel é dos Próximos passos deste README | saber a qualquer momento o que falta, o que está em andamento e o que já foi feito, sem depender da conversa |
| 13/12/2026 | `~/vault/tarefas/` (estado e pendências) recebe commit sem pedir, com mensagem `<tarefa@id>: <o que mudou>`. O resto do vault e o harness continuam com o meu ok. Substituída em 14/12/2026 pela decisão de commit sem pedir | o estado é atualizado a cada passo; pedir ok a cada vez seria atrito, e é um registro local, sem remoto, que se desfaz sem custo |
| 13/12/2026 | Modelos e subagentes: Opus na sessão para desenho e decisões; Sonnet para executar passos mecânicos de plano aprovado (o agente sugere a troca quando a fase muda); subagentes com modelo fixo: `Explore` (Sonnet com esforço medium, substitui o embutido; Haiku com low descartado porque em legado a lógica fica em caminhos indiretos e um chamador esquecido custa caro), `testador` (Haiku), `revisor` (Sonnet, Opus em banco, dinheiro ou segurança); `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` como rede de proteção; medir o consumo antes e depois | sem configuração, subagentes herdam o Opus e o Explore embutido usa o alias `opus`; a documentação oficial recomenda modelos mais baratos para busca e tarefas delimitadas |
| 13/12/2026 | A skill `sdd` será refeita para o harness novo, aproveitando o aprendizado da antiga e ideias da comunidade, em vez de adotar outra metodologia pronta. O redesenho vem antes da mudança dos dossiês | os dossiês dependem do formato que a `sdd` definir; mover antes faria mudar o formato duas vezes. A antiga tem regras nascidas de erros reais, mas não conhece o `estado.md` nem os subagentes |
| 13/12/2026 | Antes de compactar, gravar no estado tudo que só existe na conversa e só então sugerir o `/compact` com texto de foco (fonte da verdade, próximo passo, regras de trabalho, o que não pode se perder). Regra na seção Continuidade do novo `CLAUDE.md`; a análise final avalia se um hook (`PreCompact`) pode reforçar | o compact resume a conversa sem controle sobre o que sobra; o que está em arquivo não depende dele |
| 13/12/2026 | Hook `PreCompact` imprime o foco do resumo do compact (fonte da verdade, regras de trabalho, próximo passo), sem bloquear | o stdout do `PreCompact` vira instrução do resumo, então o auto-compact deixa de rodar sem foco; bloquear o automático estouraria o contexto |
| 13/12/2026 | `git commit` sai do `permissions.ask`; o hook `hooks/commit-ok.sh` (`PreToolUse`) devolve "ask" para todo commit, menos `git -C ~/vault commit -m "<msg>"` com o stage inteiro em `tarefas/`, liberado por regras `allow` estreitas | a documentação diz que regras deny e ask valem seja qual for o retorno do hook, então o `ask` anulava a exceção do vault; o "ask" do hook leva ao pedido de aprovação também no modo automático. Risco aceito: falha do hook deixa commit fora do vault sem pedido. Substituída em 14/12/2026: hook removido, ver a decisão de commit sem pedir |
| 13/12/2026 | Tamanho do `CLAUDE.md` global segue a documentação oficial: abaixo de 200 linhas. A meta anterior de ~120 deixa de valer | a documentação diz que arquivo maior gasta contexto e reduz a aderência, e põe o limite em 200; chegar a 120 exigiria cortar a Postura, que é regra de correção repetida |
| 13/12/2026 | Direção do harness: reduzir aos poucos as paradas passo a passo e trabalhar cada vez mais em loop, com skills e subagentes. Hoje vale "commitar e seguir"; cada redução de parada é uma decisão nova, tomada com evidência do uso real | quero autonomia sem precisar monitorar o tempo todo; a confiança para tirar uma parada vem de medir quanto o revisor e os testes pegam sozinhos |
| 13/12/2026 | Na mudança dos dossiês para o vault, só a tarefa ativa (165702) é convertida para o formato da nova `sdd`; as encerradas (167250, 167307) mantêm os arquivos antigos e ganham um `estado.md` mínimo (objetivo, entregue, o que sobra) | converter as 6.763 linhas do formato antigo custa tokens e não serve a trabalho futuro; o estado mínimo basta para a lista do `SessionStart` e para retomar o que sobra |
| 13/12/2026 | Dossiês copiados para o vault sem o histórico do repositório `~/projetos/claude/tasks` (532 commits); a origem fica como backup até a 165702 terminar | o histórico cobre todas as tarefas desde o início do git e não tem mais valor; o backup cobre a única tarefa aberta enquanto ela roda |
| 13/12/2026 | Um git só para as tarefas, o do vault; nada de `.git` por dossiê | repositório dentro do vault vira repositório embutido (o vault deixa de versionar o conteúdo) ou obriga a ignorar `tarefas/`, deixando o `pendencias.md` sem git; o `commit-ok.sh` precisaria liberar commit em qualquer pasta de tarefa; o histórico de uma tarefa sai com `git log -- tarefas/<projeto>/tarefa@<id>` |
| 13/12/2026 | Estado de tarefa só entra quando eu digo em que tarefa vamos trabalhar (pedido ou `tarefa@<id>`), nunca sozinho pela branch ou pelo diretório. No início da sessão, só a lista das tarefas abertas ou não iniciadas, com o mínimo de contexto. O compact continua recarregando a tarefa já ativa. Descartado: varrer as branches de todos os repositórios montados | carregar sozinho gasta contexto e tokens sem eu ter pedido (estado da 165702 com 6,3 KB, mais o turno de briefing que ele dispara); a lista custa cerca de 0,5 KB |
| 14/12/2026 | Commit sem pedir em qualquer repositório e branch, depois dos testes, ao fim de cada passo ou mudança pedida, com stage só dos arquivos do passo. Sai o hook `commit-ok.sh`; `git add` e `git commit` entram no `allow`. A parada por passo continua; "commitar e seguir" vira "seguir". Push continua meu (`ask`, force-push em `deny`). Descartado: manter a pergunta só em main/master dos repositórios do time | confirmar cada commit era atrito duplo (ok no chat e pedido do hook); commit local se desfaz com `reset --soft` e a revisão acontece antes do push. Ressalva registrada: sem a pergunta, nada impede commit na main/master de repositório do time se a branch da tarefa não for criada |
| 14/12/2026 | Forma do código segue o vizinho (pasta, quantas classes e de que tamanho, arrays ou objetos); a boa prática vale dentro desse molde; sair dele só com o meu ok no plano, com o custo dito. O plano compara o tamanho previsto com os PRs do time no mesmo repositório. Descartado: adotar a skill ponytail | PRs do nexus (8 meses): time com mediana de 2 arquivos e 23 linhas, 90% abaixo de 9 arquivos e 544 linhas; 167250 com 137 arquivos e 20,7 mil linhas, 165702 com 80 e 12,2 mil. A causa é regra nossa (convenção perdia para a prática), então a correção é nossa; a ponytail entraria em conflito com a `padroes-de-codigo`, não limita arquivo novo e traz hooks e scripts de terceiro. Quanto teste escrever fica para decisão separada |
| 14/12/2026 | Teste primeiro continua, proporcional ao risco: automatizado para regra com ramo ou cálculo, dinheiro, permissão, segurança e banco; tela, texto e ligação entre camadas no roteiro manual. Por item do Pronto quando, o caso do exemplo; borda, erro e permissão só quando o item declara o risco. Caracterização só do código que o passo move ou reescreve. Estrutura de teste do vizinho; suíte, bootstrap ou trait novos pedem ok. O plano compara a razão teste/produção com a do time | no nexus, os PRs do time com teste têm razão de 0,1 a 0,8; 167250 ficou em 1,2 e 165702 em 2,2, e o repositório não tem CI. O volume vinha das regras: quatro casos por item, caracterização da área tocada inteira e estrutura de teste própria |
| 14/12/2026 | Desacoplar o fluxo de trabalho do harness: as regras do fluxo pessoal (estado de tarefa no vault, Ritmo, sessão principal sem delegar, referências à `sdd`) saem do `CLAUDE.md` para `fluxos/pessoal.md`, importado por `@fluxos/ativo.md`, um link que aponta para o fluxo ligado. Ambiente, postura, código, git e continuidade do harness ficam no `CLAUDE.md`. Um script troca o fluxo (link, `Skill(sdd)` e plugin da organização). Ressalva registrada: eu recomendava testar o Fluxo SDD (dispatcher) num perfil separado (`CLAUDE_CONFIG_DIR`); a troca por link vale para todas as sessões ao mesmo tempo, inclusive as de harness | quero poder testar outros fluxos, como o da organização, sem desmontar o harness de ambiente. O import mantém as regras carregadas em toda sessão, então o motivo da decisão de 13/12 (regras fora do `CLAUDE.md` não entravam nas sessões de tarefa) continua atendido |
| 14/12/2026 | Princípio da modularidade dos fluxos: o `CLAUDE.md` guarda só regras gerais e de segurança (comunicação, postura, proibições, push e autoria dos commits meus); todo o processo (ritmo, plano, testes, granularidade de commit, agentes, estado) é do fluxo escolhido, que pode ser a `sdd`, um pacote pronto (Superpowers, Spec Kit) ou o Fluxo SDD da organização. Em processo, o fluxo manda; o `CLAUDE.md` só veta o que fere um invariante. Revê a decisão de 14/12 que deixou código e git no `CLAUDE.md` e amplia a de 13/12 sobre refazer a `sdd`: ela continua, como um dos fluxos. Desenho do mecanismo ainda em discussão | regras de processo no `CLAUDE.md` passam por cima do fluxo do pacote, e skills de fluxos diferentes ligadas juntas disputam o mesmo momento; quero adotar processos prontos sem desmontar o harness |
| 14/12/2026 | Sai a seção Fechamento do turno do `CLAUDE.md` (seis seções fixas), sem formato substituto; o Igor volta ao assunto quando achar um formato que queira. Referências ajustadas no `CLAUDE.md` (pendência e hash citados "na resposta") e no foco do `PreCompact` | a caixa de próximo passo do app já mostra resumo e pergunta, e o formato repetia os dois; não há padrão da comunidade para isso, só princípios gerais |
| 14/12/2026 | Commit sem pedir, teste primeiro, `revisor` por passo e plano com ok acima de 3 arquivos passam a ser regras do fluxo pessoal, não do `CLAUDE.md`. Revê, no alcance, a decisão de 14/12 de commit sem pedir em qualquer repositório: vale onde o fluxo da sessão disser. Escolher o fluxo com `fluxo@` aprova o despacho dos subagentes que ele prevê, inclusive de plugin de terceiros | aplicação do princípio da modularidade (inventário do T2): pacote de fluxo pronto traz a própria cadência, e regra de processo no `CLAUDE.md` passaria por cima dela |
| 14/12/2026 | Na `sdd`, teste e revisão proporcionais ao risco: teste só em item com regra de ramo, cálculo, dinheiro, permissão, segurança ou banco, escrito na sessão principal; `revisor` no passo de risco e na branch inteira antes do PR; suíte completa só no fim. Sai o subagente `escritor-testes` | custo medido de uma revisão (cerca de 732 mil tokens) multiplicado por todo passo, suítes do nexus acima de 20 min, e percepção do Igor de processo lento e caro; a independência do teste fica coberta pela ordem (vermelho antes do código) e pelo `revisor` nos passos de risco |
| 14/12/2026 | Purga do fluxo de trabalho: sai a `sdd` e tudo que serve só a ela (fluxo pessoal, `tarefa@`, lista de tarefas no início, permissões do vault de tarefas); fica só o harness de ambiente, e um fluxo novo começa do zero. Substitui a decisão de 13/12 de refazer a `sdd` e encerra o T5 e o T6 da reavaliação. Os dados em `~/vault/tarefas/` ficam como histórico | a `sdd` nunca rodou numa tarefa real e o fluxo antigo gerou PRs fora do padrão do time; o Igor prefere desenhar o fluxo novo sem herdar as regras dele |
| 14/12/2026 | Harness como instalação nova que conhece a máquina: saem também o agente `revisor` e as skills `comentario-card` e `mapear-projeto`; a `padroes-de-codigo` fica desativada (`SKILL.md` renomeado para `SKILL.md.desativada`) até o Igor refazê-la. Na base ficam o `CLAUDE.md`, as regras de ambiente, `Explore`, `testador`, hooks de segurança, `harness@` e o mecanismo `fluxo@`. Recuperação pela tag `antes-da-purga` | o Igor quer começar o fluxo de trabalho do zero, testando pacotes da comunidade e fluxos próprios com rollback, sem peças antigas disputando com eles. Ressalva registrada: a recomendação era manter `revisor` e `comentario-card` com ajustes, e as regras de tamanho e molde continuam no `CLAUDE.md` |
| 15/12/2026 | `notas/` extinta: conhecimento de projeto fica só no vault (`~/vault/projetos/<repo>/`), e o `CLAUDE.md` manda lê-lo em repositório sem harness | a pasta tinha um arquivo, de um repositório que tem harness próprio (nunca lido pela regra), e o dono dela (`mapear-projeto`) saiu na purga; manter criaria terceira raiz de conhecimento de projeto, vetada pela decisão de 12/12 |
| 15/12/2026 | Sem script nem token no host para git nas VMs: `~/projetos/ferramentas/git-vm` e o arquivo do PAT saem; a primeira operação com o remoto no dia é o `git fetch` que o Igor roda num terminal, e o cache de 10 h da VM serve ao ssh do Claude depois. Regra registrada em `ambientes/selbetti-desenvolvimento.md` (`410b112`) | o script só existia para o Claude autenticar sem o cache; o cache já cobre o uso (conferido com `git ls-remote` por ssh na nexus), e o token em texto puro no host ia contra a regra de não centralizar credenciais. Ressalva: monitoria não conferida (VM sem rota) |

## Continuidade entre sessões

Vale para o harness e para as tarefas de desenvolvimento. A fonte da verdade é um arquivo de estado por item
de trabalho; a conversa e o resumo do compact não são.

| Item | Arquivo de estado |
|---|---|
| harness | este README (seções Decisões, Onde parou, Próximos passos e Pendências) |
| tarefa de desenvolvimento | onde o fluxo da sessão define; no `pocock`, `~/vault/tarefas/<repo>/tarefa@<card>/estado.md` |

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
| Regras gerais e de segurança | `CLAUDE.md` (138 linhas) | postura, comunicação, continuidade, código, git, proibições; o processo é do fluxo da sessão |
| Proteção de comandos | `hooks/guard-bash.sh` | bloqueia force-push em qualquer forma, leitura de `.env` e do token do Azure DevOps (inclusive via ssh), a suíte `testes/phpunit.xml` da nexus e a fila `default`, o cron e o worker da monitoria; devolve "ask" para todo push |
| Permissões | `settings.json` | `deny` de segredos e force-push, `ask` de push, instalação e `sudo`, `allow` de git de leitura, `add`, `commit` e phpunit da monitoria; atribuição de commit e PR vazia; modelo Opus |
| Avisos de escrita | `hooks/format.sh`, `hooks/travessao.sh` | formata só onde o projeto já formata; avisa travessão gravado por Write ou Edit |
| Escolha de fluxo | `hooks/estado-prompt.sh`, `fluxo-lib.sh`, `fluxo-skill.sh`, `fluxos/` | `fluxo@<nome>` fixa um fluxo por sessão e injeta o `fluxo.md`; skill de outro fluxo é negada; fluxos: `pocock` (plugin `mattpocock-skills`) e `org` (manifesto vazio, esperando o plugin da organização) |
| Continuidade | `hooks/estado-prompt.sh`, `estado-inicio.sh`, `estado-compact.sh` | `harness@` carrega este README; o início lembra `fluxo@` e `harness@`; o compact reinjeta o fluxo e o README e imprime o foco do resumo |
| Subagentes | `agents/Explore.md`, `agents/testador.md` | `Explore`: busca com `rg` e `grep` via ssh na VM (Sonnet, medium); `testador`: roda testes na VM e devolve contagem e falhas (Haiku) |
| Regras do ambiente selbetti | `ambientes/selbetti-desenvolvimento.md` | carregadas pelo link `~/projetos/CLAUDE.md` ao ler arquivos sob `~/projetos`: VMs, git via ssh e cache de credencial, proibições de deploy e banco |
| Vault | `~/vault` (git local, sem remoto) | infraestrutura (`ambientes/`), visão dos projetos (`projetos/`), estado das tarefas e pendências (`tarefas/`); aberto no Obsidian |
| Skills comuns | `skills/esforco-do-dia`, `skills/padroes-de-codigo` | `esforco-do-dia` monta o texto do Time Log a partir dos commits e do vault; `padroes-de-codigo` está desativada (`SKILL.md.desativada`) até o Igor refazê-la |
| Notificação | `settings.json` | `notify-send` quando o Claude precisa de atenção |

## Onde parou

Atualizado em 14/12/2026. Para retomar: diga `harness@` e peça o briefing.

- O que o harness já tem está na seção O que existe.
- Fluxos: `org` (manifesto vazio, esperando o plugin da organização) e `pocock` (plugin `mattpocock-skills` 1.3.2,
  instalado pelo marketplace do autor). Ver Próximos passos, "Primeiro fluxo da comunidade".
- Teste do `pocock` na tarefa 168914 feito até a entrevista (`/grill-with-docs`); estado da tarefa em
  `~/vault/tarefas/nexus/tarefa@168914/estado.md`, parada antes do `/to-spec`. O `fluxo.md` já recebeu as
  correções do teste. A cópia 1.2.3 do plugin instalada pelo app deve ter sido removida pelo Igor (conferir).
- Obsidian 1.15.1 instalado para ler `~/.claude` e `~/vault`.
- Próximo passo: avaliar o resultado do teste do `pocock` (seguir até `/to-spec` e `/to-tickets` na 168914, ou
  fixar agente e modelo da `code-review` antes do `/implement`) e decidir se ele vira o fluxo padrão ou se testa o
  Superpowers em seguida. Pendências abertas: 7 mais uma parcial, na seção Pendências.
- Esperando decisão: nada.

## Próximos passos

- [x] `CLAUDE.md` global
- [x] `settings.json`: permissões e hooks (guard-bash, format, notificação)
- [x] skill `mapear-projeto`: descartada na purga de 14/12/2026 (guardada no git em `121fd9f`, tag `antes-da-purga`)
- [x] subagente `revisor` (ver Continuidade entre sessões, migração dos subagentes)
- [x] Camada de ambiente: `ambientes/selbetti-desenvolvimento.md`, carregado pelo link `~/projetos/CLAUDE.md`
  quando o Claude lê arquivos sob `~/projetos` (vale também em sessão aberta no `~`). O hook `SessionStart`
  foi removido porque só funcionava com a sessão aberta dentro de `~/projetos`. `MAPA.md` removido.
- [x] Vault de docs criado em `~/vault` (git local, sem remoto): infraestrutura e visão geral dos projetos
- [~] Continuidade entre sessões (Decisões de 13/12):
  - [x] Registrar decisões e o formato do `estado.md` (`2d5244a`)
  - [x] Hook `UserPromptSubmit` com `tarefa@<id>` e `harness@` (`13169a8`, `a4f62a7`)
  - [x] Commit da correção do `estado-prompt.sh` (ids de exemplo, item ativo) (`d7e8efa`)
  - [x] Novo `CLAUDE.md` global, seção por seção, em `CLAUDE.md.rascunho` (fora do git):
    1 Postura [x], 2 Comunicação [x], 3 Continuidade [x], 4 Ritmo [x], 5 Postura técnica [x], 6 Código [x],
    7 Git [x], 8 Agentes [x], 9 Proibições [x]
  - [x] Plano de agentes, subagentes e modelos, pesquisado e aprovado (Decisões de 13/12)
  - [x] Seção 8 do rascunho [x] e migração dos subagentes, um por turno: `Explore` [x] (testado na tarefa 165702), `testador` [x] (941 testes na monitoria), `revisor` [x] (commit ae262fd5d8 da 165702, em Opus)
  - [x] Levar para `ambientes/selbetti-desenvolvimento.md` a regra de performance (banco da VM não mede volume)
    e o squash no PR pelo Azure DevOps, que são do ambiente e do time, não regras gerais
  - [x] Análise final do rascunho (documentação oficial de memória, boas práticas, hooks e skills; HumanLayer;
    blog de steering da Anthropic). Mudanças propostas, aprovadas uma a uma:
    - [x] Hook `PreCompact` (`hooks/estado-compact.sh`): imprime o foco do resumo (fonte da verdade = estado do
      item ativo, regras de trabalho, próximo passo), inclusive no auto-compact; não bloqueia. Também apaga as
      marcas `carregado-*` para o estado poder entrar de novo. A regra "Antes de compactar" do rascunho encolhe
      para "grave tudo no estado antes". Aprovada em 13/12; criado, testado com runtime falso e registrado no
      `settings.json`; conferido num compact real em 13/12 (foco impresso; o `SessionStart` com origem compact recarregou este README)
    - [x] Segredos: deny `Read(**/.env)`, `Read(**/.env.*)`, `Read(~/.config/azure-devops/**)` e `guard-bash`
      bloqueando leitura de `.env` (inclusive via ssh, `source` e `<`) e qualquer comando no diretório do token
      do Azure DevOps; `.env.example/.dist/.sample` passam no Bash. Aprovada em 13/12; 40 casos do guard ok e
      bloqueio conferido ao vivo (Read de um `.env` falso fora da pasta de abertura e `ssh nexus 'cat .../.env'`)
    - [x] Commit no vault: `git commit` em `permissions.ask` anula a exceção de `~/vault/tarefas/`. Aprovada em
      13/12 com o desenho de Decisões (hook `commit-ok.sh` pergunta, `ask` sai). 14 casos ok no scratchpad;
      ao vivo, `git commit --dry-run` no harness gerou o pedido de aprovação. A exceção do vault só é conferida
      no primeiro commit real de estado: conferida em 13/12 (vault `1438ff9`)
    - [x] Rastreabilidade, roteiro de teste manual e "teste primeiro" saem do rascunho para a nova `sdd`, com uma
      linha apontando para ela. Aprovada em 13/12; a mudança é feita dentro do passo do redesenho da `sdd`, para
      as regras não ficarem sem lugar enquanto a skill não existe. Feito: roteiro e rastreabilidade em
      `skills/sdd/referencias/execucao.md`; "teste primeiro" ficou em uma linha no `CLAUDE.md` (vale na trilha direto),
      com o caminho da referência
    - [x] Cortes: cabeçalho do rascunho, "pode editar e git add", "não chute comandos", atribuição citando que o
      `settings.json` já zera `attribution`. Aprovada e feita em 13/12 (rascunho de 180 para 174 linhas)
    - [x] Meta de tamanho: a da documentação oficial, abaixo de 200 linhas (no lugar das ~120 combinadas antes),
      mantendo a Postura. Decidida em 13/12 (ver Decisões)
    - [x] Hook `PostToolUse` avisando travessão gravado por Write/Edit (`hooks/travessao.sh`, olha só o texto
      que a edição gravou). Aprovada em 13/12; 6 casos ok no scratchpad; ao vivo, um Write com travessão
      devolveu o aviso com arquivo e linha
    - [~] Autonomia: rodar `fewer-permission-prompts` para liberar leituras repetidas; modo "executar plano
      aprovado" avaliado no redesenho da `sdd`. Aprovada em 13/12. Primeira varredura (12 transcrições, quase
      só trabalho no harness): nenhum item entrou. Os comandos frequentes já são liberados pelo Claude Code
      (grep, head, sed, jq, git de leitura) ou não são só leitura (git add/commit, python3, rm, cp), e `ssh`
      não entra em regra com curinga porque executa qualquer coisa na VM. Repetir depois de umas duas semanas
      de tarefas reais nas VMs
    - [x] Instrução de briefing impressa pelo hook `SessionStart` ao carregar o estado. Aprovada em 13/12; feita
      no hook `SessionStart` (`40ba2b7`)
    - Descartados: `~/.claude/rules/` no lugar do link `~/projetos/CLAUDE.md` (base dos caminhos no nível de
      usuário não está clara; o link funciona) e `opusplan` (só age no plan mode, que não uso)
  - [x] Substituir o `CLAUDE.md` pelo rascunho (173 linhas; rascunho apagado)
  - [x] Enxugar este README: saíram Retomada e "Como trabalhamos" (estão no `CLAUDE.md` global) e o bloco de comandos do Fluxo de mudança
  - [x] Ajustar `estado-prompt.sh`: `harness@` carrega o README mas não toma o lugar de uma tarefa já ativa
    (a tarefa continua sendo o foco da sessão; ver Decisões, duas camadas). 4 casos ok com HOME falso
  - [x] Hook `SessionStart` (`hooks/estado-inicio.sh`): origem `compact` recarrega o estado do item ativo;
    `startup`/`clear` carregam a tarefa pela branch com id (lida do `.git/HEAD`, sem rodar git) ou listam até 8
    tarefas com `estado.md`; sempre uma linha lembrando os gatilhos (`tarefa@<id>`, `harness@`); `resume` não faz
    nada. Ao carregar um estado, imprime também a instrução de briefing (análise final, mudança aprovada em 13/12). Harness fica fora da lista de início. Testes com HOME falso antes de registrar.
    Escrito e testado no scratchpad (11 casos: resume, branch com e sem estado, subpasta, worktree, HEAD destacado,
    compact com tarefa, com harness e sem ativo, sem tarefas, entrada inválida). Instalado; ao vivo, sessão nova no `~` recebeu a linha dos atalhos e o `CLAUDE.md` novo.
    Branch com tarefa e compact conferidos ao vivo em 13/12. Substituído no mesmo dia: o início não carrega mais estado
    pela branch, só lista as tarefas abertas (ver Decisões e o item do `estado-inicio.sh` abaixo)
  - [x] Redesenho da skill `sdd`: pesquisar metodologias (Spec Kit, requisitos/desenho/tarefas, superpowers),
    comparar com a antiga (`~/.claude-config/skills/sdd`) e propor a nova, enxuta, com `spec.md` e `estado.md`,
    subagentes por fase e o aprendizado da antiga (teste de escopo, chamadores, sinais de desvio)
    e do teste do `revisor` (o objetivo passado a ele vem do `spec.md` ou do `estado.md`, nunca de paráfrase da sessão).
    Leva junto, do `CLAUDE.md`, Rastreabilidade, roteiro de teste manual e "teste primeiro" (análise final, mudança aprovada em 13/12).
    Pesquisa feita em 13/12 (Spec Kit, Kiro, superpowers, boas práticas da Anthropic, crítica de Martin Fowler; fontes de
    referência: Böckeler no site do Fowler, Thoughtworks Radar (SDD em Assess, nov/2025), blog do GitHub, InfoQ, EARS,
    Specification by Example, testes de caracterização de Feathers; e a antiga,
    `SKILL.md` e fases de enquadramento, entrega e execução). Proposta, aprovada ponto a ponto:
    - [x] Arquivos da tarefa: `pedido.md` (imutável), `spec.md`, `plano.md` (desenho de cada passo, nunca status) e
      `estado.md` (uma linha por passo com status e commit, nunca desenho), que substitui só o `andamento.md`; o registro
      datado vira o git do vault e o porquê fica em Decisões. Reabertura: `plano.md` reescrito no lugar, passo volta a
      `[ ]` ou ganha passo de correção, linha em Decisões, abordagem descartada em Não fazer. Aprovado em 13/12, depois de
      revisar a primeira versão (plano dentro do `estado.md` deixaria o arquivo injetado pelos hooks longo e caro)
    - [x] Trilhas mantidas (direto, investigação, correção, mudança); correção usa atual, esperado e a preservar. Em legado,
      o comportamento atual da área tocada vira teste de caracterização antes da mudança (Feathers). Na dúvida, a mais
      pesada; sobe com aviso, nunca desce. Aprovado em 13/12
    - [x] Paradas de 5 para 3 (enquadramento; entendimento e entrega; spec e plano), cada uma com subpassos e um ok curto
      em cada; depois, uma por passo. Parada 1 aprovada em 13/12: 1a entendimento do pedido (pedido.md, problema em até 3
      frases, trilha), 1b Pronto quando, 1c limite e perguntas da investigação ligadas aos itens. Formato do item do
      Pronto quando: nome curto; Dado/Quando/Então com exemplo e dados concretos; resultado observável, nunca solução;
      prova declarada (teste com nome ou roteiro manual); cobertura de caso principal, borda, erro e permissão quando
      couber; itens "a preservar" (viram caracterização no legado); versão do pedido na 1b e versão que vale na parada 2.
      Parada 2 aprovada em 13/12: 2a como funciona hoje (Explore por pergunta, fluxo caminho:linha confirmado ou suposto,
      chamadores classificados), 2b Pronto quando que vale (classificação com evidência e tabela pedido x versão que vale),
      2c tamanho da entrega: estimativa só informativa ao lado do prazo do card; o prazo nunca molda escopo, qualidade,
      testes ou desenho; passou do prazo, informar a diferença e parar; corte só por decisão minha, com teste de escopo e
      registro em Decisões. Parada 3 aprovada em 13/12: 3a como deve funcionar (regras "quando X, o sistema Y" com caso
      concreto, decisões no `estado.md`, plano só com "Em aberto" vazio), 3b plano (por passo: o que muda e onde, item do
      Pronto quando, teste e por que falha antes, desenho; no legado, caracterização primeiro; refatoração declarada e
      separada), 3c preparação (Plano do `estado.md` com todos `[ ]`, branch com o id da tarefa para o `SessionStart`,
      sessão nova recomendada). Desenhos Mermaid em 2a (hoje), 3a (proposto, com o que muda destacado) e 3b (arquitetura
      da solução e sequência), só quando o fluxo passa por 3 ou mais componentes, cruza repositórios ou tem decisão.
      Execução de cada passo, sem checkpoint humano no meio: subagente `escritor-testes` (Sonnet, medium; Read, Grep,
      Glob, Edit, Write, Bash; escreve só arquivo de teste) recebe só o item literal do Pronto quando, o lugar e a
      convenção de testes, nunca o plano de implementação; devolve nome, motivo da falha e valor esperado. A sessão
      principal confere (falha pelo comportamento, esperado literal do exemplo; devolve uma vez se não), implementa sem
      mexer no teste, verifica e chama o `revisor`, que confere se o teste mudou depois do vermelho e se falharia com
      implementação errada. Uma parada por passo. Motivo: Fowler documenta teste tautológico e vermelho pulado; o teste
      nascido da spec, sem ver a solução, evita isso sem me pôr no meio do passo. Medir o consumo nas primeiras tarefas
    - [x] Regra de negócio escrita como "quando X, o sistema Y", com caso concreto, e o teste nomeado pela regra (rastreio
      card, regra, teste). Spec mínima, em comportamento, sem stack. Cada passo do Plano cita o item do "Pronto quando"
      que atende, pelo nome curto. Na parada do passo, o teste vermelho aparece com o motivo da falha (teste escrito pelo
      agente pode ser tautológico ou pular o vermelho). Aprovado em 13/12, absorvido pelo Pronto quando, pelo 3a, pelo 3b
      e pelo `escritor-testes`; resta a regra "o nome do teste diz a regra que protege", que vai no prompt do `escritor-testes`
    - [x] Subagentes por fase: sessão principal (Opus) no enquadramento, spec, plano e decisões; `Explore` (Sonnet) uma
      chamada por pergunta da 1c, via ssh na VM; `escritor-testes` (Sonnet) no teste de cada passo; implementação na
      sessão principal com sugestão de `/model sonnet` na execução; `testador` (Haiku) na verificação; `revisor` (Sonnet,
      Opus em banco, dinheiro ou segurança) em cada passo, com o objetivo copiado do `spec.md`, só correção, conferindo
      também o teste. Todos sem pedir confirmação, por ser skill do harness. Aprovado em 13/12
    - [x] Aprendizado da antiga mantido: teste de escopo, chamadores do ponto alterado, sinais de desvio, como apresentar
      parada, reabertura, verificação só no diff. Sai: prompt de sessão nova, hook de `/task`, migração de formato antigo,
      `MAPA.md`, status report do Notion, dependência das skills do superpowers. Aprovado em 13/12 (TDD passa ao `escritor-testes`; verificação dentro da skill)
    - [x] Autonomia na execução: resposta "commitar e seguir" aprova o commit e o início do passo seguinte no mesmo turno.
      Aprovado em 13/12, com a linha no Ritmo do `CLAUDE.md`
    - [x] Commit sem pedir (Decisões de 14/12): hook `commit-ok.sh` removido, `git add` e `git commit` no `allow`,
      `CLAUDE.md` (Ritmo e Git) e parada do passo na `sdd` (`referencias/execucao.md`) ajustados
    - [x] Desvio entre spec e código: mudança de comportamento atualiza a `spec.md` antes do código; refatoração estrutural
      vai primeiro no código e sincroniza a spec no mesmo commit (Fowler, SPDD). Divergência achada: vale o código, aviso e corrijo a spec. Aprovado em 13/12
    - [x] Sessão nova pelo tamanho do contexto, não pela parada: contexto grande, gravar no estado e preferir sessão
      nova ao compact (o hook recarrega o estado; o resumo do compact perde detalhe); na virada para a execução, sessão
      nova mesmo com contexto pequeno (Opus para Sonnet). Motivo da regra antiga: tudo rodava na sessão principal e o
      contexto enchia rápido; com os subagentes, a leitura pesada sai dela. Aprovado em 13/12
    - Escrita em 13/12, arquivo por arquivo com revisão: `skills/sdd/SKILL.md` (121 linhas), `referencias/` (escopo,
      enquadramento, entendimento-e-entrega, spec-e-plano, execucao), `modelos/` (pedido, spec, plano, estado) e
      `agents/escritor-testes.md`. Ainda não usada numa tarefa real
    - Dependência: a `padroes-de-codigo` será migrada como skill própria, em passo separado logo depois da `sdd`
  - [x] Migrar a skill `padroes-de-codigo` do `~/.claude-config` como skill própria, revisada ponto a ponto (o que
    duplica o `CLAUDE.md` sai). Decidido em 13/12: não fica só dentro da `sdd` porque a trilha direto também escreve
    código, e o `escritor-testes` e o `revisor` usam partes dela. Até lá, o `execucao.md` da `sdd` aponta para ela
    Feito em 13/12: `SKILL.md` (referência, comentários, quando ler cada referência) e `referencias/` (desenho,
    testes, seguranca, refatoracao). O `escritor-testes` lê o `testes.md` e faz a sabotagem da caracterização com
    protocolo verificável; o `revisor` lê o `seguranca.md` e o `desenho.md` e confere teste alterado e caracterização
  - [~] Mover os dossiês para `~/vault/tarefas/` já no formato da nova `sdd` e criar o `estado.md` das tarefas ativas
    (plano aprovado em 13/12; só a ativa é convertida, ver Decisões):
    - [x] T1 - copiar os dossiês como estão para `~/vault/tarefas/nexus/tarefa@<id>/` (`references/` vira
      `referencias/`) e o `pendencias.md` para `~/vault/tarefas/`, depois de varrer segredos; um commit no vault
      Varredura feita: nenhum segredo (só nomes de campo e senha de teste `x` em massa de dados). Achado: a origem já é
      um repositório git próprio (532 commits, sem remoto, 189 arquivos versionados, `.git` de 47 MB); cópia simples perderia
      esse histórico no T4. Decidido: copiar sem histórico; a origem fica como backup até a 165702 terminar (ver Decisões)
      Feito: vault `1438ff9` (189 arquivos, `diff -r` sem diferença) e `pendencias.md` atualizado. O commit saiu sem
      pedido de aprovação: exceção do `commit-ok.sh` conferida ao vivo
    - [x] T2 - 165702: `andamento.md` vira `estado.md` no modelo da `sdd` (sai o `andamento.md`; histórico no git);
      conferir status misturado em `plano.md` e `spec.md`; revisão ponto a ponto antes de gravar. Feito: vault `16203f9`
      (92 linhas no lugar de 3.325; `plano.md` sem status). Exceção aprovada: as decisões desta tarefa ficam na `spec.md`,
      e o `estado.md` aponta para elas, para o estado injetado pelos hooks não carregar 375 linhas
    - [x] T3 - `estado.md` mínimo da 167250 (GMUD e resposta da Julia) e da 167307. Feito: vault `598dd51`, com três
      pendências que só estavam nos dossiês (`CSRF_ENFORCE`, callback SAC, aviso do pop-up à PM)
    - [x] T4 - `diff -r` entre origem e vault; `~/projetos/claude/tasks` fica como backup e só é apagado, com o meu ok,
      depois que a 165702 terminar. Conferido em 13/12: origem no mesmo HEAD (`18e30cf`), árvore limpa, sem diferença
      fora dos arquivos convertidos. Apagar o backup virou passo do fim da 165702 (ver item abaixo)
    - [x] T5 - sessão nova na branch da 165702, sem gatilho (confere o `SessionStart` pela branch e o commit do vault)
    - [ ] Apagar `~/projetos/claude/tasks` com o meu ok, depois que a 165702 terminar
  - [x] Teste com sessão nova numa tarefa real, sem usar gatilho: em 13/12, sessão aberta em `~/projetos/nexus/nexus`
    (branch da 165702) carregou o `estado.md` pelo `SessionStart` e respondeu com o briefing (T5 da mudança dos dossiês)
  - [x] Sessão aberta no `~` continua funcionando (Decisões de 13/12): em 13/12, o hook com origem `startup` no `~` listou as
    3 tarefas do vault com o próximo passo e os atalhos
  - [x] `estado-inicio.sh` sem carregamento automático pela branch; lista só tarefas abertas, uma linha curta cada
    (Decisões de 13/12). Encerrada = Próximo passo "Nenhum" (linha no `modelos/estado.md` da `sdd`). 9 casos ok com HOME
    falso (no `~`, branch rotulada, resume, clear, compact, 10 abertas viram 8, sem tarefas, "nenhum", entrada inválida)
  - Adiado: hook `Stop`, só se o registro falhar no uso real
- [x] Forma do código pelo vizinho (Decisões de 14/12): `CLAUDE.md` (Código), `padroes-de-codigo` (`SKILL.md`,
  `referencias/desenho.md`), `sdd` (`referencias/spec-e-plano.md`) e `notas/nexus.md` com o tamanho dos PRs do time
- [x] Teste proporcional ao risco (Decisões de 14/12): `padroes-de-codigo/referencias/testes.md`, `sdd` (`SKILL.md`,
  `enquadramento.md`, `spec-e-plano.md`), `agents/escritor-testes.md`, `CLAUDE.md` e razão do time em `notas/nexus.md`
- [~] Desacoplar o fluxo de trabalho (Decisões de 14/12), plano aprovado para rodar sem paradas (T5 em espera):
  - [x] T1 - fluxo pessoal fora do `CLAUDE.md`, em `fluxos/pessoal.md`, importado por `@fluxos/ativo.md` (`942bb0f`);
    o app carregou o arquivo pelo link, então o import segue link simbólico
  - [x] T2 - hooks de estado de tarefa só com o fluxo pessoal; `harness@` sempre; PreCompact sem a regra antiga de
    commit com ok (`e11c1b9`), 18 casos ok com HOME falso
  - [x] T3 - `padroes-de-codigo` sem referência à `sdd` (`2fb5a0a`)
  - [x] T4 - `fluxos/org.md` e `fluxos/trocar.sh` (`59cdbf6`), 11 casos ok. O script troca o link e o `Skill(sdd)` no
    `deny`; o plugin da organização é instalado e ligado pelo app, que guarda esses plugins fora do `settings.json`
  - [~] T5 - em espera desde 14/12/2026: os devs que cuidam do plugin Fluxo SDD pediram para não usar as skills dele
    ainda, porque estão trabalhando nelas; harness de volta no fluxo pessoal. Troca real para org e volta: link, `deny` e hook de início conferidos; `settings.json` voltou idêntico.
    Falta conferir numa sessão nova com o fluxo org (`/context`): subagente não serve de prova, recebe o
    `CLAUDE.md` do início da sessão que o criou
- [x] Migrar a skill `comentario-card` do `~/.claude-config` (descartada na purga de 14/12/2026; tag `antes-da-purga`) (retorno de entrega no card do Azure DevOps), revisada
  ponto a ponto. Migrada em 14/12/2026: modelo de entrega com "Configuração na implantação", quadro "Card | Entregue |
  Por quê", um item de "Deploy" e "Horário do deploy"; dossiê no vault; sem `context: fork`. Revisão adiada (Pendências)
- [ ] `~/projetos` só com montagens SSHFS e o link `CLAUDE.md`: dossiês e referências para o vault, conforme
  Decisões; destino de `ferramentas/` ainda aberto
- [ ] Migrar do `~/.claude-config` o que ainda vale (preferências do CLAUDE.md global, agents,
  hooks, skills), sem duplicar as skills que já estão nos repositórios do time
- [ ] Corrigir no guia publicado a premissa de que os projetos não têm harness
- [x] Purga do fluxo de trabalho (Decisões de 14/12, purga e instalação nova). Feita em 14/12/2026:
  - [x] P1 - tag `antes-da-purga`, depois de guardar a `mapear-projeto` no git (`121fd9f`)
  - [x] P2 - sai `skills/sdd`, `fluxos/pessoal` e as regras `allow` do vault de tarefas no `settings.json`
  - [x] P3 - hooks de estado só com `harness@` e `fluxo@`: sai o `tarefa@` e a lista de tarefas no início
  - [x] P4 - ritmo do trabalho no harness (plano nos Próximos passos, status, um passo por turno) vai para a
    seção Fluxo de mudança deste README, porque hoje vem do fluxo pessoal
  - [x] P5 - substituído: `comentario-card` saiu e a `padroes-de-codigo` ficou desativada
  - [x] P6 - README: T5 e T6 da reavaliação encerrados como substituídos
- [x] Reavaliação do harness sob fluxos modulares (encerrada em 14/12/2026 pela purga) (Decisões de 14/12, princípio da modularidade). Escopo: todas as
  configurações, inclusive a `sdd`, que o Igor avalia ter problemas sérios (ainda sem registro com evidência).
  Plano aprovado em 14/12/2026; cada passo para no fim:
  - [x] T1 - diagnóstico da `sdd` com evidência (14/12/2026). Veredito: os problemas sérios são medidos nos resultados
    do fluxo antigo; a `sdd` nova nunca rodou, então não há evidência a favor nem contra ela, só o peso no papel:
    - Tamanho fora do time: 167250 com 137 arquivos (129 novos) e 20.729 linhas; 165702 com 80 (51 novos) e 12.203;
      time com mediana 2 arquivos e 23 linhas, p90 9 e 544. Causa: regras de desenho e de teste, corrigidas no papel
      em 14/12 (`cf959c2`, `e492c12`) e nunca exercitadas
    - Plano sem freio: 165702 foi de 14 passos (03/12) para 49 (11/12) e 52 na entrega; 17 commits de reabertura ou
      reescrita no dossiê antigo
    - `sdd` nova sem uso: nenhuma chamada da skill nas 4 transcrições que existem (12/12 a 14/12); a 165702 só foi
      migrada no fim. Transcrições antes de 12/12 não existem mais; a evidência do fluxo antigo vem do git
    - Peso: 9 subpassos com ok antes do código, parada por passo, 3 subagentes por passo e 4 arquivos por tarefa,
      contra a direção de 13/12 (menos paradas, mais loop). Custo por passo não medido (Pendências)
    - Acoplamento: repete regras do `CLAUDE.md` (retomada, briefing, commit do vault, escrita) e fixa o vault no
      `allowed-tools`; como um fluxo entre outros, isso tem de sair
    - Ciclo por passo lento e caro (percepção do Igor, 14/12): a única medição que sobrou é um `revisor` (Opus) num
      commit da 165702, com 150 s e cerca de 732 mil tokens (87 mil novos, 623 mil de cache, 22 mil de saída). Estimativa,
      supondo passos parecidos: 52 passos dariam perto de 38 milhões de tokens só de revisão. As suítes de integração
      do nexus passam de 20 min por rodada (`~/vault/tarefas/pendencias.md`). O `escritor-testes` nunca rodou.
      Alavancas já listadas em Pendências (custo do ciclo da `sdd`) entram no desenho de qualquer fluxo
    - Consequência para o T5: decidir o destino da `sdd` comparando com outro fluxo numa tarefa real, não no papel
  - [x] T2 - inventário: cada regra do `CLAUDE.md`, `settings.json`, hooks, agentes e skills classificada em
    invariante, processo de um fluxo ou descarte. Aprovado em 14/12/2026 (`7c77d28`). Invariante = vale em qualquer
    fluxo e nenhum pacote sobrescreve; processo = o fluxo escolhido define e pode trocar:
    - Invariante, fica no `CLAUDE.md`: Postura; Comunicação, Escrita, Fechamento do turno e Revisão de documento;
      Continuidade só nos princípios (estado é a fonte da verdade, código vence o documento, deriva vira pendência,
      briefing na retomada, gravar antes de compactar, memória só para fato durável); Postura técnica inteira;
      Código (molde do vizinho, tamanho do time, refatoração só no que a tarefa altera, dependência, comentário,
      segurança); Git sem a cadência (stage só dos arquivos, nunca `add -A`, push meu, sem atribuição, mensagem no
      padrão); subagente com objetivo único; Proibições
    - Processo, sai para o pacote do fluxo: Ritmo inteiro (plano e ok acima de 3 arquivos, reafirmar o objetivo);
      teste primeiro; quando commitar; `revisor` ao fim de cada passo; sugestão de `/model` por fase; regra de
      despacho de agentes por skill (passa a ser: o fluxo escolhido despacha os agentes que prevê); formato e lugar
      do estado da tarefa
    - Ferramenta comum a todos os fluxos: `Explore`, `testador`, `revisor` (o agente; a cadência é do fluxo),
      `padroes-de-codigo`, `comentario-card`, `mapear-projeto`, hooks `guard-bash`, `format`, `travessao`,
      notificação, `harness@`; `settings.json` com deny de segredo, ask de push, instalação e `sudo`, atribuição
      vazia, modelo padrão
    - Do fluxo pessoal (`sdd`): a skill, o `escritor-testes`, `tarefa@` e a lista de tarefas no início da sessão,
      as regras `allow` do vault
    - Ambiente, fica em `ambientes/selbetti-desenvolvimento.md` e `notas/`: VMs, git via ssh, proibições de deploy e
      banco, teste em tela, tamanho dos PRs do time
    - Descarte, substituído no T3: link `fluxos/ativo.md`, `fluxos/trocar.sh`, seção Fluxo de trabalho do
      `CLAUDE.md` e a linha 91 (ritmo vem do fluxo ativo); `fluxos/org.md` vira o manifesto do fluxo da organização
  - [x] T3 - mecanismo: `fluxo@<nome>` por sessão, manifesto por fluxo e hook `PreToolUse` na `Skill`. Desenho
    aprovado em 14/12/2026: pasta por fluxo (`fluxos/<nome>/fluxo.md` e `manifesto.json` com as skills do fluxo,
    prefixo de plugin aceito); `fluxo@<nome>` grava a escolha por sessão em `~/.local/state/claude-fluxos/` e injeta
    o `fluxo.md`; `tarefa@` e `harness@` escolhem o pessoal quando nenhum foi escolhido; sessão sem fluxo nega as
    skills de qualquer fluxo e pede a escolha; skill que nenhum manifesto reivindica sempre passa; um fluxo por
    sessão (outro `fluxo@` só avisa); o compact reinjeta o `fluxo.md`; saem `ativo.md`, `trocar.sh`, o
    `Skill(sdd)` no deny e a seção Fluxo de trabalho do `CLAUDE.md`. Comando digitado (`/sdd`) não passa pelo
    bloqueio, por ser escolha explícita. Feito em 14/12/2026: `hooks/fluxo-lib.sh`, `hooks/fluxo-skill.sh`,
    hooks `estado-*` e `settings.json` (`2d67aac`). Revisor: 7 defeitos e riscos corrigidos (skill em dois
    fluxos, exemplo antes do fluxo real, gatilho em texto de exemplo ou em relatório de subagente, nome sem
    normalizar, manifesto inválido falhando aberto, fluxo apagado, `session_id` como caminho); 42 casos ok com HOME
    falso. Ao vivo nesta sessão: o hook de prompt rodou no app e gravou o fluxo. Falta conferir numa sessão nova o
    formato real da entrada do hook da `Skill`. O manifesto do fluxo org está sem skills até o
    plugin voltar (T5 da troca para o fluxo org, em espera)
  - [x] T4 - `CLAUDE.md` só com invariantes; processo para o pacote do fluxo. Feito em 14/12/2026: saíram do
    `CLAUDE.md` o Ritmo, o teste primeiro, a cadência do commit, o `revisor` por passo e a sugestão de modelo, e
    entraram em `fluxos/pessoal/fluxo.md`; a seção Fluxo de trabalho diz que, em processo, o fluxo manda.
    `CLAUDE.md` de 146 para 137 linhas
  - [x] T5 - substituído pela purga de 14/12/2026. Destino da `sdd` conforme o diagnóstico (corrigir, enxugar ou aposentar). Recorte aprovado em 14/12/2026:
    - [x] Agora: ciclo do passo por risco (teste só em item com regra de ramo, cálculo, dinheiro, permissão,
      segurança ou banco; `testador` com o teste do passo e a suíte completa só no fim; `revisor` no passo de
      banco, dinheiro, segurança ou permissão e uma vez na branch inteira antes do PR); teste escrito na sessão
      principal e `escritor-testes` aposentado (no TDD a garantia vem da ordem, e o revisor confere teste mudado
      depois do vermelho nos passos de risco); fora da `sdd` o que repetia o `CLAUDE.md` (retomada, nome curto);
      proibição da suíte `testes/phpunit.xml` da nexus levada ao ambiente, porque a sessão passa a rodar teste
    - [x] Substituído pela purga. Era: depois da comparação numa tarefa real (T6): paradas por subpasso e destino final (manter ou aposentar).
      A decisão de 13/12 pede evidência de uso real para cortar parada, e a `sdd` nunca rodou
  - [x] T6 - substituído pela purga de 14/12/2026: o primeiro fluxo novo é escolhido do zero. Era: Superpowers como fluxo, testado numa tarefa real

- [~] Primeiro fluxo da comunidade (14/12/2026)
  - [x] Pesquisa dos pacotes mais usados. Adoção medida pela API do GitHub em 14/12/2026 (estrelas, último push):
    | Pacote | Estrelas | Instalação | Peças | Hooks próprios | Grava no repositório |
    |---|---|---|---|---|---|
    | Matt Pocock Skills (`mattpocock/skills`) | 347.067 | plugin (`mattpocock-skills@claude-plugins-official`) | 27 skills (16 só por comando do usuário, 11 pelo modelo) | nenhum | `/setup-matt-pocock-skills` grava seção `## Agent skills` no CLAUDE.md ou AGENTS.md do repositório, `docs/agents/`, `GLOSSARY.md` e `docs/adr/` |
    | Superpowers (`obra/superpowers`) | 337.761 | plugin | 15 skills | só `SessionStart`, injeta a `using-superpowers` | `docs/superpowers/plans` e `specs`, com commit |
    | Spec Kit (`github/spec-kit`) | 155.539 | CLI Python (`uv`), `specify init` | 36 comandos | por extensão | `.specify/` e `.claude/skills/speckit-*` |
    | OpenSpec (`Fission-AI/OpenSpec`) | 77.071 | CLI Node, `openspec init` | 32 skills | nenhum | `openspec/`; ou repositório separado (Stores, beta) |
    | GSD (`gsd-build/get-shit-done`) | 64.041 | arquivado em 05/2026; segue como `open-gsd/gsd-core` (12.252) | 146 skills, 68 agentes | 13, incluindo `PreToolUse` em Write/Edit, `Stop` e `PreCompact` | `.planning/` |
    | BMAD (`bmad-code-org/BMAD-METHOD`) | 56.688 | `npx bmad-method install` | 57 skills, 7 agentes | sim | `_bmad/` |
    | Compound Engineering (`EveryInc/compound-engineering-plugin`) | 26.461 | plugin | 47 skills, 42 agentes | nenhum no plugin | `docs/plans` e `docs/solutions` |
    Fora da comparação: Task Master (28.622) e SuperClaude (24.007) são ferramentas de tarefas e de persona, não
    processo de ponta a ponta; Agent OS (5.691, sem push desde 10/2026) tem adoção baixa.
  - Encaixe no `fluxo@`: só plugin cabe sem mexer no repositório do time (Superpowers, Compound Engineering).
    Spec Kit, OpenSpec e BMAD gravam skills e pastas no repositório, o que bate com a regra de não criar arquivo de
    harness nos repositórios do time; servem em repositório pessoal ou com `.git/info/exclude`. O GSD traz hooks em
    Write/Edit, Stop e PreCompact que disputam com os do harness, e o tamanho (146 skills, 68 agentes) repete o
    custo medido na `sdd`.
  - Custo: comparação de terceiros de 10/2026 (não verificada) dá Superpowers 40 s e US$ 0,33, BMAD 217 s e
    US$ 1,89, Spec Kit 473 s e US$ 2,84 na mesma tarefa. Nenhuma fonte independente mostra código melhor que o
    Claude Code sem fluxo.
  - Matt Pocock Skills (incluído em 14/12/2026 a pedido): não é processo pronto, é caixa de skills pequenas que
    se compõem (o README dele se põe contra GSD, BMAD e Spec Kit por tomarem o controle do processo). Sem hooks,
    sem agentes, sem texto injetado na sessão; a `tdd` só entra quando pedida. As 16 de comando do usuário não
    passam pela ferramenta Skill, então o bloqueio do `fluxo@` não as alcança, mas também não disparam sozinhas.
    Conflitos: o setup grava no repositório (resolve-se apontando os docs para fora dele ou não rodando o setup
    no repositório do time); rastreador de tarefas nativo só GitHub, GitLab ou markdown local, sem Azure DevOps.
  - Fluxo do Matt Pocock (lido na `ask-matt`, 14/12/2026): o fluxo principal já vem desenhado (`/grill-with-docs`
    escopo por entrevista, `/to-spec` spec, `/to-tickets` plano em tickets pequenos com dependências, `/implement`
    por ticket com `/clear` entre eles, `/code-review` em dois eixos, `/pr`, `/retro`). Dentro do `/implement` o
    encadeamento é automático (`tdd` onde der, typecheck, teste do arquivo, suíte no fim, commit, `code-review`).
    Entre as fases não: essas skills são só de comando do usuário, o modelo não consegue chamá-las, de propósito.
    O nosso `fluxo.md` seria um adaptador fino: ordem, onde gravar spec e tickets fora do repositório do time, card
    do Azure DevOps como origem, teste proporcional ao risco, e o Claude dizendo o próximo comando ao fim de cada fase.
  - [x] Primeiro a testar: Matt Pocock Skills (14/12/2026, decisão do Igor). Superpowers fica em segundo; conflitos
    dele: a `using-superpowers` é injetada em toda sessão com o plugin ligado; TDD para todo código contra teste
    proporcional ao risco do `CLAUDE.md`; planos commitados em `docs/superpowers/`, que entram no PR do time.
  - [x] `fluxos/pocock/` criado: `fluxo.md` adaptador (fases da `ask-matt`, próximo comando ao fim de cada fase,
    seção `## Agent skills` no lugar do `/setup-matt-pocock-skills`, spec e tickets em
    `~/vault/tarefas/<repo>/<card>-<slug>/`, glossário e ADR em `~/vault/tarefas/<repo>/`, `tdd` só nos casos de
    risco, sem `/implement-spec`) e manifesto com `58da2c13-5ed4-4485-9625-fb87b369e6b4:*` (nome do plugin no
    diretório do app) e `mattpocock-skills:*`. 9 casos dos hooks passando (escolha, injeção, bloqueio sem fluxo e
    em sessão `org`, skill comum liberada, compact).
  - [x] Plugin instalado em 14/12/2026 pelo marketplace do autor, versão 1.3.2 (27 skills, sem hooks nem agentes,
    ~1.169 tokens fixos por sessão): `claude plugin marketplace add mattpocock/skills` e
    `claude plugin install mattpocock-skills@mattpocock --scope user`, com o CLI embutido no app
    (`~/.config/Claude/claude-code/<versão>/<hash>/claude`). Grava `extraKnownMarketplaces` e `enabledPlugins` no
    `settings.json` e o plugin em `~/.claude/plugins/`. A cópia do diretório do app (1.2.3, sem `pr`, `retro` e
    `implement-spec`, registrada como `58da2c13-5ed4-4485-9625-fb87b369e6b4@anthropic-plugin-directory`, fora do
    `/reload-plugins`) sai pelo app, para não duplicar as skills. A `code-review` dele tem o nome do `/code-review`
    nativo. Skills de plugin só entram em sessão aberta depois da instalação.
  - Achados do teste ao vivo (card 168914, 14/12/2026), a tratar no `fluxo.md` ao fim do teste:
    - a `grilling` manda todas as perguntas da rodada de uma vez; o `CLAUDE.md` pede uma por vez (a sessão seguiu o
      `CLAUDE.md`);
    - a `domain-modeling` gravaria `GLOSSARY.md` e `docs/adr/` no repositório; redirecionada ao vault pelo fluxo;
    - lacuna: sem arquivo de estado durante a entrevista, os fatos ficam só na conversa até o `/to-spec` e um
      `/clear` ou compact antes disso os perde;
    - custo da entrevista inicial: 2 `Explore`, cerca de 88 mil tokens e 1m30 cada.
  - Modelo e agentes: o plugin não define modelo nem tipo de subagente (nenhuma skill tem `model:`). A `grilling`
    manda despachar subagente para fatos (usou o `Explore`, `sonnet`); a `code-review` despacha 2 sem nomear o tipo
    (provavelmente `general-purpose`, que herda o Opus). Proposta de fixar no `fluxo.md` (`Explore` para fatos,
    revisores com `sonnet`) adiada: o Igor testa o fluxo como está, até o `/to-spec` (14/12/2026).
  - Teste até a entrevista concluído em 14/12/2026 (vault `bf88d44`: estado, glossário, ADR 0001, dúvidas da PO;
    5 `Explore`, nenhuma negação do hook). Corrigido no `fluxo.md` com o que ele mostrou: pasta `tarefa@<card>/`
    (escolha do Igor na sessão), `estado.md` atualizado ao fim de cada fase e ticket, retomada pelo card e
    `git fetch` antes de ler o código. O README dizia que `tarefa@<id>` carregava o estado: falso desde a purga;
    corrigido em "Continuidade entre sessões".
  - [ ] Testar ao vivo numa sessão nova com `fluxo@pocock`: o nome real das skills instaladas (confere o manifesto),
    o formato de `tool_input.skill`, e uma tarefa real pequena de ponta a ponta.

- [x] Obsidian para ler o `~/.claude` e o `~/vault` (14/12/2026): snap oficial 1.15.1 (publisher obsidianmd),
  instalado pelo Igor (`sudo snap install obsidian --classic`). Cada pasta abre
  como um cofre. A pasta `.obsidian/` que ele cria fica fora do git: no harness pelo `.gitignore` (já ignora tudo
  fora da lista), no vault por `.git/info/exclude`, sem arquivo versionado.

## Pendências

Questões abertas que não são passos do roteiro. Item resolvido muda para "resolvido" ou "descartado",
com o motivo, em vez de sair da lista.

| Pendência | Onde | Situação |
|---|---|---|
| Revisar a skill `comentario-card` ponto a ponto e melhorar o modelo de entrega a partir da análise das entregas dos cards 167307, 167250 e 165702 (seis perguntas no fim da análise). Origem: retorno da tarefa 165702, 14/12/2026 | `skills/comentario-card/analise-modelo-entrega.md` | descartada em 14/12/2026: a skill saiu na purga |
| Teste real do hook `SessionStart`: abrir sessão nova em `~/projetos/nexus/nexus` e perguntar quais regras de ambiente vieram. Se falhar, recriar os links: `ln -s ~/.claude-config/ambientes/selbetti/CLAUDE.md ~/projetos/CLAUDE.md` | `hooks/ambiente.sh` | descartado: hook removido em 13/12/2026, substituído pelo link `~/projetos/CLAUDE.md`, que vale também em sessão aberta no `~`. Testado com subagente a partir do `~`: as regras entraram após a leitura de um arquivo em `~/projetos/claude/` |
| `git-vm` guarda o token do Azure DevOps no host (`~/.config/azure-devops/pat`), contra a regra de não centralizar credenciais no host | `ambientes/selbetti-desenvolvimento.md` | resolvida em 15/12/2026: `git-vm` removido e arquivo do token apagado pelo Igor; o cache de 10 h da VM cobre o git (ver Decisões). Falta só revogar o PAT no Azure DevOps, por conta do Igor |
| Conferir se o `admNcall bd` (CLAUDE.md do nexus) e a sequência manual do `diffBD.php` (ambiente) são o mesmo fluxo | `ambientes/selbetti-desenvolvimento.md` | aberta |
| Decidir se o harness terá o MCP do Playwright para teste em tela | `settings.json` | aberta |
| `notas/` sem dono depois da purga: a `mapear-projeto`, que escrevia lá, saiu; o `CLAUDE.md` ainda manda ler `notas/<repo>.md` e só existe `notas/nexus.md` (tamanho dos PRs do time, fora do git). Decidir junto: se `notas/` continua (e quem a atualiza) ou vira parte do `vault/projetos/`, e se entra no git. Junta as pendências antigas "notas/ no git" e "fronteira entre notas/ e vault/projetos/". Revisada em 14/12/2026 | `.gitignore`, `CLAUDE.md`, `notas/`, `~/vault/projetos/` | resolvida em 15/12/2026: `notas/` extinta; `nexus.md` virou `~/vault/projetos/nexus/tamanho-dos-prs.md` (vault `5f50dcc`) e o `CLAUDE.md` manda ler `~/vault/projetos/<repo>/` em repositório sem harness (`19ef375`). Motivo: o único arquivo era do nexus, que tem harness próprio, então a regra nunca o lia |
| Criar o remoto do vault (privado, HTTPS com PAT, SHA-1) | `~/vault` | aberta |
| Bloqueio garantido (`guard-bash` ou `permissions.deny`) para a suíte `testes/phpunit.xml` da nexus, a fila `default` da monitoria e religar cron e worker: hoje só o prompt do `testador` e o `autoMode.environment` protegem, e o `testador` em Haiku ignorou uma instrução de formato no teste | `hooks/guard-bash.sh` | resolvido em 13/12/2026: três regras no `guard-bash`, 24 casos testados e bloqueio conferido ao vivo |
| Dar ao `Explore` o Bash para buscar com `rg` via ssh na VM: no teste da tarefa 165702 o Grep pelo SSHFS estourou o tempo limite e a busca deixou de provar ausência. Custo: modelo de subagente com terminal (o `guard-bash` vale para ele). Decidir junto com o `testador` | `agents/Explore.md` | resolvido em 13/12/2026: `tools` ganhou só o Bash (sem Edit/Write), com `rg` via ssh na VM e Bash restrito a busca e leitura no prompt; o `guard-bash` vale para ele. Testado na nexus: busca via ssh sem estouro de tempo, os mesmos 4 arquivos de produção do teste anterior; a VM não tem `rg`, o prompt manda cair no `grep -rnI` |
| Barra de status mostrando a porcentagem de contexto usada: a regra "Antes de compactar" do `CLAUDE.md` depende de saber quando o contexto está grande, e hoje isso é impressão. Motivo revisto em 14/12/2026 (antes citava a `sdd`) | `settings.json` | descartada em 14/12/2026: o Igor usa o indicador de contexto que o app já mostra |
| Custo do ciclo de cada passo da nova `sdd` (`escritor-testes`, `testador`, `revisor` em todo passo): medir nas primeiras tarefas reais. Alavancas se ficar caro: `revisor` só no passo de maior risco e na branch inteira; `testador` com a suíte só no fim; passo trivial sem `escritor-testes` | `skills/sdd/referencias/execucao.md` | resolvida em 14/12/2026 no T5 da reavaliação: ciclo por risco e `escritor-testes` aposentado |
| Conferir ao vivo se as skills do time (`.claude/skills/` do nexus e da monitoria) aparecem com a sessão aberta no `~`, pela descoberta em subpastas, através do SSHFS. Se não aparecerem, abrir a sessão no repositório para usar `/commit-nexus` e afins | sessão nova no `~` | aberta |
| PRIORIDADE: force-push escrito como `git -C <repo> push --force` (ou `-f`) passa pelo `guard-bash` (saída 0, conferido em 14/12) e pelo `deny`, que casam só o prefixo `git push`. O mesmo vale para `git -C <repo> push` escapar do `ask` | `hooks/guard-bash.sh`, `settings.json` | force-push resolvido em 14/12/2026: regra própria no `guard-bash` cobre opções globais antes do push, `--force-with-lease`, `-fu` e refspec com `+`; 24 casos ok e bloqueio conferido ao vivo. Push sem força resolvido em 14/12/2026: o `guard-bash` devolve "ask" para todo push, com ou sem opções globais, no fim do script para não pular os bloqueios; 15 casos ok, mais os 24 do force-push. Pedido conferido ao vivo em 14/12/2026 (`git -C` numa pasta inexistente) |
| A `mapear-projeto` não mede o tamanho dos PRs do time, que a etapa de plano da `sdd` passou a usar: sem isso, repositório novo fica sem a referência na nota | `skills/mapear-projeto/SKILL.md` | descartada em 14/12/2026: a skill saiu na purga |
| Agentes e skills do plugin Fluxo SDD da organização: decidir se rodam sem confirmação (hoje o `CLAUDE.md` pede confirmação para skill de plugin de terceiros que despacha agentes, e o `fluxos/org/fluxo.md` não abre exceção) | `fluxos/org/fluxo.md`, `CLAUDE.md` | resolvida em 14/12/2026 no T4 da reavaliação: escolher o fluxo aprova o despacho dos agentes dele |
| PRIORIDADE: MCP do Azure DevOps (`~/.claude.json`, escopo de usuário) roda `npx -y @azure-devops/mcp` sem versão fixa: cada sessão pode baixar e executar a versão mais nova publicada no npm, sem revisão (cadeia de suprimentos). Em 14/12/2026 a versão em uso era 2.11.1. Fixar com `@azure-devops/mcp@2.11.1` | `~/.claude.json` | descartado em 14/12/2026 por decisão do Igor: fica sem versão fixa. Ressalva registrada: a recomendação era fixar; o risco de cadeia de suprimentos continua. Custo medido: um processo por sessão (cerca de 225 MB), subagentes não abrem outro |
| Testes dos hooks não versionados: os 42 casos do T3 da reavaliação rodaram no scratchpad. Versionar exige pasta nova no harness (decidir onde) | `hooks/` | aberta |
| Decidir onde registrar o esforço do dia (o Status Report do Notion não será mais usado). Até lá, o lembrete de fim de período fica fora do `CLAUDE.md` global | `CLAUDE.md` | resolvida em 14/12/2026: destino continua o Time Log Entries do card; skill comum `esforco-do-dia` monta o texto a partir dos commits das VMs (`task@NNNNNN ::` na mensagem) e do vault, sem rascunho intermediário; lembrete de uma linha de volta ao `CLAUDE.md` |
| Promoção de fatos ao fim da tarefa: o que uma tarefa descobre e vale além dela (ambiente, projeto) não tem passo que leve ao vault. O passo é do fluxo (no `pocock`, a `/retro` propõe mudanças no ambiente). Sobra concreta da 165702: levar a `~/vault/projetos/nexus/visao-geral.md` os fatos dos bancos da VM nexus (`ncall` do dev, `ncall_teste` do Laravel, escolha do banco pelo `res_pgsql.conf` da `BASECONFS`, suítes de integração gravando no banco principal), hoje só no dossiê `tarefa@165702` e em `tarefas/pendencias.md`. Revisada em 14/12/2026 (antes falava do dossiê da `sdd`) | fluxo da sessão, `~/vault/projetos/nexus/` | aberta; a proteção no `testador` foi feita em 14/12/2026 |
| Dois arquivos `selbetti-desenvolvimento.md` com funções diferentes: `ambientes/` do harness (regras carregadas pelo link `~/projetos/CLAUDE.md`) e `~/vault/ambientes/` (infraestrutura). Renomear um deles para o nome dizer a função. Origem: tarefa 165702, 14/12/2026 | `ambientes/`, `~/vault/ambientes/` | resolvida em 14/12/2026: o do vault virou `~/vault/ambientes/selbetti-infraestrutura.md`; o do harness, que tem o link `~/projetos/CLAUDE.md` e as referências, ficou com o nome |
| README do vault defasado: diz que o formato do dossiê está "na skill sdd do harness", que saiu na purga de 14/12. Atualizar a referência e a estrutura planejada. Origem: tarefa 165702, 14/12/2026 | `~/vault/README.md` | resolvida em 14/12/2026: a estrutura de tarefas passou a seguir o fluxo da sessão, com as pastas `tarefa@<id>/` como histórico da `sdd` (vault `README.md`) |
| Padrão global para dúvidas de produto: registro das dúvidas que surgem durante uma tarefa (por card) e modelo de como montar e enviar a mensagem ao PO no card do Azure DevOps. Vale para qualquer fluxo. Relacionado à `comentario-card` (purgada em 14/12). Até decidir, a lista provisória da 168914 fica em `~/vault/tarefas/nexus/tarefa@168914/duvidas-po.md`. Origem: tarefa 168914 (fluxo pocock), 14/12/2026 | `CLAUDE.md` ou skill global | aberta |
| Fluxo pocock grava a tarefa em `~/vault/tarefas/<repo>/<card>-<slug>/`, mas o padrão do vault é `tarefa@<card>` (como 165702, 167250, 167307). Ajustar a seção Issue tracker do `fluxo.md` e decidir se glossário e ADR ficam no repo (`<repo>/GLOSSARY.md`, `<repo>/adr/`) ou dentro da tarefa. Origem: tarefa 168914, 14/12/2026 | `fluxos/pocock/fluxo.md` | caminho resolvido em 14/12/2026 (`tarefa@<card>`); glossário e ADR seguem no nível do repo, aberto à confirmação |
