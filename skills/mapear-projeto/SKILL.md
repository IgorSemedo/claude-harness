---
name: mapear-projeto
description: Mapeia um repositório que não tem harness (stack, comandos reais de instalar/rodar/testar/lint/typecheck, convenções, armadilhas) e salva uma nota pessoal em ~/.claude/notas/<repo>.md, fora do repositório. Use ao começar a trabalhar num projeto sem nota, quando não souber como rodar ou testar o projeto, ou quando o usuário pedir para mapear ou atualizar a nota de um repo.
---
# Mapear projeto

Objetivo: uma nota curta e verificada que permita trabalhar no repo sem adivinhar comandos.
Não crie nem altere nenhum arquivo dentro do repositório.

## 1. Identificar o repo
- Nome: `basename "$(git rev-parse --show-toplevel)"`.
- Se `~/.claude/notas/<repo>.md` já existir, leia e trate esta execução como atualização:
  mantenha o que continua certo, corrija o que mudou.

## 2. Ler as fontes, nesta ordem
1. README e docs de contribuição (CONTRIBUTING, docs/).
2. Manifestos: package.json (scripts, packageManager, lockfile), pyproject.toml / requirements,
   go.mod, pom.xml / build.gradle, Cargo.toml, Makefile, Taskfile, justfile.
3. CI (.github/workflows, .gitlab-ci.yml, Jenkinsfile): é a fonte mais confiável de como
   o time realmente instala, testa e faz lint.
4. docker-compose / Dockerfile, .env.example (nunca leia .env), configs de lint e formatação.

## 3. Descobrir os comandos reais
Para cada um, anote o comando exato: instalar dependências, rodar localmente,
testar tudo, testar um único arquivo ou teste, lint, formatação, typecheck, build.
- Rode o teste mais rápido (um arquivo ou um teste) para confirmar que funciona.
- Não rode nada que instale pacotes, suba serviços, altere banco ou demore muito
  sem perguntar ao usuário.
- Marque cada comando como `verificado` ou `não verificado`.

## 4. Observar convenções
- Estrutura de pastas e onde ficam os testes.
- Nomenclatura e estilo de testes (olhe 2 ou 3 testes existentes).
- Padrão de commits: `git log --oneline -20`. Branch principal e padrão de nomes de branch.
- Formatador e linter que o time de fato usa.

## 5. Escrever a nota
Arquivo `~/.claude/notas/<repo>.md`, no máximo 60 linhas, neste formato:

```markdown
# <repo>
Atualizado em <AAAA-MM-DD>

## Stack
<linguagem, framework, versão, gerenciador de pacotes>

## Comandos
| Para | Comando | Status |
|---|---|---|
| Testar um arquivo | ... | verificado |

## Convenções
- ...

## Armadilhas
- <o que quebra fácil, serviços necessários, variáveis de ambiente, passos não óbvios>
```

## 6. Relatar
Mostre ao usuário um resumo da nota e liste explicitamente o que não conseguiu verificar.
