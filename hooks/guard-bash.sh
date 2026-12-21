#!/usr/bin/env bash
# PreToolUse/Bash: bloqueia comandos destrutivos antes de rodar.
# Sair com código 2 bloqueia a ação; o texto em stderr volta ao modelo.
cmd=$(jq -r '.tool_input.command // ""') || {
  echo "Bloqueado pelo harness (~/.claude/hooks/guard-bash.sh): o jq falhou ou não está instalado, então o comando não pôde ser conferido. Avise o usuário." >&2
  exit 2
}
perigo='rm -rf? +(/|~|\*|\$HOME)( |$)|git reset --hard|git clean -[a-z]*f|DROP +(TABLE|DATABASE)|TRUNCATE +TABLE|chmod -R 777|(curl|wget)[^|]*\| *(sudo +)?(ba)?sh|(cat|less|head|tail|more) +[^|;]*\.env( |$)'

bloqueia() {
  echo "Bloqueado pelo harness (~/.claude/hooks/guard-bash.sh): '$cmd'. $1 Explique ao usuário por que precisa disso ou use uma alternativa segura." >&2
  exit 2
}
tem() { printf '%s' "$cmd" | grep -Eiq -- "$1"; }

tem "$perigo" && bloqueia ""

# force-push em qualquer forma: opções globais antes do push (-C, -c, --git-dir), --force-with-lease,
# flags curtas juntas (-fu) e refspec com +. As regras deny do settings.json só casam o prefixo "git push".
git_pre="git( +(-c|-C|--git-dir|--work-tree|--namespace)( +|=)(\"[^\"]*\"|'[^']*'|[^ ;&|]+)| +-[a-z-]+(=[^ ;&|]*)?)*"
git_push="${git_pre} +push"
forca="${git_push}( [^;&|]*)? (-[a-z]*f[a-z]*|--force(-with-lease|-if-includes)?(=[^ ;&|]*)?|\\+[^ ;&|]+)( |\$|[;&|])"
tem "$forca" && bloqueia "Force-push é do usuário."

# stage de tudo (-A, --all, ., *): o stage é só dos arquivos da mudança (CLAUDE.md, seção Git). Casa com
# maiúsculas e minúsculas de verdade: com -i, o "-add" de "--intent-to-add" casaria como "-a".
add_tudo="${git_pre} +add( [^;&|]*)? (-[a-zA-Z]*A[a-zA-Z]*|--all|\\./?|\\*)( |\$|[;&|])"
printf '%s' "$cmd" | grep -Eq -- "$add_tudo" && bloqueia "O stage é só dos arquivos da mudança: git add <arquivo>..., nunca -A, --all, . ou *."

# segredos: nunca ler .env nem o token do Azure DevOps, nem dentro de ssh (as regras deny do
# settings.json só cobrem a ferramenta Read). Modelos de exemplo (.env.example/.dist/.sample) passam.
sem_modelo=$(printf '%s' "$cmd" | sed -E 's/\.env\.(example|dist|sample)//g')
if printf '%s' "$sem_modelo" | grep -Eq -- "(^|[ /'\"=<])\.env(\.[A-Za-z0-9_-]+)?(\$|[ '\";|&)])"; then
  if printf '%s' "$sem_modelo" | grep -Eq -- "(^|[ ;&|'\"(])(cat|less|more|head|tail|grep|egrep|rg|sed|awk|bat|strings|xxd|od|base64|cp|scp|rsync|source|vi|vim|nano|diff)( |\$)|<[ ]*[^ ]*\.env"; then
    bloqueia "Arquivo .env tem segredos: não leia, nem pela VM. Se o passo precisar de um valor, peça ao usuário."
  fi
fi
tem "\.config/azure-devops" && bloqueia "O token do Azure DevOps não é lido pelo agente."

# nexus: a suíte principal testes/phpunit.xml faz ligações reais pela rede telefônica.
# phpunit na nexus só com -c apontando para a suíte de uma pasta (usuario/phpunit.xml etc.).
if tem "(ssh +nexus|/sistema/nexus|projetos/nexus/nexus)" && tem "(^|[ /;&|'\"])phpunit( |$|['\"])"; then
  if tem "testes/phpunit\.xml|(-c|--configuration)[= ]+['\"]?(\./)?phpunit\.xml" \
     || ! tem "(-c|--configuration)[= ]+['\"]?[A-Za-z0-9_.-]+/phpunit[A-Za-z0-9_-]*\.xml"; then
    bloqueia "Na nexus, phpunit só com -c <suite>/phpunit.xml: a suíte principal faz ligações telefônicas reais."
  fi
fi

# monitoria: o banco é backup de produção. Fila só a de relatórios; cron e worker continuam desligados.
if tem "(ssh +monitoria|/sistema/monitoria|projetos/monitoria)"; then
  if tem "artisan +(queue:(work|listen)|horizon)" && ! tem "--queue[= ]+['\"]?relatorios( |$|['\"])"; then
    bloqueia "Na monitoria, fila só com --queue=relatorios (a default tem cerca de 23 mil jobs)."
  fi
  if { tem "desativados-task164429" && tem "(^|[ ;&|'\"])(mv|cp|ln|install|rsync) "; } \
     || tem "(systemctl|service) +[^;&|]*(start|enable|restart|unmask)[^;&|]*(cron|supervisor)|(systemctl|service) +[^;&|]*(cron|supervisor)[^;&|]*(start|restart)|supervisorctl +(start|restart|update|reread)|crontab +[^-]|crontab +-e"; then
    bloqueia "Na monitoria, cron e worker estão desligados de propósito; religar só com o ok do Igor."
  fi
fi

# push em qualquer forma pede aprovação, também no modo automático. O ask do settings.json só casa o
# prefixo "git push"; esta regra cobre as opções globais antes do push. Fica no fim para não pular os
# bloqueios acima. Rebase reescreve histórico: também pede (--abort/--continue/--skip/--quit seguem um
# rebase já aprovado e passam).
if tem "${git_push}( |\$|[;&|])"; then
  jq -n '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"ask",
    permissionDecisionReason:"Push é do usuário (hook guard-bash.sh do harness)."}}'
elif tem "${git_pre} +rebase( |\$|[;&|])" && ! tem "${git_pre} +rebase +--(abort|continue|skip|quit)"; then
  jq -n '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"ask",
    permissionDecisionReason:"Rebase reescreve histórico: só com o ok do usuário (hook guard-bash.sh do harness)."}}'
fi
exit 0
