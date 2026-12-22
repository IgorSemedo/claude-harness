# Ficha de API e token

Fontes: OWASP API Security Top 10 2023; OWASP ASVS 5.0, capítulos V4 e V9; Cheat Sheets REST Security e CSRF (`9b44ea2c3c`,
21/12/2026). Resumo próprio.

**Usar quando o diff tem:** rota, controlador ou serviço HTTP; token, chave ou cabeçalho de autenticação; `Access-Control-Allow-*`;
webhook; websocket ou SSE; chamada a API de terceiro.

## O que conferir

1. **Autenticação:** a rota nova está dentro do grupo protegido? Quem chama sem token recebe o quê?
2. **Token:** a assinatura, o algoritmo e a validade são conferidos antes de usar o conteúdo? A chave está fora do código? O
   conteúdo do token é tratado como valor de fora ao entrar em SQL, comando ou caminho?
3. **Objeto e campo:** id de outro cliente, fila ou atendimento é recusado? A resposta devolve o registro inteiro quando a tela usa
   dois campos? O corpo do pedido altera campo que não devia?
4. **Navegador:** origem `*` junto de dado de sessão; ação que altera dado sem conferir CSRF quando a autenticação é por cookie.
5. **Volume:** quantidade, período e tamanho têm teto no servidor? Operação que custa dinheiro (IA, SMS, WhatsApp) tem limite?
6. **Terceiro:** a resposta da API externa é validada antes de virar preço, SQL, HTML ou decisão? Há tempo máximo de espera?
7. **Erro:** a resposta mostra SQL, caminho do servidor ou segredo?

## Não é achado

- Falta de limite de taxa, sozinha. Mostre o custo ou quem mais é afetado.
- Cabeçalho recomendado que falta, sem um ataque que ele impediria aqui.
