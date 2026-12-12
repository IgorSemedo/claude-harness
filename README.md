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

## Próximos passos

- [x] `CLAUDE.md` global
- [x] `settings.json`: permissões e hooks (guard-bash, format, notificação)
- [ ] skill `mapear-projeto`: ajustar para rodar comandos na VM via ssh e focar nos satélites
  (nexus e monitoria já têm CLAUDE.md do time)
- [ ] subagente `revisor`
- [ ] Camada de ambiente: migrar `~/.claude-config/ambientes/selbetti` (CLAUDE.md e MAPA.md),
  revisada ponto a ponto, e reapontar os links de `~/projetos`
- [ ] Criar o vault de docs (pasta própria fora do `~/.claude`, git separado, ex.: `~/vault`)
  e dividir o MAPA.md e o CLAUDE.md de ambiente: regras no harness, descrição no vault
- [ ] Migrar do `~/.claude-config` o que ainda vale (preferências do CLAUDE.md global, agents,
  hooks, skills), sem duplicar as skills que já estão nos repositórios do time
- [ ] Corrigir no guia publicado a premissa de que os projetos não têm harness
