# Apoio: spec e tickets

Lido pela sessão principal no `/to-spec` e no `/to-tickets`.

## Formato

- A spec é `spec.md` na pasta da tarefa.
- Um arquivo por ticket, `issues/<NN>-<slug>.md`, numerado a partir de `01` na ordem de dependência. No topo: `Blocked by:`, `Status:`,
  `Categoria:` e `Costura:`. No fim, a conversa em `## Comments`.
- "Publicar no issue tracker" é criar o arquivo nessa pasta; "buscar o ticket" é ler o arquivo pelo caminho ou número.
- Tickets verticais e pequenos, cada um do tamanho de um PR do time. O que passar disso é dividido.
- `Categoria:` é uma ou mais entre regra (lógica e banco), tela, implantação (script, migração, cron, `diffBD`) e relatório.

## Costura

Costura é o ponto por onde o teste entra. A spec diz o que testar em cada uma; o ticket diz o nome, aprovado antes de o código existir.

- `Costura:` lista, uma por linha: classe e método, o que recebe, o que devolve ou recusa, e se usa banco. Exemplo:
  `LimiteAgenteIA::garantirUso`: recebe agente, atendimento e origem; não devolve nada ou recusa com o erro de limite. Com banco.
- Cada teste da costura leva uma linha: o defeito que pega e, se usa banco, como fica isolado. Sem defeito plausível, ou se outro teste já o
  pega, ele não entra.
- A sessão principal define, lendo o código vizinho. O Igor aprova junto com o ticket. Cada costura vira uma rodada de teste e código.
- Tem costura o que tem ramo, cálculo, dinheiro, permissão, segurança ou banco. Ticket só de tela, texto ou ligação entre camadas leva
  `Costura: nenhuma`, e a prova é o roteiro manual.
- Costura que não serve na prática: a sessão principal ajusta o ticket. Se mudar contrato público (API, tela, outro repositório), o Igor decide.

## Critério de aceite

- Todo ticket traz critérios observáveis, cada um com um exemplo concreto (dado, quando, então) tirado do card ou da spec.
  Descreve resultado, nunca solução.
- Ticket que toca banco, implantação ou tela traz também:
  - prontidão de produção: implantação pelo `diffBD` ou `migrate` numa instalação existente, volume, falha, réplica;
  - experiência: a tela usada de verdade.
  Motivo: 3 dos 4 defeitos que escaparam na 168914 estavam aí, sem critério.
- Critério que vale para várias telas nomeia as que têm layout diferente, onde será conferido. Usar o mesmo template não torna duas telas
  iguais: na 168914 o "×" do banner só ficava coberto nas telas de relatório.
- Cada critério diz como será conferido: nome do teste automatizado, item do roteiro manual ou checagem de tela. A caixa só é marcada
  com essa evidência.

## Cobertura

Antes de pedir o ok do Igor, mostre a tabela decisão da spec para ticket, com a verificação de cada critério. Voltam para ajuste:
decisão sem ticket, ticket sem decisão que o justifique e critério sem verificação.

## Premissa não validada

Dúvida aberta com a PO entra na spec como "Premissa não validada". O ticket que depende dela leva a mesma marca e o nome da dúvida.
