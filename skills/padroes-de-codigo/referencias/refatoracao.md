# Refatoração contínua e controlada

Cada tarefa deixa o código que toca um pouco mais perto da boa prática, sem virar uma refatoração que ninguém
pediu.

- Limite: só na classe ou função que a tarefa já altera por causa do pedido. Arquivo aberto só para leitura
  não conta.
- Declarada no plano antes de executar, com o que muda e por quê, num passo próprio, antes do passo que muda
  comportamento. Nunca aparece no diff sem aviso.
- Passos pequenos, cada um com os testes verdes. Sem teste cobrindo o trecho, a caracterização vem primeiro.
- Sem mudar contrato público: assinatura, formato de retorno, schema, endpoint, evento ou mensagem.
- Padrão melhor convivendo com o antigo no mesmo módulo é aceito quando declarado como padrão-alvo, com o
  antigo registrado como pendência para migrar nas próximas tarefas. Dois jeitos sem padrão-alvo, não.
- Fora do limite (regra espalhada em outros arquivos, mudança de contrato, classe que a tarefa não altera):
  vira pendência com o motivo e o local, e só se refatora com aprovação do usuário.
