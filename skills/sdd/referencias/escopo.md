# Escopo

O escopo cresce um item razoável de cada vez, e cada inclusão parece pequena. Por isso o total fica visível
na seção Escopo da `spec.md`, e todo item novo passa pelo teste abaixo, venha de mim ou do usuário.

## Teste de escopo

Antes de propor ou aceitar um item novo, responder na conversa:

1. **Qual item do Pronto quando falha sem ele?** Nenhum: o item vai para "Adiado", mesmo que tenha a mesma
   causa.
2. **É problema novo ou algo com que o cliente já convive?** Já existente e fora do pedido: adiado.
3. **Quanto soma em fluxos e repositórios, e o total ainda cabe no limite?** Não cabe: parar e oferecer
   cortar outra coisa, separar em outra tarefa ou ampliar o limite. Ampliar é decisão do usuário: o Limite é
   reescrito no lugar e a decisão entra em Decisões do `estado.md`, com o porquê.

Exceção: requisito de segurança ou autorização que o pedido esqueceu (dado visível a quem não pode ver) não
vai para "Adiado" pela primeira pergunta. Entra como proposta, com o custo da terceira, porque a falta dele é
defeito e não melhoria.

Refatoração não passa pelo teste: entra declarada no plano, separada da mudança de comportamento, e o custo
dela conta no total.

Item adiado tem destino: outra tarefa, pendência em `~/vault/tarefas/pendencias.md` ou descartado, com o
motivo em poucas palavras.

## Chamadores do ponto alterado

Corrigir no ponto por onde todos passam costuma ser o menor diff, e muda o comportamento de todos eles. Na 2a,
buscar no código quem chama o ponto que vai mudar, inclusive por caminho indireto (SQL em string, chamada
dinâmica, include condicional), e classificar cada chamador:

- muda porque o pedido pede;
- continua igual: vira item "a preservar" do Pronto quando, com teste;
- muda sem ter sido pedido: decisão do usuário, antes da spec.

## Sinais de desvio

Qualquer um destes significa parar, voltar à seção Escopo e mostrar o total contra o limite:

- vou propor algo "já que estamos aqui" ou "porque é a mesma causa";
- uma regra da spec vale "para todo o sistema";
- a investigação lê fluxos que nenhuma pergunta da 1c cita;
- uma decisão se apoia em "padronizar" ou "consistência", sem custo;
- a mesma parada vai ser reaberta pela segunda vez;
- o usuário diz que está indo longe, que não entendeu ou que perdeu a confiança.

| Desculpa | Realidade |
|---|---|
| "É a mesma causa, então é o mesmo escopo" | O pedido define o escopo. Outro sintoma da mesma causa é adiado ou vira outra tarefa. |
| "O usuário aprovou cada item" | Aprovou sem ver o total. Mostrar o acumulado antes da próxima inclusão. |
| "Padronizar tudo evita bug no futuro" | Bug hipotético não é pedido. Adiado. |
| "Só mais uma investigação para ter certeza" | Investigar o que responde às perguntas da 1c. Pergunta nova passa pelo teste. |
| "O prazo do card não comporta, então simplifico" | O prazo não molda a proposta. Informar a diferença e deixar a decisão com o usuário. |

## Reabertura

Descoberta que invalida algo aprovado reabre o subpasso correspondente antes de o trabalho continuar:

1. dizer o que foi descoberto, com a evidência, e qual subpasso reabre;
2. reescrever no lugar o que muda (`spec.md` ou `plano.md`);
3. no `estado.md`, o passo afetado volta para `[ ]` ou ganha um passo de correção; uma linha em Decisões diz o
   que reabriu e por quê; a abordagem descartada vai para "Não fazer".

Na segunda reabertura do mesmo subpasso, fazer antes uma revisão de escopo: o que entrou desde o
enquadramento, o que pode ser cortado e se o caso é enquadrar de novo.
