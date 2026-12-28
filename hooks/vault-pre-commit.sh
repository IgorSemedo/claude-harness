#!/usr/bin/env bash
# pre-commit do vault (ligado por link em .git/hooks/pre-commit): confere os arquivos de tarefa no índice.
# O caminho vem do $HOME, porque pelo link o diretório deste script é o do .git/hooks.
script="$HOME/.claude/hooks/estado-tarefa.py"
if [ ! -f "$script" ]; then
  echo "vault pre-commit: $script não existe; arquivos de tarefa não conferidos." >&2
  exit 0
fi
python3 "$script" pre-commit
codigo=$?
[ "$codigo" -eq 0 ] && exit 0
echo "vault pre-commit: commit recusado (código $codigo). Corrija os erros acima; se não houver linha ERRO, o conferidor quebrou: veja $script." >&2
exit 1
