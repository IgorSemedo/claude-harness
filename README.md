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
| `commands/` | comandos de barra |

Fica **fora** do git: estado da ferramenta (`projects/`, `sessions/`, `cache/`,
histórico, credenciais) e `notas/`, que guarda detalhes de projetos da empresa.

## Repositório

- Remoto: GitHub, repositório privado `claude-harness`, via **HTTPS**.
- Hash: **SHA-1**. Um remoto criado em SHA-256 recusa o push
  ("the receiving end does not support this repository's hash algorithm").
- Autenticação: PAT colado no lugar da senha. Se o token for fine-grained,
  ele precisa incluir este repositório com *Contents: Read and write*.

## Fluxo de mudança

Uma falha do agente → a menor mudança no lugar certo → um commit.

```bash
cd ~/.claude && git status
git add -A && git commit -m "harness: <o que mudou>" && git push
```

## Instalar em outra máquina

Não substitua a pasta `~/.claude` de lá, porque ela tem o estado daquela instalação.
Clone em uma pasta temporária e mova a `.git` e os arquivos do harness para dentro de `~/.claude`.

## Retomada

Para uma sessão nova continuar daqui: abrir a sessão em `~/.claude` e pedir
"leia o README e me dê o briefing de retomada". O primeiro turno é só o briefing, sem alterar nada:
objetivo, onde parou, estado conferido no git (`git status`, `git log -3` aqui e em `~/vault`),
decisões esperando e o próximo passo. Em divergência, vale o git, não este texto.

### Como trabalhamos neste projeto

- Um passo por turno quando altera arquivo ou configuração. Leitura e diagnóstico podem ir juntos.
- Conferir no sistema real (arquivo, VM, git) antes de afirmar ou mudar; documento antigo é pista.
- Documento novo ou migrado: revisar ponto a ponto comigo antes de gravar.
- Commit só com o meu ok naquele momento, com a mensagem proposta, sem linha de atribuição.
  O push é meu (HTTPS com PAT).
- Fechamento do turno: Resultado, Precisa de você (uma decisão), Atenção, Evidência, Próximo passo,
  Pendências. Seção vazia não aparece.
- Sem travessão nos textos.
- Antes de propor, conferir a seção Decisões. Proposta que contraria uma decisão ou cria pasta,
  raiz ou estrutura nova: dizer isso explicitamente e perguntar antes de detalhar.
- Decisão nova tomada no chat: registrar na seção Decisões no mesmo turno.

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
| 13/12/2026 | `~/vault/tarefas/` (estado e pendências) recebe commit sem pedir, com mensagem `<tarefa@id>: <o que mudou>`. O resto do vault e o harness continuam com o meu ok | o estado é atualizado a cada passo; pedir ok a cada vez seria atrito, e é um registro local, sem remoto, que se desfaz sem custo |
| 13/12/2026 | Modelos e subagentes: Opus na sessão para desenho e decisões; Sonnet para executar passos mecânicos de plano aprovado (o agente sugere a troca quando a fase muda); subagentes com modelo fixo: `Explore` (Sonnet com esforço medium, substitui o embutido; Haiku com low descartado porque em legado a lógica fica em caminhos indiretos e um chamador esquecido custa caro), `testador` (Haiku), `revisor` (Sonnet, Opus em banco, dinheiro ou segurança); `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` como rede de proteção; medir o consumo antes e depois | sem configuração, subagentes herdam o Opus e o Explore embutido usa o alias `opus`; a documentação oficial recomenda modelos mais baratos para busca e tarefas delimitadas |
| 13/12/2026 | A skill `sdd` será refeita para o harness novo, aproveitando o aprendizado da antiga e ideias da comunidade, em vez de adotar outra metodologia pronta. O redesenho vem antes da mudança dos dossiês | os dossiês dependem do formato que a `sdd` definir; mover antes faria mudar o formato duas vezes. A antiga tem regras nascidas de erros reais, mas não conhece o `estado.md` nem os subagentes |
| 13/12/2026 | Antes de compactar, gravar no estado tudo que só existe na conversa e só então sugerir o `/compact` com texto de foco (fonte da verdade, próximo passo, regras de trabalho, o que não pode se perder). Regra na seção Continuidade do novo `CLAUDE.md`; a análise final avalia se um hook (`PreCompact`) pode reforçar | o compact resume a conversa sem controle sobre o que sobra; o que está em arquivo não depende dele |
| 13/12/2026 | Hook `PreCompact` imprime o foco do resumo do compact (fonte da verdade, regras de trabalho, próximo passo), sem bloquear | o stdout do `PreCompact` vira instrução do resumo, então o auto-compact deixa de rodar sem foco; bloquear o automático estouraria o contexto |
| 13/12/2026 | `git commit` sai do `permissions.ask`; o hook `hooks/commit-ok.sh` (`PreToolUse`) devolve "ask" para todo commit, menos `git -C ~/vault commit -m "<msg>"` com o stage inteiro em `tarefas/`, liberado por regras `allow` estreitas | a documentação diz que regras deny e ask valem seja qual for o retorno do hook, então o `ask` anulava a exceção do vault; o "ask" do hook leva ao pedido de aprovação também no modo automático. Risco aceito: falha do hook deixa commit fora do vault sem pedido |
| 13/12/2026 | Tamanho do `CLAUDE.md` global segue a documentação oficial: abaixo de 200 linhas. A meta anterior de ~120 deixa de valer | a documentação diz que arquivo maior gasta contexto e reduz a aderência, e põe o limite em 200; chegar a 120 exigiria cortar a Postura, que é regra de correção repetida |

