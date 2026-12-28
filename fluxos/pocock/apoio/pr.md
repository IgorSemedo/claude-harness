# Apoio: PR e integração

Lido pela sessão principal no `/pr`, antes de propor a integração.

## Antes de propor

- Leia as skills de git do repositório (`.claude/skills/` dele) e siga-as. No nexus: `pr-nexus`, `squash-nexus` e `cherry-pick-nexus`.
- Mostre ao Igor a tabela do que foi conferido: item do roteiro e suíte, resultado e commit testado. Compare cada commit com o HEAD: se
  ticket, ajuste ou merge posterior mexeu no que o item cobre, repita o item antes de propor.
- Em cada versão que recebe a mudança, gere de novo o arquivo gerado (página da API, pacote) com a fonte dela, em commit separado, e repita
  a suíte e o essencial da tela.

## Texto

- Siga o padrão dos PRs do time no repositório.
- A descrição cabe em 4000 caracteres, limite do campo do Azure DevOps. Escreva já dentro de 3800 e meça com `len()` antes de entregar.
- Se o `pocock-implantacao` foi chamado na branch inteira, o roteiro de implantação que ele devolve é a base do campo Impacto.
