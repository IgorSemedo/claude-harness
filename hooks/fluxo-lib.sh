# Funções do fluxo por sessão, usadas pelos hooks estado-*, fluxo-skill.sh e fluxo-agente.sh (carregar com source).
# A escolha fica em ~/.local/state para sobreviver a reboot: um resume depois dele ainda sabe o fluxo.
FLUXOS_DIR="$HOME/.claude/fluxos"
FLUXO_ESTADO="${XDG_STATE_HOME:-$HOME/.local/state}/claude-fluxos"

sessao_valida() {  # o session_id vira nome de arquivo: só UUID-like, nunca caminho
  [[ "$1" =~ ^[A-Za-z0-9_-]+$ ]] && [ "$1" != sem-sessao ]
}

fluxo_existe() {  # $1 = nome
  [[ "$1" =~ ^[a-z0-9_-]+$ ]] && [ -r "$FLUXOS_DIR/$1/fluxo.md" ]
}

fluxo_da_sessao() {  # $1 = sessão; imprime o fluxo escolhido, ou nada (fluxo apagado ou renomeado conta como nada)
  sessao_valida "$1" || return 0
  local f; f=$(head -1 "$FLUXO_ESTADO/$1" 2>/dev/null)
  fluxo_existe "$f" && printf '%s\n' "$f"
}

fluxos_disponiveis() {
  local d nomes=""
  for d in "$FLUXOS_DIR"/*/fluxo.md; do
    [ -e "$d" ] && nomes+="$(basename "$(dirname "$d")") "
  done
  printf '%s' "${nomes% }"
}

gravar_fluxo() {  # $1 = sessão, $2 = nome
  sessao_valida "$1" || return 1
  mkdir -p "$FLUXO_ESTADO" && printf '%s\n' "$2" > "$FLUXO_ESTADO/$1"
}

mostrar_fluxo() {  # $1 = nome; imprime as regras do fluxo para o contexto
  echo "## Fluxo de trabalho desta sessão: $1 ($FLUXOS_DIR/$1/fluxo.md)"
  echo "Em processo, este fluxo manda; o CLAUDE.md só veta o que fere um invariante."
  cat "$FLUXOS_DIR/$1/fluxo.md"
}

# Dono de skill ou agente: o manifesto.json do fluxo traz "skills" (obrigatória) e "agentes" (opcional), listas de
# nomes com curinga. Nas funções abaixo, $1 é qual das duas listas.

nome_normal() {  # normaliza para comparar: sem espaços nas pontas, sem / inicial, minúsculas
  local s="${1#"${1%%[![:space:]]*}"}"; s="${s%"${s##*[![:space:]]}"}"; s="${s#/}"
  printf '%s' "${s,,}"
}

manifestos_invalidos() {  # $1 = lista; imprime os manifestos em que ela não é uma lista de textos
  local m
  for m in "$FLUXOS_DIR"/*/manifesto.json; do
    [ -e "$m" ] || continue
    jq -e --arg l "$1" 'if $l == "agentes" and (has($l) | not) then true
      else (.[$l] | type == "array") and all(.[$l][]; type == "string") end' "$m" >/dev/null 2>&1 || echo "$m"
  done
}

item_do_fluxo() {  # $1 = lista, $2 = fluxo, $3 = nome; verdadeiro se o manifesto do fluxo reivindica o nome
  local padrao s; s=$(nome_normal "$3")
  while IFS= read -r padrao; do
    [ -n "$padrao" ] || continue
    padrao=$(nome_normal "$padrao")
    # shellcheck disable=SC2053  # padrão com curinga de propósito (ex.: superpowers:*)
    [[ "$s" == $padrao ]] && return 0
  done < <(jq -r --arg l "$1" '.[$l][]?' "$FLUXOS_DIR/$2/manifesto.json" 2>/dev/null)
  return 1
}

donos_do_item() {  # $1 = lista, $2 = nome; imprime os fluxos que o reivindicam, separados por espaço
  local m f donos=""
  for m in "$FLUXOS_DIR"/*/manifesto.json; do
    [ -e "$m" ] || continue
    f=$(basename "$(dirname "$m")")
    item_do_fluxo "$1" "$f" "$2" && donos+="$f "
  done
  printf '%s' "${donos% }"
}
