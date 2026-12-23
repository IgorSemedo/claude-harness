---
name: lembrar
description: Guarda no vault, como nota curta, um conhecimento conferido que serve a outras tarefas, sobre projeto, infraestrutura, ferramenta ou regra de negócio. Usar na sessão principal, sem o Igor pedir, no turno em que uma descoberta assim for conferida na fonte (inclusive a que um agente devolveu), e quando ele disser "lembre disso", "guarde isso" ou digitar /lembrar com o fato.
argument-hint: "[o que guardar, ex.: a PO confirmou que...]"
---

# Lembrar

A memória fica em `~/vault/Trabalho/20-Areas/`. Só a sessão principal grava; subagente propõe no campo
"Serve a outra tarefa" do relatório. Em qualquer fluxo, confira o trecho citado de cada item e grave no mesmo turno os que valem.

1. **Vale nota?** Só com três "sim": serve a outra tarefa; custou para descobrir (uma busca simples não responde);
   foi conferida na fonte. Senão, não grave. Quando o Igor pede para guardar, as duas primeiras já estão
   respondidas; se a fonte não estiver clara, pergunte.
2. **Onde fica?** Assunto sem lugar na tabela: pergunte antes de criar pasta.

   | Assunto | Pasta |
   |---|---|
   | Projeto e regra de negócio dele | `20-Areas/<repo>/` |
   | Máquina, VM, rede, ambiente | `20-Areas/infraestrutura/` |
   | Ferramenta (git, Azure DevOps, Claude Code) | `20-Areas/ferramentas/` |

3. **Já existe?** Leia o `INDICE.md` da pasta e busque pelas palavras do assunto. Se existir, atualize a nota em vez
   de criar outra.
4. **Escreva** no modelo abaixo: um assunto por nota, até cerca de 40 linhas; passou disso, são duas notas.
5. **Atualize o índice da pasta**, uma linha por nota: `- [Título](arquivo.md): resumo`. Pasta sem `INDICE.md`: crie, e
   acrescente a pasta em `20-Areas/INDICE.md`.
6. **Avise** numa linha da resposta qual nota gravou ou atualizou. Não peça ok a cada nota.
7. **Commit** no `~/vault/Trabalho` só da nota e do índice, sem push.

## Modelo

```markdown
---
resumo: uma frase com o fato; é ela que decide se alguém abre a nota
palavras: termos que alguém buscaria, inclusive a mensagem de erro
conferido: AAAA-MM-DD, fonte
origem: tarefa <card>, ou a conversa em que surgiu
---

# Título

O fato, em até três frases.

## Onde
- `caminho/arquivo.php:10`: o que há ali.

## Armadilhas
- O que engana quem não sabe disso.

## Como conferir
O comando, o teste ou a pessoa que confirma.
```

- As três seções são opcionais. Nota sem armadilha não inventa uma.
- `conferido` diz a fonte: branch e commit; comando rodado; documentação e versão; ou quem informou (papel, não
  dado pessoal).
- Código que só existe na branch da tarefa: diga isso, com o nome da branch.
- Número de linha envelhece: venha sempre com o arquivo e com o que procurar nele.

## Nunca entra
- Senha, token, chave ou dado de cliente.
- Como o Claude deve trabalhar: `CLAUDE.md` ou fluxo, com o ok do Igor.
- Decisão e andamento de uma tarefa: `estado.md` dela.
- O que foi feito no dia: diário.
- O que ainda é suposição.

## Ao usar uma nota
Nota é pista. Se a fonte citada mudou depois do `conferido`, confira de novo. Nota que contraria a fonte: vale a
fonte, e a nota é corrigida no mesmo turno.
