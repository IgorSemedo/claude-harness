# Apoio: registro de confiabilidade e escada

Lido pela sessão principal ao registrar um evento, quando aparece um defeito e ao fechar a tarefa.

## Registro

`confiabilidade.md` na pasta da tarefa, fora do `estado.md`. Uma linha por evento, no mesmo turno, com as colunas: quando, ticket, tipo,
etapa que pegou, lente, commit.

- Tipo: decisão (o Igor decidiu algo que só ele podia), mecânica (o Igor fez algo que o harness poderia ter feito) ou defeito (algo
  errado achado depois que o implementador deu o ticket por pronto).
- Etapa: testes do ticket, conferência antes da revisão, revisão, outro agente (com o nome), aceite pelo diff, checagem de tela, gate manual, Igor, PR do time
  ou depois do merge.
- Lente, só para defeito: integridade funcional, prontidão de produção, adequação ao problema ou experiência.

Ao fechar a tarefa: some a tabela numa linha, some os achados da revisão em outra (ex.: 12 achados: 7 corrigidos, 2 descartados, 3 falsos
alarmes) e peça ao Igor para conferir a classificação. Intervenção mecânica que aparecer duas vezes vira proposta de automação.

Grave também uma linha por agente chamado na tarefa: quantas vezes rodou, achados confirmados, falsos alarmes e o que ele deixou passar
(defeito do assunto dele achado depois por outra etapa). É o que decide se o agente fica, sai ou sobe para o nível global.

## Escada de confiança

Quanto a sessão principal faz sem o Igor depende da categoria do ticket. Vale o degrau mais baixo entre as categorias dele.

| Degrau | A sessão principal faz sozinha | O Igor ainda faz |
|---|---|---|
| 0 | conduz o ticket que ele dispara, ou o intervalo que ele pede (Lote) | dispara cada fase e cada ticket, aprova spec e tickets, gate manual inteiro, revisa antes do PR |
| 1 | encadeia os tickets desbloqueados da categoria, com as travas do Lote | aprova spec e tickets, gate manual inteiro |
| 2 | tira do gate manual o que a checagem de tela e os testes já conferiram | aprova spec e tickets, o resto do gate |
| 3 | segue do `/to-tickets` ao `/implement` se a tabela de cobertura fechar sem lacuna | aprova a spec, revisa o PR |

O degrau atual fica no `fluxo.md`. Mudar exige o ok do Igor, registrado nas Decisões do README do harness.

- Ticket limpo: nenhum defeito dele com etapa gate manual, Igor, PR do time ou depois do merge. Defeito pego antes disso não conta contra:
  é o harness contendo.
- Subida: 5 tickets limpos seguidos na categoria desde a última mudança de degrau (ponto de partida, sem medição). A contagem
  começa do zero na troca para este fluxo, em 23/12/2026: ticket feito no processo anterior não conta. Ao fechar a tarefa,
  conte por categoria, lendo o `confiabilidade.md` e a `Categoria:` dos tickets das tarefas desde essa mudança, e proponha.
- Descida: defeito pego no gate manual, pelo Igor ou depois zera a contagem e desce a categoria um degrau, na hora. Avise e proponha a
  mudança no `fluxo.md`.
- Teto: degrau 1, até os agentes que cobrem a categoria estarem em uso e terem passado no teste com o defeito conhecido.

| Categoria | Agentes que liberam o degrau 2 em diante |
|---|---|
| tela | `pocock-tela` e `pocock-qa` |
| implantação | `pocock-implantacao` |
| regra | `pocock-revisor` e `pocock-regressao` |
| relatório | `pocock-revisor` e `pocock-tela` |
