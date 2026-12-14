# Fluxo da organização (plugin Fluxo SDD, dispatcher)

Vale quando `~/.claude/fluxos/ativo.md` aponta para este arquivo. Troca de fluxo:
`~/.claude/fluxos/trocar.sh <pessoal|org>`. A skill `sdd` pessoal fica desligada (`Skill(sdd)` no deny).

- O fluxo é o do plugin Fluxo SDD (dispatcher): ele classifica o pedido e delega aos papéis do plugin
  (PM, Architect, Tech Lead, Dev, QA, Adversarial Review, Workflow, Technical Writer). Estado das tarefas,
  ritmo e quem implementa seguem o plugin.
- Continua valendo do `CLAUDE.md`: postura, comunicação, código (molde do vizinho, teste proporcional ao
  risco), git (commit sem pedir, push meu), proibições e as regras de ambiente.
- Antes de criar `stories/` pela primeira vez num repositório do time, pergunte.
- Conflito entre o plugin e o `CLAUDE.md`: pergunte.
