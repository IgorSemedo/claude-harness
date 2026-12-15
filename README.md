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
| 15/12/2026 | O modelo padrão das sessões novas é definido pela organização e não é o Opus; o harness não o altera (nem `settings.json`, nem troca de modelo da sessão). Em tarefa que exige raciocínio, o agente sugere o Opus com `/model` e a troca é minha. Regra no `CLAUDE.md` (`ded30c9`). A chave `model: opus` do `settings.json` e a decisão de 13/12 sobre modelos (Opus na sessão, `CLAUDE_CODE_SUBAGENT_MODEL`) ficam desatualizadas e entram na classificação das Decisões | a organização fixou o padrão e eu não quero brigar com ele; o Opus continua valendo onde o raciocínio compensa o custo. Evidência local: esta sessão rodou em Sonnet com `model: opus` no `settings.json`; o mecanismo da organização não aparece em `policy-limits.json` |
| 15/12/2026 | Seção Reforços no `fluxos/pocock/fluxo.md`, com 5 regras que o plugin não traz: critério de aceite com exemplo concreto, tabela de cobertura decisão para ticket (com escopo congelado depois do ok), premissa não validada marcada na spec e nos tickets, spike para risco que só se resolve rodando, e condições de parada no `/implement`. Descartado: mais fases ou paradas | o `ask-matt` e as skills deixam de fora o critério verificável e a rastreabilidade (práticas de Specification by Example e do `/analyze` do Spec Kit); evidência de plano sem freio na 165702 (14 para 52 passos) e do risco da voz aberto na 168914. A `sdd` antiga falhou por excesso de cerimônia, então cada regra é de uma linha. Ainda não exercitadas: medir no primeiro ticket real |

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
| Permissões | `settings.json` | `deny` de segredos e force-push, `ask` de push, instalação e `sudo`, `allow` de git de leitura, `add`, `commit` e phpunit da monitoria; atribuição de commit e PR vazia (o modelo padrão é da organização, ver Decisões de 15/12) |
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

O que já está feito e em uso está em O que existe; o como foi feito está no git (tag `readme-completo` guarda a
versão com todos os passos). Aqui ficam só os itens abertos, com `[ ]` pendente e `[~]` em andamento.

- [~] Primeiro fluxo da comunidade: testar o `pocock` numa tarefa real de ponta a ponta
  - Feito: plugin instalado (1.3.2), `fluxos/pocock/` criado e testado até a entrevista na tarefa 168914; o
    `fluxo.md` já recebeu as correções do teste.
  - [ ] Numa sessão nova com `fluxo@pocock`: conferir o nome real das skills no manifesto, o formato de
    `tool_input.skill` no hook da `Skill` e seguir até `/to-spec` e `/to-tickets` na 168914.
  - [ ] Decidir se o `pocock` vira o fluxo padrão ou se o Superpowers é testado em seguida. Superpowers é o
    segundo da lista: plugin, mas injeta a `using-superpowers` em toda sessão, impõe TDD para todo código
    (contra teste proporcional ao risco) e grava planos em `docs/superpowers/`, que entrariam no PR do time.
    Spec Kit, OpenSpec e BMAD gravam pastas e skills no repositório; o GSD traz hooks que disputam com os nossos.
  - [ ] Medir as 5 regras da seção Reforços do `fluxo.md` no primeiro ticket real: quais o agente seguiu, quais
    geraram ruído e se alguma precisa virar mais curta ou sair.
  - [ ] Fixar agente e modelo da `code-review` do `pocock` antes do `/implement`: ela despacha 2 subagentes sem
    nomear o tipo (provavelmente `general-purpose`, que herda o modelo da sessão); proposta: `Explore` para fatos e
    revisores com `sonnet`.
  - [ ] Conferir se a cópia 1.2.3 do plugin, instalada pelo app, foi removida (duplicaria as skills).
- [~] Fluxo da organização (`org`): em espera desde 14/12/2026 porque os devs do plugin Fluxo SDD pediram para não
  usá-lo ainda. Falta conferir numa sessão nova com `fluxo@org` (`/context`) que o `fluxo.md` entra; subagente não
  serve de prova, recebe o `CLAUDE.md` do início da sessão que o criou. O manifesto está sem skills até o plugin voltar.
- [~] Autonomia de permissões: repetir o `fewer-permission-prompts` depois de umas duas semanas de tarefas reais
  nas VMs. A primeira varredura (12 transcrições, quase só harness) não liberou nada: os comandos frequentes já
  passam, e `ssh` não entra em regra com curinga porque executa qualquer coisa na VM.
- [ ] `~/projetos` só com montagens SSHFS e o link `CLAUDE.md` (Decisões de 12/12 e 13/12): o que sobra em
  `~/projetos/claude/` (`referencias/`, avaliada arquivo por arquivo; `tasks/`) vai para o vault ou o harness, ou
  é descartado; `ferramentas/` hoje só tem o `atualizar-clientes` (deploy, o agente nunca executa) e o destino segue
  aberto.
  - [ ] Apagar `~/projetos/claude/tasks` com o meu ok depois que a tarefa 165702 terminar (os dossiês já estão em
    `~/vault/tarefas/`, sem o histórico git de 532 commits).
- [ ] Migrar do `~/.claude-config` o que ainda vale (preferências, agentes, hooks, skills), sem duplicar as skills
  que já estão nos repositórios do time.
- [ ] Corrigir no guia publicado a premissa de que os projetos não têm harness.
- Adiado: hook `Stop` que impede encerrar sem atualizar o estado do item ativo; só se o registro falhar no uso real.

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