## Continuidade entre sessões

Vale para o harness e para as tarefas de desenvolvimento. A fonte da verdade é um arquivo de estado por item
de trabalho; a conversa e o resumo do compact não são.

| Item | Arquivo de estado |
|---|---|
| harness | este README (seções Decisões, Próximos passos e Pendências) |
| tarefa de desenvolvimento | `~/vault/tarefas/<projeto>/tarefa@<id>/estado.md` |

Formato do `estado.md`, curto e sempre com estas seções:

```markdown
# Objetivo
# Plano           (um passo por linha: [ ] pendente, [~] em andamento, [x] feito, com o commit)
# Decisões        (data | decisão | porquê; mudar uma exige o meu ok)
# Onde parou
# Próximo passo
# Não fazer       (caminhos já descartados e por quê)
```

Hooks que mantêm isso sem depender de alguém lembrar (a criar, um por vez):

| Momento | Hook | O que faz |
|---|---|---|
| Primeira menção da tarefa | `UserPromptSubmit` | mensagem cita `tarefa@<id>` ou `harness@`: carrega o estado desse item e o marca como ativo na sessão; tarefa sem `estado.md`: avisa para criar |
| Início da sessão e depois do compact | `SessionStart` | repositório com branch numerada: carrega o estado da tarefa; no `~`: lista de uma linha por item ativo; depois do compact: recarrega o estado do item ativo |
| Fim do turno | `Stop` | houve edição e o estado do item ativo não foi atualizado: impede o encerramento uma vez e manda atualizar |

As duas últimas regras de "Como trabalhamos" vão para o `CLAUDE.md` global quando os hooks existirem,
porque valem também nas tarefas de desenvolvimento.

## Próximos passos

- [x] `CLAUDE.md` global
- [x] `settings.json`: permissões e hooks (guard-bash, format, notificação)
- [ ] skill `mapear-projeto`: ajustar para rodar comandos na VM via ssh e focar nos satélites
  (nexus e monitoria já têm CLAUDE.md do time). Até o ajuste, `skills/mapear-projeto/` e a remoção de
  `skills/.gitkeep` ficam fora do git de propósito.
- [ ] subagente `revisor`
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
    - [~] Hook `PreCompact` (`hooks/estado-compact.sh`): imprime o foco do resumo (fonte da verdade = estado do
      item ativo, regras de trabalho, próximo passo), inclusive no auto-compact; não bloqueia. Também apaga as
      marcas `carregado-*` para o estado poder entrar de novo. A regra "Antes de compactar" do rascunho encolhe
      para "grave tudo no estado antes". Aprovada em 13/12; criado, testado com runtime falso e registrado no
      `settings.json`; falta conferir num compact real
    - [x] Segredos: deny `Read(**/.env)`, `Read(**/.env.*)`, `Read(~/.config/azure-devops/**)` e `guard-bash`
      bloqueando leitura de `.env` (inclusive via ssh, `source` e `<`) e qualquer comando no diretório do token
      do Azure DevOps; `.env.example/.dist/.sample` passam no Bash. Aprovada em 13/12; 40 casos do guard ok e
      bloqueio conferido ao vivo (Read de um `.env` falso fora da pasta de abertura e `ssh nexus 'cat .../.env'`)
    - [x] Commit no vault: `git commit` em `permissions.ask` anula a exceção de `~/vault/tarefas/`. Aprovada em
      13/12 com o desenho de Decisões (hook `commit-ok.sh` pergunta, `ask` sai). 14 casos ok no scratchpad;
      ao vivo, `git commit --dry-run` no harness gerou o pedido de aprovação. A exceção do vault só é conferida
      no primeiro commit real de estado (`~/vault/tarefas/` ainda não existe)
    - [ ] Rastreabilidade, roteiro de teste manual e "teste primeiro" saem do rascunho para a nova `sdd`, com uma
      linha apontando para ela. Aprovada em 13/12; a mudança é feita dentro do passo do redesenho da `sdd`, para
      as regras não ficarem sem lugar enquanto a skill não existe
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
    - [ ] Instrução de briefing impressa pelo hook `SessionStart` ao carregar o estado. Aprovada em 13/12; feita
      dentro do passo do hook `SessionStart`, que ainda não existe
    - Descartados: `~/.claude/rules/` no lugar do link `~/projetos/CLAUDE.md` (base dos caminhos no nível de
      usuário não está clara; o link funciona) e `opusplan` (só age no plan mode, que não uso)
  - [x] Substituir o `CLAUDE.md` pelo rascunho (173 linhas; rascunho apagado)
  - [ ] Enxugar este README: sai o que foi para o global, inclusive Retomada e "Como trabalhamos"
  - [ ] Ajustar `estado-prompt.sh`: `harness@` carrega o README mas não toma o lugar de uma tarefa já ativa
    (a tarefa continua sendo o foco da sessão; ver Decisões, duas camadas)
  - [ ] Hook `SessionStart` (`hooks/estado-inicio.sh`): origem `compact` recarrega o estado do item ativo;
    `startup`/`clear` carregam a tarefa pela branch com id (lida do `.git/HEAD`, sem rodar git) ou listam até 8
    tarefas com `estado.md`; sempre uma linha lembrando os gatilhos (`tarefa@<id>`, `harness@`); `resume` não faz
    nada. Ao carregar um estado, imprime também a instrução de briefing (análise final, mudança aprovada em 13/12). Harness fica fora da lista de início. Testes com HOME falso antes de registrar
  - [ ] Redesenho da skill `sdd`: pesquisar metodologias (Spec Kit, requisitos/desenho/tarefas, superpowers),
    comparar com a antiga (`~/.claude-config/skills/sdd`) e propor a nova, enxuta, com `spec.md` e `estado.md`,
    subagentes por fase e o aprendizado da antiga (teste de escopo, chamadores, sinais de desvio)
    e do teste do `revisor` (o objetivo passado a ele vem do `spec.md` ou do `estado.md`, nunca de paráfrase da sessão).
    Leva junto, do `CLAUDE.md`, Rastreabilidade, roteiro de teste manual e "teste primeiro" (análise final, mudança aprovada em 13/12)
  - [ ] Mover os dossiês para `~/vault/tarefas/` já no formato da nova `sdd` e criar o `estado.md` das tarefas ativas
  - [ ] Teste com sessão nova numa tarefa real, sem usar gatilho
  - Adiado: hook `Stop`, só se o registro falhar no uso real
