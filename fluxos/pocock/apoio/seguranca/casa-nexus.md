# Ficha da casa: nexus

Fonte: código da `origin/master` lido em 22/12/2026. O código manda: se o trecho mudou, vale o que está lá.

**Usar quando:** o repositório é o nexus. Vale junto com as outras fichas.

## Como a casa protege, e onde a proteção acaba

- **SQL não tem consulta parametrizada.** O padrão é texto entre aspas com `Seguranca::protegeString()` e número com `(int)`.
  `protegeString` só dobra a aspa simples. Não protege valor usado sem aspas (número, nome de coluna, `ORDER BY`, `LIMIT`, item de
  `IN`) e depende de `standard_conforming_strings = on` no banco.
- **`Util::pegaAtributoDoRequest()` já aplica `protegeString`**, a menos que o quarto parâmetro seja `false`. Aspa concatenada
  depois dele não é achado. Proteger de novo dobra a aspa e estraga o dado.
- **Entram sem essa proteção:** `Util::pegaParamsDoRequest()` (é o `$params` das ações do controle), `$_POST`, `$_GET`, `$_REQUEST`,
  corpo JSON, dado do token, valor vindo de API externa e valor lido do banco e usado em outro SQL.
- **Objeto preenchido pelo pedido:** o construtor das classes `bdFacil` (`classebdFacil.php`, `inicializaBDF`) aceita, no lugar do id,
  um texto especial que carrega todas as colunas a partir do `$_REQUEST`. Id de fora que chega ao construtor sem `(int)` deixa quem
  pede gravar qualquer campo da tabela, inclusive o que uma trava da ação protege. Conferir `$id <= 0` não barra texto.
- **HTML:** `XSS::protegeStoredXSS` só tira a tag `script`, e em lista (array) não altera nada. `XSS::protegeReflectedXSS` devolve o
  texto intacto quando ele contém certos marcadores (`whiteList`: `@`, `=>`, `<small>` e outros). O Smarty está sem escape automático:
  variável em `.tpl` sai crua sem `|escape`. Nos relatórios, coluna sem `renderizador` vai para a tela como HTML
  (`RelatorioDataTable.js`).
- **Shell:** `Seguranca::protegeStringShell()` já devolve entre aspas. Em comando remoto por `Util::executaComando` não basta:
  o nome passa antes por `Seguranca::validaNomeArquivo()`. Para o Asterisk existe `protegeStringAMI`.
- **CSRF:** `www/controle.php` chama `Util::csrfVerificar()`, que só registra no log quando `CSRF_ENFORCE` está desligado.
  A chamada só acontece em POST, e a ação também aceita GET: com o cookie em `SameSite=Lax`, um link basta.

## Quem pode o quê

- `www/controle.php` cobra a sessão, e `Controle::executaRequisicao` despacha para a ação pedida. Nesse caminho não há conferência
  de permissão por ação: ou a própria ação confere, ou qualquer usuário com sessão a executa.
- `acesso` e `modo` no `<Modulo>.xml` decidem o menu. Esconder o menu não protege a ação, o `www/ajax` nem a API.
- Conferências que existem: `Sessao::ehSuperAdmin()`, `ehAdmin()`, `ehAdminLocal()`, `Usuario::temFunc()` e
  `Usuario::checkPermissao(menu, permissao)`.
- Cada arquivo de `www/ajax` e `www/servicos` é uma entrada própria: confira se restaura a sessão e se cobra a permissão.
- O app do agente tem rotas próprias, com `AuthMiddleware`. Confira se a rota nova está dentro do grupo protegido.

## O que perguntar

1. A ação nova grava preço, limite, chave ou permissão? Que linha impede um agente ou supervisor de chamá-la direto?
2. O valor de fora entra no SQL sem aspas, ou por um dos caminhos sem proteção?
3. O que a tela esconde ou limita também é recusado no servidor?
4. Todo id de fora vira inteiro antes do construtor? A ação que altera dado sensível recusa GET?
