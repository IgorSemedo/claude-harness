# Testes

Onde o repositório tem estrutura de teste, todo comportamento novo ou corrigido nasce de um teste que falha
pelo motivo esperado, não por erro de sintaxe ou de montagem. Na `sdd`, quem escreve é o `escritor-testes`,
a partir do item do Pronto quando; fora dela, a mesma regra vale para quem escrever.

## Quanto testar

- Teste automatizado para o que pode errar em silêncio: regra de negócio com ramo ou cálculo, dinheiro,
  permissão, segurança e o que grava no banco. Tela, texto, ligação entre camadas e configuração simples
  ficam no roteiro manual.
- Por item do Pronto quando: o caso do exemplo. Borda, erro e permissão só quando o item declara esse risco.
- A estrutura de teste é a do vizinho: suíte, bootstrap, massa de dados e helpers que já existem. Suíte,
  bootstrap ou trait novos são saída do molde e pedem ok no plano.
- Tamanho: o plano estima as linhas de teste e compara a razão teste/produção com os PRs do time que têm
  teste (na nota do repositório). Acima da maior razão do time, diz por quê.

## Casos

- Cada valor de teste tem motivo. Valores distintos entre campos (quantidade 3, preço 7, desconto 2, nunca
  tudo 1), para que a troca de um campo pelo outro faça o teste falhar.
- Valor esperado é literal, vindo do exemplo da regra, nunca calculado chamando o código testado.

## Antes de mover ou reescrever código existente

- Conferir, linha a linha, se os testes atuais cobrem cada efeito do trecho (o que grava, o que devolve, o
  que dispara) e mostrar essa tabela de efeitos na conversa.
- O que faltar vira teste de caracterização, que passa antes e depois da mudança sem ser alterado.

## Caracterização vista falhando

Teste de caracterização nasce verde, então só prova algo depois de visto falhando. Quem escreveu o teste faz
a sabotagem, porque sabe o que ele afirma e qual linha quebrar:

1. Confirmar que o arquivo de produção está limpo no git (`git diff --quiet <arquivo>`). Com mudança não
   commitada, não sabotar e avisar: restaurar apagaria trabalho que não é seu.
2. Alterar uma linha que o teste deve pegar.
3. Rodar e ver o teste falhar pelo motivo certo.
4. Restaurar com `git checkout -- <arquivo>`.
5. Confirmar de novo com `git diff --quiet <arquivo>` e relatar a linha sabotada e a falha obtida. Arquivo
   que não voltou ao estado do git é relatado como tal, primeiro.

## Sem estrutura de teste

- Front com estrutura de teste segue a mesma regra. Roteiro manual complementa, não substitui.
- Repositório sem estrutura de teste: dizer isso no plano e propor roteiro manual. Criar a estrutura só com
  aprovação do usuário.
