# Execução

Objetivo: implementar o plano aprovado um passo por vez, provar cada item do Pronto quando e fechar a
tarefa. Antes de implementar, carregar a skill `padroes-de-codigo`.

## Ciclo de cada passo

1. **Começo.** Reafirmar o objetivo do passo em uma linha e marcar `[~]` no Plano do `estado.md`.
2. **Teste.** Só em passo de risco: item com regra de ramo ou cálculo, dinheiro, permissão, segurança ou
   banco. Tela, texto e ligação entre camadas vão para o roteiro manual. A sessão escreve o teste, seguindo
   `padroes-de-codigo/referencias/testes.md`, a partir do item do Pronto quando e não do desenho do passo:
   - Dado vira a massa de dados, Quando vira a chamada, Então vira a asserção;
   - o valor esperado é o literal do exemplo do item, nunca calculado pelo código que está sendo testado;
   - o nome diz a regra que o teste protege, no padrão de nomes do repositório;
   - suíte, bootstrap e helpers são os que já existem; faltou algum, parar e dizer o que falta.

   Em passo de caracterização, o teste grava o comportamento atual e já passa: fazer a sabotagem de
   `testes.md` (Caracterização vista falhando).
3. **Vermelho.** Rodar só o teste escrito e conferir que falhou pela asserção, não por sintaxe, classe
   inexistente ou massa quebrada. Falha pelo motivo errado: corrigir o teste, nunca o código, e rodar de novo.
   Na parada, o vermelho aparece com o motivo (esperado e obtido).
4. **Implementação.** Só o que o passo do `plano.md` diz, sem mexer no teste depois do vermelho. Refatoração só
   a declarada. Oportunidade nova dentro do limite é anunciada na parada e entra só com o ok do usuário; fora do
   escopo vai para "Adiado".
5. **Verificação.** O `testador` roda o teste do passo e a verificação rápida do repositório; a suíte completa
   roda só no fim da tarefa. Lint e formatador só nos arquivos do diff, com o comando do próprio repositório;
   formatador que reescreve o arquivo inteiro roda em modo de checagem. Aviso que já existia fica; aviso novo,
   em linha que o passo escreveu, é corrigido antes da parada.
6. **Revisão.** Só em passo de banco, dinheiro, segurança ou permissão, e uma vez na branch inteira antes do PR.
   O `revisor` recebe o diff, o objetivo copiado da `spec.md`, o item do Pronto quando, o nome dos testes e a
   instrução: "só o que afeta correção, sem estilo; confira se o teste mudou depois do vermelho e se ele
   falharia com uma implementação errada". Em banco, dinheiro ou segurança, `model: opus`. Conferir cada achado
   no código; achado confirmado é corrigido no mesmo passo, com teste, antes da parada.
7. **Registro.** Commit no repositório, sem pedir, com mensagem no padrão dele e só os arquivos do passo. No
   `estado.md`: o passo como feito com o hash, Onde parou e Próximo passo. Commit no vault.
8. **Parada do passo.** Resultado; evidência numa linha ("vermelho pelo motivo esperado, verde depois ·
   unitária 412 ✓ · revisor: nada"); roteiro de teste manual, quando couber; o hash e a mensagem do commit.
   - "Seguir": o ciclo do passo seguinte no mesmo turno, até a parada dele. Defeito do revisor ou descoberta
     que invalida o plano para antes.
   - Defeito achado no teste do usuário: correção num commit novo, antes do push.

## Roteiro de teste manual

Quando o item tem prova manual ou a mudança aparece em tela:

- uma linha por caso, com o gatilho e a resposta observável;
- o resultado esperado de cada caso, inclusive dos que devem passar normalmente;
- em denylist ou allowlist, dizer de que lado a regra está, porque o valor no banco não revela isso.

## Desvio durante a execução

- Mudança de comportamento: a `spec.md` muda antes do código, e o item do Pronto quando junto.
- Refatoração estrutural: primeiro no código; a spec só é ajustada se citar algo que mudou de nome ou de
  lugar, no mesmo commit.
- Código diverge da spec: vale o código; avisar e corrigir a spec.
- Descoberta que invalida algo aprovado: reabertura (`referencias/escopo.md`).

## Rastreabilidade

O rastro mínimo vem do processo: card no `pedido.md`, regra na `spec.md`, item no plano, teste com o nome da
regra, commit apontado no `estado.md`. Ao desenvolver, avaliar se a área pede mais (log que permita
reconstruir o que aconteceu em produção, ligação do card no commit) e sugerir com o custo. Dentro do escopo
entra no plano com o ok do usuário; fora vira pendência. Não criar rastreio em massa.

## Encerramento

A tarefa está encerrada quando:

1. a suíte completa rodou pelo `testador` e o `revisor` revisou a branch inteira;
2. todo item do Pronto quando foi verificado por execução, com a evidência no `estado.md`;
3. decisão com efeito além da tarefa foi levada, com o ok do usuário, para o CLAUDE.md do repositório ou para
   o vault, nunca para a memória do Claude;
4. todo item adiado tem destino;
5. o `estado.md` diz "concluída" e o vault foi commitado.

Depois disso, os arquivos da tarefa são registro histórico e não são mais atualizados.
