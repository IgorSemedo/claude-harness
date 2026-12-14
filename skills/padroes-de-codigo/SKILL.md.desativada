---
name: padroes-de-codigo
description: Padrões para escrever e revisar código em qualquer projeto e stack (SOLID, código limpo, comentários, testes, segurança, reaproveitamento, refatoração controlada). Use antes de escrever, alterar, refatorar ou revisar código de produção ou de teste, em qualquer fluxo de trabalho e em correção que cabe numa frase.
---

# Padrões de código

## Referência

- O código vizinho (o mesmo módulo, os arquivos irmãos da pasta) é o molde da forma: onde o código mora,
  quantas classes e de que tamanho, arrays ou objetos, nomes, idioma do framework e formato de resposta.
- A boa prática de mercado (SOLID, código limpo, testes, segurança) vale dentro desse molde: nome que revela
  intenção, cláusula de guarda, regra sem duplicação, erro explícito. Ela não justifica pasta, camada ou
  tipo que o vizinho não teria.
- Sair do molde só com o ok do usuário, pedido no plano com o motivo e o custo (arquivos e linhas a mais).
  Segurança é a exceção: falha de segurança nunca se copia do vizinho.
- KISS e YAGNI: abstração sem necessidade presente é defeito.

## Quando ler cada referência

| Momento | Ler |
|---|---|
| Antes de escrever ou alterar código de produção | [referencias/desenho.md](referencias/desenho.md) |
| Antes de escrever teste, inclusive de caracterização | [referencias/testes.md](referencias/testes.md) |
| Código que recebe entrada externa, consulta banco, autoriza ação ou lida com segredo | [referencias/seguranca.md](referencias/seguranca.md) |
| Antes de refatorar, ou quando o passo do plano declara refatoração | [referencias/refatoracao.md](referencias/refatoracao.md) |

## Comentários no código

Padrão é não comentar. Nome, função pequena e teste já explicam o "o quê". Comentário serve para o que o
código não consegue dizer sozinho.

- Comentar apenas motivo de decisão, restrição externa ou workaround, este último com referência.
- Uma linha, direta. Se precisar de parágrafo, o lugar é o commit, a spec ou o docblock de API pública.
- Não narrar o que a linha já diz nem repetir a assinatura da função.
- Não deixar código comentado, cabeçalho decorativo nem marcador de seção.
- Preferir extrair função com nome claro a explicar bloco confuso com comentário.
- Em arquivo que comenta menos que este padrão, seguir a densidade do arquivo. Em arquivo que comenta mais,
  não imitar: o padrão vale para o código novo.
- Nunca citar a tarefa no código: nada de `tarefa@165702`, `T3` ou "ver estado.md". Os arquivos da tarefa
  ficam em `~/vault/tarefas/`, fora dos repositórios, e quem lê o código não tem acesso a eles. O comentário
  carrega o motivo por inteiro: em vez de "invertido, ver decisão", escrever "significava permitir e foi
  invertido: ativo significa bloquear". Vale para comentário, docblock, mensagem de log, `.env.example` e
  qualquer arquivo versionado.
