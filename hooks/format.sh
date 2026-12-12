#!/usr/bin/env bash
# PostToolUse/Edit|Write: formata o arquivo editado só se o projeto já usa o formatador,
# para não gerar diff estranho nos repositórios do time. Nunca falha.
f=$(jq -r '.tool_input.file_path // ""')
[ -f "$f" ] || exit 0
root="${CLAUDE_PROJECT_DIR:-.}"
case "$f" in
  *.ts|*.tsx|*.js|*.jsx|*.mjs|*.cjs|*.css|*.scss|*.json)
    p="$root/node_modules/.bin/prettier"
    [ -x "$p" ] && "$p" --write "$f" >/dev/null 2>&1 ;;
  *.py)
    grep -qs '\[tool\.ruff' "$root/pyproject.toml" && command -v ruff >/dev/null && ruff format "$f" >/dev/null 2>&1 ;;
  *.go)
    command -v gofmt >/dev/null && gofmt -w "$f" ;;
esac
exit 0
