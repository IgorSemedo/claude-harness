#!/usr/bin/env bash
# Avisa quando o roteiro da skill implement do plugin mattpocock-skills mudou desde a cópia skills/implement-pocock.
# Compara o hash do corpo (sem o frontmatter) com o gravado em skills/implement-pocock/origem.sha256.
# Uso: sem argumento confere e imprime só o aviso (nada se estiver em dia); "gravar" regrava o hash depois de eu
# conferir a cópia. Nunca falha: sai sempre com 0.
raiz="$HOME/.claude"
guardado="$raiz/skills/implement-pocock/origem.sha256"
origem=$(ls -d "$raiz"/plugins/cache/mattpocock/mattpocock-skills/*/skills/engineering/implement/SKILL.md 2>/dev/null | sort -V | tail -1)
[ -n "$origem" ] || exit 0
corpo() { awk 'BEGIN{n=0} n>=2{print; next} /^---[[:space:]]*$/{n++}' "$1"; }
atual=$(corpo "$origem" | sha256sum | cut -d' ' -f1)
versao=$(sed -E 's#.*/mattpocock-skills/([^/]+)/.*#\1#' <<<"$origem")
if [ "$1" = gravar ]; then
  printf '%s %s\n' "$atual" "$versao" > "$guardado"; echo "origem gravada: plugin $versao"; exit 0
fi
antigo=$(cut -d' ' -f1 "$guardado" 2>/dev/null)
if [ "$antigo" != "$atual" ]; then
  echo "AVISO: o roteiro da skill implement do plugin mattpocock-skills (versão $versao) mudou desde a cópia ~/.claude/skills/implement-pocock. Compare os dois SKILL.md, ajuste a cópia e rode ~/.claude/hooks/conferir-implement-pocock.sh gravar."
fi
exit 0
