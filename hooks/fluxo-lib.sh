# Funções do fluxo por sessão, usadas pelos hooks estado-* e fluxo-skill.sh (carregar com source).
# A escolha fica em ~/.local/state para sobreviver a reboot: um resume depois dele ainda sabe o fluxo.
FLUXOS_DIR="$HOME/.claude/fluxos"
FLUXO_ESTADO="${XDG_STATE_HOME:-$HOME/.local/state}/claude-fluxos"

fluxo_da_sessao() {  # $1 = sessão; imprime o nome do fluxo ou nada
  head -1 "$FLUXO_ESTADO/$1" 2>/dev/null
}

fluxo_existe() {  # $1 = nome
  [[ "$1" =~ ^[a-z0-9_-]+$ ]] && [ -r "$FLUXOS_DIR/$1/fluxo.md" ]
}

fluxos_disponiveis() {
  local d nomes=""
  for d in "$FLUXOS_DIR"/*/fluxo.md; do
    [ -e "$d" ] && nomes+="$(basename "$(dirname "$d")") "
  done
  printf '%s' "${nomes% }"
}

gravar_fluxo() {  # $1 = sessão, $2 = nome
  mkdir -p "$FLUXO_ESTADO" && printf '%s\n' "$2" > "$FLUXO_ESTADO/$1"
}

mostrar_fluxo() {  # $1 = nome; imprime as regras do fluxo para o contexto
  echo "## Fluxo de trabalho desta sessão: $1 ($FLUXOS_DIR/$1/fluxo.md)"
  echo "Em processo, este fluxo manda; o CLAUDE.md só veta o que fere um invariante."
  cat "$FLUXOS_DIR/$1/fluxo.md"
}

dono_da_skill() {  # $1 = nome da skill; imprime o fluxo cujo manifesto a reivindica, ou nada
  local m padrao
  for m in "$FLUXOS_DIR"/*/manifesto.json; do
    [ -e "$m" ] || continue
    while IFS= read -r padrao; do
      [ -n "$padrao" ] || continue
      # shellcheck disable=SC2053  # padrão com curinga de propósito (ex.: superpowers:*)
      if [[ "$1" == $padrao ]]; then basename "$(dirname "$m")"; return; fi
    done < <(jq -r '.skills[]? // empty' "$m" 2>/dev/null)
  done
}
