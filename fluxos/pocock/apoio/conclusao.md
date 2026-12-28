# Apoio: texto de conclusão do card

Lido pela sessão principal depois da integração, antes de encerrar a tarefa.

Escreva em `conclusao-card.md`, na pasta da tarefa. O Igor revisa, e a publicação no card só acontece quando ele pedir. Quem lê é PO, gestão e a
equipe de homologação: use o vocabulário do produto, sem arquivo, classe nem hash. Modelo aprovado: o da tarefa 170417.

Nesta ordem:

1. Menções, na primeira linha: Julia e Mauricio, salvo se o Igor disser outros nomes. O formato `@<id>` e os ids estão no comentário dele de
   23/12/2026 no card 168914. Publicado em Markdown pela integração, o id vira nome e alerta a pessoa.
2. Situação, numa frase: onde foi integrado, com os PRs, e o que falta.
3. O que foi entregue.
4. Defeitos antigos corrigidos junto, se houver. Cada um com título e três linhas:
   - Como deve ser: o comportamento certo, inclusive o que já estava certo e continua.
   - Problema: o que saía errado, com um exemplo de dado ou data tirado das provas.
   - Correção: como ficou, com o mesmo exemplo, e o que ela não recupera.
5. Atenção: o que o cliente vai notar de diferente.
6. O que foi testado, dizendo em qual versão.
7. O que não foi testado.
8. Para a homologação: passos numerados, com dados e resultado esperado. Primeiro o que só dá para fazer antes de atualizar o ambiente.

Depois de publicar, confira se as menções viraram nome e lembre o Igor do que ele trata com o PO: o card de homologação e se o card de
desenvolvimento pode ser finalizado antes dela.