- [ ] `~/projetos` só com montagens SSHFS e o link `CLAUDE.md`: dossiês e referências para o vault, conforme
  Decisões; destino de `ferramentas/` ainda aberto
- [ ] Migrar do `~/.claude-config` o que ainda vale (preferências do CLAUDE.md global, agents,
  hooks, skills), sem duplicar as skills que já estão nos repositórios do time
- [ ] Corrigir no guia publicado a premissa de que os projetos não têm harness

## Pendências

Questões abertas que não são passos do roteiro. Item resolvido muda para "resolvido" ou "descartado",
com o motivo, em vez de sair da lista.

| Pendência | Onde | Situação |
|---|---|---|
| Teste real do hook `SessionStart`: abrir sessão nova em `~/projetos/nexus/nexus` e perguntar quais regras de ambiente vieram. Se falhar, recriar os links: `ln -s ~/.claude-config/ambientes/selbetti/CLAUDE.md ~/projetos/CLAUDE.md` | `hooks/ambiente.sh` | descartado: hook removido em 13/12/2026, substituído pelo link `~/projetos/CLAUDE.md`, que vale também em sessão aberta no `~`. Testado com subagente a partir do `~`: as regras entraram após a leitura de um arquivo em `~/projetos/claude/` |
| `git-vm` guarda o token do Azure DevOps no host (`~/.config/azure-devops/pat`), contra a regra de não centralizar credenciais no host | `ambientes/selbetti-desenvolvimento.md` | aberta |
| Conferir se o `admNcall bd` (CLAUDE.md do nexus) e a sequência manual do `diffBD.php` (ambiente) são o mesmo fluxo | `ambientes/selbetti-desenvolvimento.md` | aberta |
| Decidir se o harness terá o MCP do Playwright para teste em tela | `settings.json` | aberta |
| Decidir se `notas/` entra no git (hoje fora; com o MAPA dividido, só a skill `mapear-projeto` escreve lá) | `.gitignore` | aberta |
| Criar o remoto do vault (privado, HTTPS com PAT, SHA-1) | `~/vault` | aberta |
| Bloqueio garantido (`guard-bash` ou `permissions.deny`) para a suíte `testes/phpunit.xml` da nexus, a fila `default` da monitoria e religar cron e worker: hoje só o prompt do `testador` e o `autoMode.environment` protegem, e o `testador` em Haiku ignorou uma instrução de formato no teste | `hooks/guard-bash.sh` | resolvido em 13/12/2026: três regras no `guard-bash`, 24 casos testados e bloqueio conferido ao vivo |
| Dar ao `Explore` o Bash para buscar com `rg` via ssh na VM: no teste da tarefa 165702 o Grep pelo SSHFS estourou o tempo limite e a busca deixou de provar ausência. Custo: modelo de subagente com terminal (o `guard-bash` vale para ele). Decidir junto com o `testador` | `agents/Explore.md` | aberta |
| Decidir onde registrar o esforço do dia (o Status Report do Notion não será mais usado). Até lá, o lembrete de fim de período fica fora do `CLAUDE.md` global | `CLAUDE.md` | aberta |
