#!/usr/bin/env bash
# PreToolUse/Bash: todo git commit pede o ok do usuário (devolve "ask"). Única exceção, liberada pelas
# regras allow do settings.json: git -C ~/vault commit -m "<msg>" sozinho no comando e com o stage do
# vault inteiro em tarefas/. Substitui o Bash(git commit:*) do permissions.ask, que anulava a exceção.
cmd=$(jq -r '.tool_input.command // ""' 2>/dev/null)
printf '%s' "$cmd" | grep -Eq -- "(^|[^A-Za-z0-9_-])git( +-[cC] +[^ ]+)* +commit( |\$|['\"])" || exit 0

vault="$HOME/vault"
forma="^git -C (~/vault|$vault) commit -m (\"[^\"\$\`]*\"|'[^']*')\$"
if printf '%s' "$cmd" | grep -Eq -- "$forma"; then
  staged=$(git -C "$vault" diff --cached --name-only 2>/dev/null)
  if [ -n "$staged" ] && ! printf '%s\n' "$staged" | grep -qv '^tarefas/'; then
    exit 0
  fi
fi
jq -n '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"ask",
  permissionDecisionReason:"Commit precisa do ok do usuário (hook commit-ok.sh do harness)."}}'
exit 0
