# Ficha de volumes: nexus

Fontes: código da `origin/master` lido em 22/12/2026 e medições das tarefas de consumo de IA (15 a 18/12/2026). O código manda. Cada
número diz se foi medido, contado no código ou é premissa.

## Tabelas que crescem com o uso

- **Atendimento e telefonia:** `cel` (particionada por mês), `cdr`, `ligacao`, `cc_historico`, `cc_historico_fila`, `cc_tabulacao`,
  `gravacao`, `troncoligacao`, `ura_cdr`, `ura_chat`, `chat`, `chatmensagem`, `chatmensagemstatus`, `chatacao`, `atividadeatende`.
- **Discador:** `numalvo`, `alvo`, `mailingcontato`, `mailingcontatotentativa`, `atividadedisca`, `atividaderecusa`.
- **IA:** `inteligenciaartificialconsumo` e `inteligenciaartificialperguntaresposta`, sem rotina de limpeza.
- Só a `cel` é particionada. A limpeza das outras é o `limpaDados.php`, rodado à mão.
- **Índices declarados** (contado): `cdr` 25, `chat` 19, `cel` 19, `ligacao` 15, `numalvo` 14, `cc_historico` 11. Índice novo nelas
  encarece toda gravação.

## Números que temos

| O quê | Valor | Origem |
|---|---|---|
| Consumo de IA num cliente grande | 50 milhões de linhas por mês; pico de cerca de 130 por segundo | premissa do Igor, 18/12; o pico é conta |
| Tamanho da linha de consumo, com índices | cerca de 262 bytes; 13 GB por mês nessa premissa | medido com 30 milhões de linhas sintéticas |
| Somar linhas por índice de data | cerca de 2,6 milhões por segundo | medido na VM de 3 CPUs e 5 GB |
| INSERT simples com trigger | cerca de 1.600 por segundo | medido na mesma VM |

**Sem número:** ligações e chats por dia, tamanho das outras tabelas, usuários ao mesmo tempo, turnos por ligação. Use letra (`n`, `t`),
mostre a fórmula e pergunte. Não invente.

## O que roda o tempo todo

- **`lib/DaemonNCall/configs/processosFixos`** (primeiro campo em segundos): há ações a cada 5, 10, 15, 30 e 60 s. Ação listada em
  `acoesConcorrentes` não roda duas ao mesmo tempo: se demorar mais que o intervalo, atrasa.
- **Pool de SQL em arquivo** (`classeForkDN_SQL.php`): uma fila só, para o sistema inteiro. Cada arquivo é uma transação, com 1 ms de
  pausa por comando. O teto é menor que 1.000 comandos por segundo. Comando lento ali atrasa todos os outros.
- **Toda tela** passa por `www/main.php`, e toda ação por `www/controle.php`. Painéis e supervisão repetem consultas por `setInterval`:
  multiplique pelo número de telas abertas.
- **Voz e chat:** o que roda por mensagem ou por turno se multiplica pelas conversas ao mesmo tempo.

## Limites conhecidos

- Filtro de período dos relatórios: 31 dias por padrão (`limiteFiltroData`), mas só a tela confere. API e agendamento não têm teto.
- PostgreSQL 16 ou mais novo.
- O banco de desenvolvimento é pequeno. O plano dele não prova nada sobre um cliente grande.
