---
name: implement-pocock
description: "Implementa um ticket (ou a spec) do fluxo pocock. Roteiro da skill implement do plugin mattpocock-skills, sem a revisão no fim e invocável pelo modelo, para o agente pocock-implementador."
---

Cópia do roteiro da skill `mattpocock-skills:implement` (que tem `disable-model-invocation` e só o usuário invoca),
sem a trava, para o `pocock-implementador`. Decidido pelo Igor em 16/12/2026. Diferença de propósito desde 23/12/2026: saiu o passo final da
`code-review`, porque quem revisa é o `pocock-revisor`, que não escreveu o código. Não o devolva ao comparar com o plugin. A skill original
continua como está; o hook de início de sessão (`hooks/conferir-implement-pocock.sh`) avisa quando o roteiro do plugin mudar; depois de conferir e ajustar esta cópia, rode `conferir-implement-pocock.sh gravar`.

Implemente o trabalho descrito pelo usuário na spec ou nos tickets.

Se o usuário passar a referência de um ticket, busque-o (e a spec dele, se houver) no issue tracker e diga o título antes de começar. Se a referência for ambígua, pergunte.

Chame a ferramenta Skill com "tdd" onde der, nos pontos de costura combinados.

Rode o typecheck com frequência, testes de um arquivo com frequência, e a suíte completa uma vez no fim.

Ao terminar, commite o trabalho na branch atual. Não revise o próprio trabalho: a revisão é de outro agente.
