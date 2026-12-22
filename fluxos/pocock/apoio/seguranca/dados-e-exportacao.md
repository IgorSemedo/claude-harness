# Ficha de dados, exportação e volume

Fontes: OWASP ASVS 5.0, itens 1.2.10 e 2.2.2 e capítulo V14; página CSV Injection da OWASP; skill `security-audit` da Cloudflare,
`DATA-ISOLATION-AND-LIFECYCLE.md` e `RESOURCE-EXHAUSTION-AND-AVAILABILITY.md`, licença MIT (`ff8913ca90`). Resumo próprio.

**Usar quando o diff tem:** relatório, exportação (CSV, planilha, PDF), agendamento, filtro de período, tabela que guarda conversa ou
dado pessoal, script de limpeza, consulta sem limite.

## O que conferir

1. **Alcance:** o relatório ou arquivo traz linha ou coluna que aquele perfil não vê na tela? Confira também por API e agendamento.
2. **O arquivo gerado:** quem baixa é conferido, ou basta saber o endereço?
3. **Célula sempre como texto:** valor de fora que começa com `=`, `+`, `-`, `@`, tab ou quebra de linha vira fórmula na planilha.
   Aspas do CSV não impedem. Número negativo gerado pelo sistema não é problema.
4. **Teto no servidor:** limite de período ou de linhas que só a tela confere não vale por API nem por agendamento. Consulta longa em
   tabela grande prende o banco de todos.
5. **Cópias:** dado sensível foi parar em log, cache, tabela de apoio ou arquivo temporário com acesso mais aberto?
6. **Guarda:** tabela nova com conversa ou dado pessoal tem prazo e rotina de limpeza? Sem prazo definido, é pergunta para o produto,
   não falha.

## Não é achado

- Consulta lenta sem alguém de fora que a provoque. Isso é do revisor de performance.
- Preferência de privacidade sem uma regra ou promessa que tenha sido quebrada.
