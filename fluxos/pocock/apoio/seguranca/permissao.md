# Ficha de permissão

Fontes: OWASP ASVS 5.0, capítulo V8; OWASP Top 10:2025, A01; Cheat Sheets Authorization e IDOR Prevention (`9b44ea2c3c`,
21/12/2026). Resumo próprio.

**Usar quando o diff tem:** ação, rota, arquivo AJAX ou tela nova; id vindo do pedido; perfil, papel, menu ou permissão; campo novo
gravado a partir do pedido; dado que tem dono (cliente, fila, centro de custo, usuário).

## O que conferir

1. **Função:** cada entrada nova cobra a permissão no servidor? Compare com a entrada vizinha que faz algo parecido.
2. **Objeto:** o id do pedido é conferido contra quem pede, ou basta trocar o número? Vale para ler, listar, alterar, apagar e
   exportar. O segundo objeto citado no pedido (pai, destino, anexo) também.
3. **Campo:** a resposta traz campo que o perfil não pode ver? A gravação aceita campo que ele não pode mudar?
4. **Caminho alternativo:** o mesmo dado sai por relatório, API, agendamento, job, busca ou cache sem a mesma regra?
5. **Decisão guardada:** permissão copiada em sessão, token ou cache continua valendo depois de retirada?
6. **Falha:** quando a conferência dá erro ou vem vazia, o sistema nega ou libera?

## Não é achado

- Usuário que já pode fazer aquilo por outro caminho legítimo do produto.
- Regra só na tela, se o servidor também confere.
- "Falta permissão" sem dizer qual perfil passa e o que ele ganha.
