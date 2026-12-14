# Desenho e código limpo

## Antes de criar arquivo, classe ou função

Parar no primeiro degrau que resolve:

1. Precisa existir? O pedido funciona sem isso?
2. Já existe no projeto? Usar do jeito que o código ao redor usa.
3. Cabe no arquivo ou na classe que já trata do assunto? Um método a mais ali.
4. Só então uma unidade nova, com a forma das irmãs (mesma pasta, tamanho parecido).

## Desenho (SOLID e orientação a objetos)

- Cada regra de negócio tem um dono (classe, módulo ou função). Antes de escrever, procurar onde a regra já
  mora e usar esse lugar. Se está espalhada, usar o lugar mais chamado e apontar os outros como pendência.
  Nunca criar mais uma cópia.
- Responsabilidade única: decidir, validar e gravar ficam em métodos separados dentro da classe. Classe nova
  só quando o vizinho separaria.
- Aberto para extensão: variação por tipo que cresce a cada demanda pede um lugar central (mapa ou tabela de
  configuração), não mais um `if` por tipo em cada fluxo. Classe por tipo só quando cada tipo tem
  comportamento próprio, não só dados diferentes.
- Subtipo cumpre o contrato do tipo base. Herança só para "é um" de verdade; o resto é composição.
- Interface pequena, do tamanho do que quem a usa precisa.
- Dependência aponta da entrada para a regra: o ponto de entrada (rota, comando, fila, evento, tela) chama a
  regra, e a regra não conhece quem a chama. Entidade de dados não dispara serviço, fila nem chamada externa.
- Dependências entram por construtor ou parâmetro. Interface só com mais de uma implementação ou quando o
  teste precisa trocar algo que a injeção do projeto não troca.
- Encapsulamento: estado muda por método com nome de negócio, não por atribuição espalhada.
- Dado que circula entre unidades segue o vizinho: se ele usa array, array com as chaves descritas no
  docblock. Tipo próprio só onde o vizinho já tem tipos assim.
- Em código sem classes, "classe" se lê como módulo ou função dona.

## Código limpo

- Nome revela intenção. Sem abreviação nem nome genérico (`dados`, `aux`, `processa`).
- Função pequena, num só nível de abstração e com poucos parâmetros. Parâmetro booleano que muda o
  comportamento vira duas funções.
- Cláusula de guarda no lugar de `if` aninhado.
- Sem número ou texto mágico: constante ou enum com nome.
- Regra de negócio não se duplica. Semelhança só de forma pode esperar a terceira ocorrência.
- Erro explícito: exceção com contexto ou retorno tipado, nunca falha engolida em silêncio.
- Sem código morto nem comentado.

## Reaproveitamento

- Antes de escrever código novo, procurar no repositório helper, componente ou padrão que já resolva o
  problema. Reaproveitar o que segue as práticas acima; o que fere não se copia.
- Em correção de bug, corrigir a causa uma vez, no código compartilhado. Quem mais chama esse código já foi
  levantado e classificado na 2a da `sdd`; fora da `sdd`, levantar antes de editar.
