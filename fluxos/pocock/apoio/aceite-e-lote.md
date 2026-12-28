# Apoio: aceite do ticket e lote

Lido pela sessão principal antes da revisão, ao aceitar um ticket e antes de rodar um intervalo.

## Antes da revisão

1. Compare os testes com o commit de testes: `git diff <commit de testes>..HEAD -- <pasta de testes>`. Diferença sem motivo citado volta.
2. Rode `git status` e confira que só há arquivos do ticket nos commits e nada solto.
3. **EXTREMA IMPORTÂNCIA:** leia todo diff em teste que já existia. Recuse valor esperado trocado, asserção afrouxada, teste pulado ou
   apagado, erro escondido e massa, configuração ou filtro mexido para o caso não rodar. Só passa mudança que cite o ticket, a spec ou o
   Igor; sem isso no critério do ticket, ela precisa do ok dele.
4. Suíte ao `testador`: a que o `CLAUDE.md` do repositório indica para a área alterada, completa, uma vez por ticket e uma execução por vez.
   Nunca a principal da nexus (`testes/phpunit.xml`), que faz ligações reais. Falhou: quem muda é o código.

## Aceite

1. Na VM, rode `git diff --stat <base>..HEAD` e `git status`; `<base>` é o hash anotado antes do despacho. Ticket em dois
   repositórios: repita em cada um.
2. Leia o diff. Acima de 544 linhas de produção: `--stat` primeiro e leitura só do que o relatório não explica.
3. Confira:
   - só há arquivos do ticket, inclusive os novos e os sem commit;
   - nenhum teste foi enfraquecido, também nos commits de ajuste. Teste enfraquecido barra o aceite;
   - o relatório não omite nada;
   - todo critério tem a verificação marcada.
4. Ticket sem `Categoria:` recebe a dele agora.
5. Ao aceitar, grave no `Status:` os hashes de todos os commits do ticket, inclusive os de ajuste. Correção posterior entra na mesma linha
   e no `confiabilidade.md` como defeito.
6. Junte o campo "Serve a outra tarefa" dos relatórios de todos os agentes do ticket, confira o trecho citado de cada item e grave os que
   valem com a skill `lembrar`. Item recusado não precisa de registro.
7. Depois do push do Igor, entregue o link de comparação do ticket no Azure, com o que ler e o que pular (arquivo gerado). Hashes completos,
   do commit anterior ao ticket até o último dele:
   `https://dev.azure.com/selbettidev/<projeto>/_git/<repo>/branchCompare?baseVersion=GC<antes>&targetVersion=GC<depois>&_a=files`

## Achados da revisão

Grave no arquivo do ticket a seção `## Achados da revisão`, com um destino por achado, a partir da classificação do revisor:

- corrigido: confirmado, virou ajuste commitado;
- descartado: real, fora do escopo; vira pendência com o motivo;
- falso alarme: o trecho não confirma, ou não é defeito.

Antes de afirmar um achado ao Igor, confira o trecho citado.

## Lote

Só quando o Igor pedir um intervalo.

- Um ticket por vez, em ordem de dependência, com revisão, aceite e registro de cada um, sem esperar pedido entre eles.
- Antes de cada despacho, leia os limites do plano com `mcp__ccd_session_mgmt__get_usage`. Não despache se o uso mais o custo do último
  ticket passar de 80% da janela de 5 h ou de 70% da semanal. Sem a ferramenta, sem lote.
- Sem ticket medido neste fluxo, rode um só, mostre o custo e espere o Igor liberar o resto. Custo medido no fluxo anterior não serve.
- O custo de cada ticket (percentual antes e depois) vai para o `confiabilidade.md`.
- Pare também numa parada do implementador, numa regra de Parada do fluxo ou num defeito achado no aceite, sem seguir para quem depende dele.
- No fim, um resumo por ticket.
