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
5. `/implement` por ticket, com `/clear` entre eles. Os comandos do plugin aparecem como
   `/mattpocock-skills:<skill>`.
6. Revisão: o `/implement` chama a `code-review` do plugin. O Claude Code tem um `/code-review` nativo com o
   mesmo nome; ao revisar, diga qual das duas rodou.
7. PR: a versão do plugin no diretório do app (1.2.3) não traz `pr`, `retro` nem `implement-spec`. O texto do PR
   segue o padrão dos PRs do time no repositório (veja os últimos), e a retrospectiva é uma conversa ao fim da
   tarefa, só se eu pedir.

Tarefa pequena (cabe numa sessão, um PR): pode pular `/to-spec` e `/to-tickets` e ir de `/grill-with-docs`
direto a `/implement`, como a `ask-matt` prevê. Diga quando recomendar isso.

## Agent skills

Configuração que o `/setup-matt-pocock-skills` gravaria no repositório. Não rode o setup: os repositórios do
time não recebem arquivo de harness, e esta seção substitui o que ele gravaria.

### Issue tracker

Markdown local, fora do repositório, no vault: `~/vault/tarefas/<repo>/<card>-<slug>/`.

- A spec é `spec.md` nessa pasta.
- Um arquivo por ticket em `issues/<NN>-<slug>.md`, numerados a partir de `01` na ordem de dependência, com
  `Blocked by:` e `Status:` no topo e conversa em `## Comments` no fim.
- "Publicar no issue tracker" é criar o arquivo nessa pasta; "buscar o ticket" é ler o arquivo pelo caminho
  ou número que eu passar.
- `<card>` é o número do card do Azure DevOps; sem card, só `<slug>`.
- Nunca grave `.scratch/` nem nada disso dentro do repositório.

### Triage labels

Não configurado: o `/triage` não é usado neste fluxo.

### Domain docs

Single-context, fora do repositório: `~/vault/tarefas/<repo>/GLOSSARY.md` e `~/vault/tarefas/<repo>/adr/`.
Se o repositório já tiver `GLOSSARY.md` ou `docs/adr/` próprios, leia-os também, mas grave só no vault.

## Adaptações ao CLAUDE.md

- Teste: a `tdd` vale onde a regra tem ramo, cálculo, dinheiro, permissão, segurança ou banco. Tela, texto e
  ligação entre camadas ficam no roteiro manual. Teste na estrutura que o repositório já tem.
- Commit: o `/implement` commita na branch atual ao fim do ticket; vale, com stage só dos arquivos da mudança.
  Push e PR são meus.
- Vault: ao fim de cada fase, commit no `~/vault` só dos arquivos da tarefa.
- Tamanho: ticket que passar do tamanho de PR do time volta para o `/to-tickets` dividir.
- Conflito entre uma skill do plugin e o `CLAUDE.md`: vale o `CLAUDE.md`; diga qual regra.
