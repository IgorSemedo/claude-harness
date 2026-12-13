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
- [ ] `~/projetos` só com montagens SSHFS: tirar de lá `claude/` (dossiês) e `ferramentas/`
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
