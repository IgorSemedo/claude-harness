# Fluxo Matt Pocock (plugin Skills For Real Engineers)

Vale na sessão em que foi escolhido (`fluxo@pocock`); os hooks `fluxo-skill.sh` e `fluxo-agente.sh` negam as skills e os agentes
de outros fluxos. Este arquivo diz
**quando e quem**. Como cada agente trabalha está no agente; como a sessão principal faz algo está em
`~/.claude/fluxos/pocock/apoio/`, e a fase diz quando ler. Leia antes de começar a fase, não de memória.

"Sessão principal" é quem conversa com o Igor: guarda entrevista, spec, tickets, decisões, estado e aceite. Agente marcado
[fora de uso] ainda não passou no teste: não chame, siga sem ele.

## Fases

O roteiro é o da skill `ask-matt`. As fases são comandos que o Igor digita (`/mattpocock-skills:<skill>`); o modelo não consegue chamá-los. Ao fim de cada uma, diga
em uma linha o próximo comando e por quê.

1. Origem: leia o card do Azure DevOps (nunca altere) e o código da área.
2. `/grill-with-docs`: escopo por entrevista, uma pergunta por vez, até fechar as dúvidas.
3. `/to-spec`: antes, leia `apoio/tickets.md`. Risco técnico que só se resolve rodando vira spike curto na VM com a `prototype`, antes
   dos tickets, com a pergunta e o critério de resposta escritos antes; o resultado entra na spec como decisão. No fim, chame
   `pocock-arquiteto`, uma vez, com o repositório, a spec e as decisões com o porquê. Ele deixa passar coisa: não substitui a leitura do
   Igor, que decide cada achado e aprova a spec.
4. `/to-tickets`: siga `apoio/tickets.md`. Mostre a tabela de cobertura e espere o ok do Igor. Depois dele, ticket novo só com outro ok.
5. `/implement`: um ticket por vez, na ordem de dependência, quando o Igor disparar. O comando é só o disparo: o roteiro do
   plugin que ele carrega (quem escreve também revisa) não vale aqui. Vale a seção Ticket.
6. Revisão da branch inteira: depois do último ticket e antes do gate, proponha sem o Igor pedir. Passe o repositório, o intervalo
   desde a `master` e a spec no lugar do ticket: `pocock-regressao` sempre; se algum ticket teve o gatilho, `pocock-implantacao`,
   `pocock-seguranca` com o `/security-review` nativo, uma vez, e `pocock-performance`. Corrija antes de seguir.
7. Gate manual: antes dele, `pocock-qa` [fora de uso] confere se as provas e o roteiro bastam. O `roteiro-manual.md` é executado inteiro,
   item por item, com o status anotado: pelo Igor, ou pelo `pocock-tela` nos itens de tela. Item que falha vira correção, no ticket de
   origem ou num novo com o ok dele, passa pela revisão do Ticket só no trecho corrigido, e é refeito. A tarefa só está concluída com
   todos aprovados.
8. `/pr`: leia `apoio/pr.md` antes de propor a integração. Push e PR são do Igor.
9. Conclusão: depois de integrar, siga `apoio/conclusao.md`. A parte do Igor termina aqui, salvo se o card disser o contrário: a homologação
   é de outra equipe, em card próprio, e recebe o roteiro dela nesse texto.
10. `/retro` ao fechar a tarefa. Ver Fim.

Tarefa pequena (cabe numa sessão e num PR): pode ir de `/grill-with-docs` direto a `/implement`, sem spec e sem arquiteto. Antes de começar,
grave um ticket único em `issues/01-<slug>.md`, com critérios e costura no formato de `apoio/tickets.md`, e espere o ok do Igor: é ele que os
agentes recebem no lugar da spec. Diga quando recomendar isso.

## Ticket

> **EXTREMA IMPORTÂNCIA: o teste nunca é alterado para que código ruim passe.** Teste falhando, quem muda é o código. Regra completa no
> `CLAUDE.md`; a conferência está em `apoio/aceite-e-lote.md`.

1. Anote o hash do HEAD de cada repositório que o ticket toca e confira o campo `Costura:` do ticket; sem ele, complete antes. Um ticket por vez; nada de `/implement-spec`
   (paralelo, caro) sem o Igor pedir.
2. Despache `pocock-implementador` com o ticket, a spec, o repositório e o modelo. Por costura, ele commita os testes
   falhando e depois o código. Ticket só de tela, texto ou ligação entre camadas não tem teste automatizado.
3. Confira antes de revisar: siga `apoio/aceite-e-lote.md`. O `testador` roda a suíte da área.
4. Despache `pocock-revisor`, que nunca é quem escreveu, com o ticket, a spec e o hash. Achado volta ao implementador;
   defeito de comportamento ganha antes um teste que falhe. O revisor reconfere só esses, uma vez. Se algo continuar errado, pare e chame o
   Igor. Correção pedida por qualquer outro agente segue o mesmo caminho.
5. Conforme o que o ticket toca, com o código já corrigido. Os quatro que só leem saem em paralelo; o `pocock-tela` vai depois das
   correções deles:

| O ticket toca | Chame |
|---|---|
| código que já existia | `pocock-regressao`, com o repositório, o intervalo de commits do ticket e o arquivo do ticket |
| banco, `diffBD`, `migrate`, cron ou daemon | `pocock-implantacao`, com os mesmos três dados |
| permissão, entrada externa, arquivo, integração ou segredo | `pocock-seguranca`, com os mesmos três dados |
| consulta, tabela grande, job ou código de toda tela ou mensagem | `pocock-performance`, com os mesmos três dados |
| tela | `pocock-tela`, com itens do roteiro, repositório, perfil e dados preparados |

