# Execução

Objetivo: implementar o plano aprovado um passo por vez, provar cada item do Pronto quando e fechar a
tarefa. Antes de implementar, carregar a skill `padroes-de-codigo`.

## Ciclo de cada passo

1. **Começo.** Reafirmar o objetivo do passo em uma linha e marcar `[~]` no Plano do `estado.md`.
2. **Teste.** Chamar o `escritor-testes` com:
   - o item do Pronto quando copiado literalmente da `spec.md`, com o exemplo e os dados;
   - o lugar do teste (arquivo ou pasta, classe) e a convenção de testes do repositório (CLAUDE.md dele);
   - nunca o `plano.md` nem a ideia de implementação: o teste nasce da spec, não da solução.

   Em passo de caracterização, o pedido é outro: gravar o comportamento atual, e o teste já passa.
3. **Conferência do teste.** O retorno traz o nome do teste, o motivo da falha e o valor esperado. Conferir:
   - falhou pelo comportamento (a asserção), não por sintaxe, classe inexistente ou massa de dados quebrada;
   - o valor esperado é o literal do exemplo, nunca calculado pelo próprio código;
   - o nome diz a regra que o teste protege.

   Se algo falhar, devolver uma vez com o motivo. Falhou de novo: parar e trazer ao usuário.
4. **Implementação.** Só o que o passo do `plano.md` diz, sem mexer no teste. Refatoração só a declarada.
   Oportunidade nova dentro do limite é anunciada na parada e entra só com o ok do usuário; fora do escopo vai
   para "Adiado".
5. **Verificação.** O `testador` roda o teste do passo e a verificação rápida do repositório. Lint e
   formatador só nos arquivos do diff, com o comando do próprio repositório; formatador que reescreve o
   arquivo inteiro roda em modo de checagem. Aviso que já existia fica; aviso novo, em linha que o passo
   escreveu, é corrigido antes da parada.
6. **Revisão.** O `revisor` recebe o diff do passo, o objetivo copiado da `spec.md`, o item do Pronto quando, o
   nome dos testes que o `escritor-testes` entregou e a instrução: "só o que afeta correção, sem estilo; confira se o teste mudou depois do vermelho e se ele
   falharia com uma implementação errada". Em banco, dinheiro ou segurança, `model: opus`. Conferir cada
   achado no código; achado confirmado é corrigido no mesmo passo, com teste, antes da parada.
7. **Registro.** No `estado.md`: o passo como feito aguardando commit, Onde parou e Próximo passo. Commit no
   vault.
8. **Parada do passo.** Resultado; evidência numa linha ("vermelho pelo motivo esperado, verde depois ·
   unitária 412 ✓ · revisor: nada"); roteiro de teste manual, quando couber; a mensagem de commit no padrão
   do repositório.
   - "Commitar": commit no repositório, hash no Plano do `estado.md`, commit no vault.
   - "Commitar e seguir": o mesmo e o ciclo do passo seguinte no mesmo turno, até a parada dele. Defeito do
     revisor ou descoberta que invalida o plano para antes.
   - "Vou testar antes": o commit espera o teste do usuário.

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

1. todo item do Pronto quando foi verificado por execução, com a evidência no `estado.md`;
2. decisão com efeito além da tarefa foi levada, com o ok do usuário, para o CLAUDE.md do repositório ou para
   o vault, nunca para a memória do Claude;
3. todo item adiado tem destino;
4. o `estado.md` diz "concluída" e o vault foi commitado.

Depois disso, os arquivos da tarefa são registro histórico e não são mais atualizados.
