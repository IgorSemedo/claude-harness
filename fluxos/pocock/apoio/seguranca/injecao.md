# Ficha de injeção: SQL, HTML, comando, arquivo e log

Fontes: OWASP ASVS 5.0, capítulos V1, V5 e V16; OWASP Top 10:2025, A05; Cheat Sheets SQL Injection, XSS, Logging e File Upload
(`9b44ea2c3c`, 21/12/2026). Resumo próprio.

**Usar quando o diff tem:** SQL montado com variável, `.tpl` ou `innerHTML`, HTML em JavaScript, comando de sistema, caminho ou nome
de arquivo vindo de fora, escrita em log, `eval`, `include` por variável, `unserialize`, URL chamada pelo servidor.

## O que conferir

Siga o valor da entrada até o ponto em que ele é interpretado. A proteção certa é a do ponto final, não a da entrada.

1. **SQL:** valor sem aspas, nome de coluna ou de tabela, ordenação e lista de `IN` pedem conversão para número ou lista fechada de
   valores. Escapar aspa não resolve nesses lugares.
2. **Segunda ordem:** valor gravado com segurança e depois lido e concatenado em outro SQL ou em outra tela.
3. **HTML:** cada contexto tem o seu escape: texto, atributo, JavaScript, URL. JSON dentro de `<script>` também conta.
4. **Comando e arquivo:** o valor vira opção de comando (começa com `-`), sai da pasta (`..`) ou escolhe a extensão?
5. **Log:** quebra de linha vinda de fora cria uma linha falsa? Segredo, token ou conversa do cliente vai para o log?
6. **URL chamada pelo servidor:** quem escolhe o endereço alcança a rede interna?
7. **Tipo:** o que acontece se vier lista no lugar de texto (`campo[]=x`), negativo ou texto enorme?

## Não é achado

- Valor que passou por conversão numérica, lista fechada ou escape certo para aquele ponto.
- Valor que só o próprio sistema produz e ninguém de fora influencia. Diga de onde ele vem.
