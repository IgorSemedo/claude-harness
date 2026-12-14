# Parada 1: enquadramento

Objetivo: combinar com o usuário qual é o problema, como se prova que ele foi resolvido e até onde a solução
pode ir, antes de investigar. Investigação sem esse limite produz inventários de dezenas de pontos e specs
que valem "para todo o sistema".

Nesta parada, no máximo cinco consultas ao código (cada busca ou leitura num repositório conta uma), só para
localizar o fluxo e dar tamanho ao limite. Ler o card, o vault e os anexos não conta. O que as consultas
acharam entra como ponto de partida das perguntas da 1c, nunca como fato: busca curta que não acha nada não
prova ausência.

## 1a. Entendimento do pedido

1. Criar a pasta da tarefa e o `pedido.md` a partir de `modelos/`, com o pedido exatamente como chegou:
   texto do card, mensagens e anexos descritos. Nunca editar depois.
2. Escrever o topo da `spec.md`: o problema em até três frases, nas palavras do pedido: o que está errado ou
   falta, para quem e em que situação. Pedido como "rever o módulo X" ou "padronizar Y" não tem fim:
   perguntar qual situação concreta o motivou.
3. Classificar a trilha e dizer o motivo.
4. Criar o `estado.md` a partir de `modelos/`, com o Objetivo e o Plano das paradas.

Ok do usuário: "entendi certo?".

## 1b. Pronto quando

O Pronto quando é o eixo da tarefa: o plano cita o item que cada passo atende, o `escritor-testes` escreve o
teste a partir dele, o `revisor` compara o diff com ele e a entrega só fecha quando cada item foi verificado.
Item fraco aqui enfraquece tudo depois.

Cada item, na seção Escopo da `spec.md`:

```markdown
### Filtro por fila restringe o total
Dado: período de 01/12 a 07/12, filas "Suporte" e "Vendas" com consumo
Quando: o usuário filtra pela fila "Suporte"
Então: o total mostra só o consumo da "Suporte" (1.200 tokens, não 3.400)
Prova: teste automatizado
```

- **Nome curto**, pelo qual o item é citado no plano, no chat e pelos subagentes. Nunca número sozinho.
- **Dado, Quando, Então**, com exemplo e dados concretos. O Então é observável: o que aparece na tela, no
  banco ou na resposta. Palavra vaga ("correto", "rápido", "como antes") não entra.
- **Resultado, não solução.** "O total mostra só a fila filtrada" é resultado; "criar parâmetro na query" é
  solução.
- **Prova declarada:** teste automatizado ou roteiro manual. Item sem prova possível é reescrito.
- **Cobertura:** o caso principal. Borda (período vazio, fila sem consumo), erro ou permissão só quando o
  item tiver esse risco, dito no próprio item.
- **A preservar também é item:** "o relatório sem filtro continua mostrando o total geral". Vira teste de
  caracterização só se um passo mexe no código que o garante. Se não, fica no roteiro manual.
- Aqui fica a versão do pedido, sem julgamento. A versão que vale sai da 2b, depois de ler o código.

Ok do usuário: "é isso que prova a entrega?".

## 1c. Limite e perguntas

Na seção Escopo da `spec.md`:

- **Limite:** o máximo que o problema merece, em fluxos e repositórios, em termos que o usuário julga ("chat
  e WhatsApp, dois repositórios"). Quando a solução não cabe, muda a solução; o limite só muda por decisão
  dele. Dias não entram aqui: com cinco consultas, qualquer número é chute.
- **Dentro e Fora:** tabela. Fora nomeia o vizinho óbvio ("voz e URA", "filtro por fila"): o que não está
  escrito entra por inércia.
- **Adiado:** só existe com item, cada um com destino e motivo.

Na seção "Em aberto": de três a sete perguntas para a investigação, cada uma ligada ao item do Pronto quando
que ela destrava, pelo nome ("destrava: Filtro por fila restringe o total"). Elas são o roteiro e o limite da
2a: o `Explore` recebe uma por chamada.

Ok do usuário fecha a parada 1. Commit no vault: `tarefa@<id>: parada 1 aprovada`.
