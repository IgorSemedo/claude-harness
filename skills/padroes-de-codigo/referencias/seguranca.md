# Segurança

- Toda entrada externa (requisição, arquivo, importação, fila, resposta de API) é validada na borda, por lista
  do que é permitido sempre que possível.
- Autorização checada no servidor em toda ação, nunca só escondendo o botão na tela.
- Consulta ao banco sempre parametrizada. Saída escapada conforme o destino (HTML, SQL, shell, log).
- Gravação em massa só com os campos explicitamente permitidos.
- Segredo nunca no código, em log, em mensagem de erro nem em URL.
- Mensagem de erro para o usuário não expõe stack, SQL nem caminho de arquivo.
- Menor privilégio para usuários, tokens e serviços.
- Dependência nova: conferir manutenção e vulnerabilidade conhecida antes de adicionar, e só com o ok do
  usuário.
- Falha de segurança achada fora do escopo é avisada no mesmo turno e registrada como pendência de
  prioridade.
