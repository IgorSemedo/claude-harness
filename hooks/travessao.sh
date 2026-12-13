#!/usr/bin/env bash
# PostToolUse/Edit|Write: avisa quando o texto gravado nesta edição tem travessão (U+2014).
# Olha só o que a edição escreveu (content do Write, new_string do Edit), não o arquivo inteiro,
# para não avisar de novo por travessão que já existia. Sair com 2 devolve o aviso ao modelo.
entrada=$(cat)
arq=$(jq -r '.tool_input.file_path // ""' <<<"$entrada" 2>/dev/null)
novo=$(jq -r '.tool_input.content // .tool_input.new_string // ""' <<<"$entrada" 2>/dev/null)
t=$'\xe2\x80\x94'  # travessão em UTF-8, escrito assim para o script não conter o caractere
case "$novo" in *"$t"*) ;; *) exit 0 ;; esac
linhas=""
while IFS= read -r l; do
  [ -n "$l" ] || continue
  n=$(grep -nF -- "$l" "$arq" 2>/dev/null | cut -d: -f1 | paste -sd, -)
  [ -n "$n" ] && linhas="${linhas:+$linhas,}$n"
done < <(printf '%s\n' "$novo" | grep -F -- "$t")
echo "Travessão gravado em $arq${linhas:+ (linhas $linhas)}. A regra do usuário proíbe travessão em qualquer texto: troque por ponto, vírgula, dois-pontos ou parênteses agora." >&2
exit 2