6. Tela: a sessão principal prepara os dados no banco do dev antes, confere o efeito e restaura depois, e marca os itens. O que o
   agente apontar como falta no `teste-em-tela.md` do repositório, ela corrige lá.
7. Aceite: siga `apoio/aceite-e-lote.md`. Quem aceita é a sessão principal, lendo o diff, nunca só o relatório.
   Antes de aceitar, confira o campo "Serve a outra tarefa" dos relatórios e grave o que vale com a `lembrar`.
8. No mesmo turno: destino de cada achado no arquivo do ticket, passos manuais no `roteiro-manual.md`, `estado.md`, diário e, se houve
   defeito, decisão ou intervenção do Igor, uma linha no `confiabilidade.md` (formato em `apoio/confiabilidade.md`).

Lote: só quando o Igor pedir um intervalo ("do 12 ao 16"). Leia antes `apoio/aceite-e-lote.md`; ele tem o teto de uso.

Parada: pare e pergunte se a spec for ambígua, se precisar alterar arquivo fora do ticket, se o mesmo teste falhar duas vezes pelo
mesmo motivo ou se o ticket passar do tamanho de PR do time (nesse caso, ele volta para o `/to-tickets`). Implementador que acha um teste
errado sem trecho do ticket ou da spec que mostre o erro também para. Regra ambígua ou costura que mude contrato público vão ao Igor.

Correção alheia: defeito que já existe na `master` só sai da tarefa quando não a afeta. Aí é um commit próprio, com o teste dela, numa branch
separada a partir da `master`, com PR próprio. A correção que beneficia a tarefa ou é necessária para ela fica no PR da tarefa, também em commit
próprio, com o motivo no `decisoes.md`. Na dúvida, mostre ao Igor a prova no código e pergunte. Defeito no código que a própria tarefa criou fica nela.

Escada de confiança: todas as categorias (regra, tela, implantação, relatório) estão no degrau 0 desde 21/12/2026, ou seja, o Igor
dispara cada fase e cada ticket e faz o gate inteiro. Defeito pego no gate, pelo Igor ou depois desce a categoria na hora. Regras em
`apoio/confiabilidade.md`; mudar degrau pede o ok dele.

## Iniciar e retomar

Depois do protocolo comum (`/task`, `fluxo@pocock`, card). Sem card na mensagem, pergunte qual.

- Iniciar: leia o card, dê `git fetch` na VM (sempre antes de ler código), leia a área, crie os arquivos da tarefa com
  `python3 ~/.claude/hooks/estado-tarefa.py criar <pasta> "<título>"` e proponha `/grill-with-docs`. Sugira o Opus para entrevista, `/to-spec` e spikes; o `/implement` roda no modelo padrão.
- Retomar: leia o `estado.md` inteiro, o `decisoes.md` do assunto em jogo e só o que o passo pedir. O que não foi lido é dito no briefing.
  O `historico.md` nunca é instrução. Briefing sem alterar nada: onde parou, o que mudou no repositório e o
  próximo comando, que vem do "Próximo passo". Ticket no meio: compare os testes com o commit de testes anotado e o `git status` com a
  lista do estado; o implementador é novo e recebe esses dados.
- Sem `/clear` entre tickets. Depois de um `/clear`, é preciso redigitar `/task [card] - título`, `fluxo@pocock` e o comando.

## Onde fica cada coisa

Tudo no vault, nunca no repositório do time (nem `.scratch/`). Não rode o `/setup-matt-pocock-skills`: esta seção o substitui.

- Tarefa: `~/vault/Trabalho/10-Tarefas/<repo>/tarefa@<card>/` (sem card, `tarefa@<slug>`), com `spec.md`, `issues/<NN>-<slug>.md`,
  `estado.md`, `decisoes.md`, `historico.md`, `roteiro-manual.md` e `confiabilidade.md`. Esse é o issue tracker.
- Repositório: `~/vault/Trabalho/20-Areas/<repo>/`, com `GLOSSARY.md`, `adr/` e `teste-em-tela.md`. Leia também o `GLOSSARY.md` e o
  `docs/adr/` do repositório, se houver, mas grave só no vault. O `/triage` não é usado.
- Estado: formato da seção "Continuidade entre sessões" do README do harness, igual em toda tarefa. O `estado.md` tem o que vale hoje, em até
  10 mil caracteres: "Onde parou" e "Próximo passo" são reescritos, nunca acrescentados, e o vencido vai para o fim do `historico.md`.
  Decisão vai para o `decisoes.md` no mesmo turno, com quem decidiu; a substituída vai para o histórico, com o que a substituiu. Achado longo
  fica em arquivo próprio, e o estado guarda a conclusão e o nome dele. O `pre-commit` do vault recusa o que foge disso: corrija o arquivo,
  nunca use `--no-verify`. Atualize no mesmo turno ao fim de cada fase e de cada ticket. Com ticket em andamento, guarde também o hash de partida, a costura atual, o commit
  de testes e os arquivos sem commit. Na entrevista, ele guarda os fatos, e o `decisoes.md`, as decisões.
- Vault: ao fim de cada fase, commit no `~/vault/Trabalho` só dos arquivos da tarefa.
- Conflito entre skill do plugin e `CLAUDE.md`: vale o `CLAUDE.md`; diga qual regra.

## Fim

- Diário: uma nota ao fim de cada fase, de cada ticket e do `/pr`. Os passos do ticket são anotados pelo implementador e pelo revisor; confira
  que caíram no bloco certo.
- Ao fechar a tarefa: some a tabela do `confiabilidade.md` e grave o resultado de cada agente (ver apoio), rode a `/retro`, lembre `/esforco-do-dia` e `/task-end` e marque o
  `estado.md` como encerrado (Próximo passo "Nenhum").
