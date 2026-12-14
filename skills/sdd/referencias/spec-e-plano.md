# Parada 3: spec e plano

Objetivo: dizer como o sistema deve funcionar e como será construído, em passos pequenos que provam o Pronto
quando um item de cada vez. A spec é revisada no 3a e o plano no 3b, cada um no seu momento.

## 3a. Como deve funcionar

Na `spec.md`, seção "Como deve funcionar":

- Cada regra no formato "quando X, o sistema Y", com um caso concreto e dados reais: situação, ação e
  resultado. Regra sem caso concreto é reescrita.
- Cada regra cita o item do Pronto quando que ela atende, pelo nome.
- Só comportamento: o que o usuário, o banco ou a integração observam. Classe, tabela nova e biblioteca ficam
  no plano.
- Desenho Mermaid da versão nova, com o que muda destacado em relação ao "Como funciona hoje".
- Cada decisão tomada aqui vai para Decisões do `estado.md`, com data e porquê; a spec cita a decisão pelo
  nome curto.
- Dúvida que sobra fica em "Em aberto". O 3b só começa com "Em aberto" vazio.

Ok do usuário: "é assim que deve funcionar?".

## 3b. Plano

No `plano.md`, um bloco por passo:

```markdown
## T3 - filtro por fila no total do relatório
Atende: Filtro por fila restringe o total
Muda: `classeRelatorioConsumoTokensIA.php` (montagem do WHERE), tela do filtro
Novos: nenhum
Teste: falha antes porque o total ignora a fila selecionada
Desenho: (Mermaid, quando couber)
```

- Passo pequeno: um commit, um item do Pronto quando (ou parte dele) e uma verificação que dá para rodar.
- `Novos:` lista cada arquivo novo com o motivo, ou "nenhum".
- Tamanho: o plano soma arquivos novos, arquivos alterados e linhas estimadas e compara com os PRs do time no
  mesmo repositório (mediana e p90, medidos no `git log` e guardados em `~/.claude/notas/<repo>.md`). Acima do
  p90, o plano diz por quê e propõe dividir em entregas menores. Arquivo novo e saída do molde vêm listados
  para o ok.
- No legado, os primeiros passos são os testes de caracterização do código que o plano vai mover ou reescrever.
- Refatoração, quando houver, é um passo próprio, declarado, antes do passo que muda comportamento e sem
  mudar comportamento.
- O último passo de mudança em banco, dinheiro, segurança ou vários repositórios é a revisão da branch
  inteira pelo `revisor` com `model: opus`.
- Desenho de arquitetura da solução no topo do `plano.md` quando ela cruza componentes ou repositórios:
  quem chama quem, onde o dado nasce e onde é gravado.

Ok do usuário: "é assim que vamos construir?".

## 3c. Preparação da execução

1. Preencher o Plano do `estado.md`: uma linha por passo, `[ ] T3 - filtro por fila no total do relatório`.
2. Branch com o id da tarefa no nome (`<tipo>/<id>-<resumo>`, no padrão do repositório): é por ele que a lista do hook
   `SessionStart` marca a tarefa como "(branch atual)".
3. Recomendar sessão nova para a execução: o contexto do planejamento não serve mais, e o modelo muda para
   Sonnet.

Ok do usuário fecha a parada 3. Commit no vault: `tarefa@<id>: parada 3 aprovada`.

## Desenhos

Mermaid dentro do `.md`, nunca imagem. Entra quando o fluxo passa por três ou mais componentes, cruza
repositórios ou tem caminho de decisão; mudança num ponto só fica sem desenho.

| Para mostrar | Tipo |
|---|---|
| regra com caminho de decisão | `flowchart` |
| conversa entre tela, classe, banco e serviço | `sequenceDiagram` |
| arquitetura da solução (componentes e repositórios) | `flowchart` com `subgraph` por repositório |

- O texto ao lado explica o motivo e traz o caso concreto; o caminho fica só no desenho, sem narrar caixa
  por caixa.
- Na versão nova, o que muda é destacado (`classDef novo` e `classDef alterado`), para comparar com o
  desenho de hoje.
- Nome de caixa é o nome real no código (classe, tabela, rota), para o desenho servir de mapa.
