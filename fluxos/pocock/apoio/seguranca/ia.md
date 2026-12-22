# Ficha de IA

Fontes: OWASP Top 10 para LLM 2025; Cheat Sheet LLM Prompt Injection Prevention (`9b44ea2c3c`, 21/12/2026); skill
`security-audit` da Cloudflare, `AI-AND-LLM.md`, licença MIT (`ff8913ca90`). Resumo próprio.

**Usar quando o diff tem:** chamada a modelo, montagem de prompt, ferramenta ou função que o modelo aciona, busca em documentos,
resposta da IA mostrada, gravada ou executada, consumo ou cobrança de tokens.

## Regra principal

**Injeção de prompt sozinha não é achado.** Só conta quando atravessa uma barreira do código: chega ao contexto de outra pessoa, usa
uma permissão que quem pediu não tem, mostra dado que ele não pode ler ou alcança SQL, comando, HTML ou envio. Instrução no prompt
não é barreira. Barreira é conferência em código.

## O que conferir

1. **Saída do modelo é valor de fora:** vira SQL, HTML, comando, URL ou nome de arquivo sem o tratamento daquele ponto?
2. **Argumento de ferramenta:** o código confere valor e permissão, ou confia no formato que o modelo devolveu?
3. **Com a permissão de quem:** a ferramenta usa credencial do sistema para algo que o usuário não poderia fazer?
4. **Mistura de contexto:** conversa, cache, resumo ou documento de um cliente pode aparecer para outro? Veja a chave do cache e o
   filtro da busca.
5. **Dado que sai:** o que vai para o provedor inclui segredo ou dado pessoal sem necessidade?
6. **Custo:** repetição, laço de ferramentas e tamanho do texto têm teto? Quem está de fora consegue gerar cobrança?
7. **Consumo informado:** número de tokens, modelo e origem vindos do cliente ou do provedor são validados antes de virar cobrança?

## Não é achado

- O modelo responder algo errado ou grosseiro, ou revelar instrução genérica do prompt.
- Usuário que convence a IA a fazer o que ele já poderia fazer sozinho.
