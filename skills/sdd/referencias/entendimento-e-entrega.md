# Parada 2: entendimento e entrega

Objetivo: descobrir como o sistema funciona hoje na área do pedido e, com isso, decidir o que a entrega
precisa de fato. Quem escreve o card não conhece o código: às vezes pede o que já existe, descreve uma
solução no lugar do problema ou esquece um efeito que a mudança traz junto.

## 2a. Como funciona hoje

1. Chamar o `Explore` uma vez por pergunta da 1c, em paralelo, pedindo o fluxo de ponta a ponta. Cada pedido
   leva a pergunta, o limite e o que está fora. Investigar só o que responde às perguntas; pergunta nova passa
   pelo teste de escopo.
2. Conferir no código os trechos que sustentam cada resposta antes de escrevê-la: o que o `Explore` devolve é
   pista.
3. Buscar os chamadores do ponto que vai mudar e classificá-los (`referencias/escopo.md`, Chamadores).
4. Escrever na `spec.md`, seção "Como funciona hoje":
   - a resposta a cada pergunta, com o item do Pronto quando que ela destrava;
   - o fluxo atual em passos com `caminho:linha`, cada um confirmado (trecho lido) ou suposto (deduzido);
   - desenho Mermaid do fluxo quando ele passa por três ou mais componentes, cruza repositórios ou tem
     caminho de decisão (regras do desenho em `referencias/spec-e-plano.md`);
   - os chamadores classificados.
5. Busca que não achou nada não prova ausência: dizer onde e como se procurou. Busca que estourou o tempo é
   repetida na VM antes de concluir.

Em investigação, a tarefa termina aqui: a resposta vai para o topo da `spec.md`.

Ok do usuário: "bate com o que você conhece do sistema?".

## 2b. Pronto quando que vale

1. Classificar cada item da versão do pedido, com a evidência da 2a:

   | Situação | O que acontece |
   |---|---|
   | Necessário | fica como está |
   | Já atendido hoje | sai; a análise diz onde o sistema já faz isso |
   | É solução, não resultado | vira o resultado que a solução buscava |
   | Arriscado ou contraditório | vai para "Em aberto", com o risco, para o usuário decidir |
   | Faltou no pedido | entra como proposta, depois do teste de escopo |

2. Procurar o que falta: efeito da mudança em outro fluxo, tela, relatório ou integração que o pedido não
   cita, e os chamadores que continuam iguais (viram itens "a preservar").
3. Reescrever o Pronto quando da seção Escopo com a versão que vale, no formato da 1b.
4. Logo abaixo, a "Análise do pedido": só o que mudou em relação ao pedido, uma linha por item, com a
   evidência ("Exportação por fila: saiu, porque já existe em `classeExportacao.php:88`"). Escrever de um
   jeito que o usuário consiga repassar a quem pediu.

Na apresentação, o pedido e a versão que vale lado a lado, item por item. Item que saiu ou mudou leva a
evidência na mesma linha: o usuário aprova o corte sabendo o que perde.

Ok do usuário: "essa é a entrega?".

## 2c. Tamanho da entrega

A proposta é montada pelo que o problema exige. O tamanho é só informação.

- Estimativa em dias, com o que a compõe (passos previstos, testes de caracterização, teste em tela), ao lado
  do prazo do card.
- Passou do prazo: informar a diferença e parar aí. Nunca propor cortar item, pular teste ou simplificar o
  desenho para caber. Corte só por decisão do usuário, pelo teste de escopo, registrado em Decisões com o
  que se perde.
- Escopo total contra o limite da 1c, e cada item adiado com destino.

Ok do usuário fecha a parada 2. Commit no vault: `tarefa@<id>: parada 2 aprovada`.
