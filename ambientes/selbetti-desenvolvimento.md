# Código nas VMs (ambiente selbetti-desenvolvimento)

Carregado pelo link `~/projetos/CLAUDE.md`: o Claude Code lê este arquivo ao acessar qualquer arquivo sob `~/projetos`.
Cada repositório pode ter o próprio CLAUDE.md e `.claude/` do time: siga-os.

## Onde está cada coisa
- `~/projetos/<vm>` é a montagem SSHFS de `<vm>:/sistema` (VMs `nexus` e `monitoria`).
  Exceção: `~/projetos/nexus-nexomni` é `nexus:/usr/src/nexomni`.
- Como testar cada repositório: o CLAUDE.md do próprio repositório, mantido pelo time.
- O que é cada projeto e seus satélites: `~/vault/Trabalho/20-Areas/<projeto>/visao-geral.md`.
- Infraestrutura (VMs, redes, IPs, nomes locais, comando `vm`): `~/vault/Trabalho/20-Areas/infraestrutura/selbetti-infraestrutura.md`.
- Atualizar a VM nexus por inteiro (código, banco, processos e módulos): `~/vault/Trabalho/20-Areas/nexus/atualizacao-da-vm.md`.
- Se a montagem não responder, a VM está desligada: avisar e parar, sem tentar religar.

## Como trabalhar
- Ler, buscar e editar arquivos pela montagem.
- Arquivo fora das montagens: ler e editar via ssh, com backup antes de alterar.
- php, composer, node, npm, mysql, psql, phpunit e artisan existem só na VM. Executar sempre:
  `ssh <vm> 'cd /sistema/<repo> && <comando>'` (caminho do host trocando `~/projetos/<vm>` por `/sistema`).
- `/sistema/monitoria` dentro da nexus é só cópia para consulta: não roda lá; ao atualizar, só o pull.
- `/etc/hosts` do host: gravar só com `sudo tee /etc/hosts`, a única escrita liberada sem senha.
- O banco das VMs não representa o volume dos clientes, nem com massa de teste carregada: nunca use o
  volume observado nele ("são tabelas pequenas") para justificar performance. Argumente por
  cardinalidade e complexidade em função das variáveis do domínio e por prática de mercado. O banco
  local valida schema e sintaxe, não volume.

## Git
- Sempre via ssh na VM. Pela montagem é lento e falha com "dubious ownership". Não usar `safe.directory`.
- Remotos HTTPS no Azure DevOps. O ssh do Claude não tem terminal: se pedir senha ("could not read
  Password"), pedir que eu rode num terminal separado `ssh -t <vm> 'cd /sistema/<repo> && git fetch origin'`.
  O cache da credencial na VM vale 10 h (`credential.helper 'cache --timeout=36000'` no `/root/.gitconfig`):
  depois que eu digito a senha uma vez no dia, o ssh do Claude reaproveita o cache, sem terminal (conferido
  na nexus em 15/12/2026 com `git ls-remote origin`). Não existe script com token no host: a primeira
  operação com o remoto no dia é sempre o pedido acima.
  Não centralizar credenciais no host nem usar ForwardAgent.
- Padrão de commit e de branch: seguir as skills do time no repositório (`commit-nexus`, `commit-monitoria`).
- Entrega de uma tarefa (nexus e monitoria). O meu processo vale sobre o texto de fluxo das skills do time:
  1. Branch da tarefa a partir da `master` atualizada (nome pela `branch-<repo>`); commits durante o desenvolvimento.
  2. Antes do meu push: `git fetch`, `master` local atualizada e merge da `master` na branch da tarefa (merge, não
     rebase), com os conflitos resolvidos junto comigo.
  3. Push e PR com squash na `master`, pela interface do Azure DevOps. O título do PR é o do commit (`commit-<repo>`).
  4. Para a versão de release: cherry-pick do commit de squash, pela interface do Azure. Pelo git só se a interface
     falhar. A versão é a maior `origin/N.N`, confirmada comigo (hoje 6.3), nunca fixa.
  Skills do time: valem `branch-*`, `commit-*` e `pr-*` (o texto e o modelo do PR); não rodar `squash-nexus` (ele
  integra na `master` local e dá push direto, sem PR) e usar `cherry-pick-nexus` só como plano B do passo 4. No
  `pr-nexus`, ignorar o trecho que chama o PR de "fora do fluxo padrão". Na monitoria, com uma branch só por
  tarefa, o PR é sempre para a `master`: ignorar nas `pr-monitoria` e `commit-monitoria` a branch `-master`/`-<NN>`
  e o PR para a versão. O modelo do PR é o do repositório, porque
  o campo Impacto muda (nexus: `admNcall bd`, `classes/local`; monitoria: `migrate`, `queue:restart`, `route:cache`).
- Na nexus, nunca incluir em commit os arquivos do ambiente local: `nginx.conf`, `favicon.ico`,
  `logo_login.png` e `uraEdit.css`.

## Nunca
- Executar `~/vault/Trabalho/20-Areas/infraestrutura/ferramentas/atualizar-clientes`: faz deploy em produção com as minhas credenciais.
- Na nexus: rodar a suíte principal `testes/phpunit.xml`, que faz ligações reais pela rede telefônica. Rodar só
  o teste do passo (`--filter`) ou as suítes que o CLAUDE.md do repositório indica.
- Na monitoria: o banco da VM é backup de produção do Boticário (19/10/2026). Cron e worker estão
  desligados (`/root/desativados-task164429/`); não religar sem meu ok. Nunca rodar a fila `default`
  (cerca de 23 mil jobs do backup). Para um relatório da Central:
  `php artisan queue:work --queue=relatorios --once --stop-when-empty`.
- Na nexus: rodar o `arquivos/scripts/deploy/diffBD.php` sozinho. Ele descarta as views do schema public
  e não as recria. Sequência no dev, dentro de `/sistema/nexus`:
  1. `NCALL_BD_DIRETO=1 php arquivos/scripts/deploy/diffBD.php > /tmp/diffBD-<data>.log`
     (com `modoDEV=1` só cria, não apaga tabela, coluna nem índice);
  2. `arquivos/scripts/bin/bdncall.sh < arquivos/sql/views.sql` (usuário sa_ncall, dono das views);
  3. conferir que `select count(*) from pg_views where schemaname='public'` é igual ao número de
     `DROP VIEW` do log.

## Teste em tela
- Conferir o resultado pela imagem (screenshot), não só pelo texto da página.
- Nexus: endereço `https://local.cloudnexcore.com.br/ncall/` (o `/etc/hosts` aponta para a nexus). Pelo IP
  o navegador recusa.
- Nexus: usuário `__igor.semedo`. No dev o login aceita qualquer senha com mais de 3 caracteres. Em cada
  sessão, eu confirmo o endereço no chat antes do primeiro login.
- Nexus: o `main.css` redefine `.list-unstyled` com `display: none`. Uma lista que aparece no texto da
  página pode estar invisível na tela.
- Monitoria: login pela senha mestra (`php artisan auth:senha-mestra`, vale 60 s e um uso), só com o meu
  ok, inclusive em usuário de teste. Gerar na hora, não repetir o token no chat e sair da conta no fim.
