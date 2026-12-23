#!/usr/bin/env python3
"""Testes do diario-lembrete.sh. Rodar: python3 diario_lembrete_test.py
Cada teste usa um HOME falso; o estado de verdade em ~/.local/state nunca é lido nem gravado."""
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

HOOK = str(Path(__file__).resolve().parents[1] / 'diario-lembrete.sh')

CMD = 'python3 ~/.claude/skills/esforco-do-dia/diario.py "<bullet>"'
ESTADO = 'Estado atualizado. Se registrou decisão, análise ou fase concluída, anote no diário neste turno: ' + CMD
COMMIT = 'Commit feito. Se ele fechou uma fase, ticket ou entrega, anote no diário neste turno: ' + CMD
INICIO = ('Diário: esta sessão ([1] - A) anota no diário do dia, sem o usuário pedir, '
          'ao fim de cada fase, ticket ou entrega: ' + CMD)
LEMBRAR = ('Descobriu e conferiu na fonte algo que serve a outra tarefa? Grave com a skill lembrar. '
           'Se não, siga.')
TAREFA = '/x/vault/Trabalho/10-Tarefas/n/tarefa@1/estado.md'


def novo_home():
    return Path(tempfile.mkdtemp(prefix='diario-lembrete-'))


def hook(h, entrada, bruto=False):
    return subprocess.run([HOOK], input=entrada if bruto else json.dumps(entrada),
                          env={'HOME': str(h), 'PATH': os.environ['PATH']}, capture_output=True, text=True)


def uso(h, ferramenta='Edit', sessao='s1', **tool_input):
    return hook(h, {'hook_event_name': 'PostToolUse', 'session_id': sessao, 'tool_name': ferramenta,
                    'tool_input': tool_input or {'file_path': TAREFA}})


def texto(r):
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)['hookSpecificOutput']['additionalContext'] if r.stdout else ''


def envelhece(h, marca, minutos):
    f = h / '.local' / 'state' / 'claude-esforco' / marca
    f.parent.mkdir(parents=True, exist_ok=True)
    f.touch()
    t = time.time() - minutos * 60
    os.utime(str(f), (t, t))


def test_estado_de_tarefa_ganha_a_frase_do_lembrar():
    for ferramenta in ('Edit', 'Write'):
        t = texto(uso(novo_home(), ferramenta))
        assert t == ESTADO + ' ' + LEMBRAR, t


def test_readme_commit_e_inicio_ficam_sem_a_frase():
    t = texto(uso(novo_home(), file_path='/x/.claude/README.md'))
    assert t == ESTADO, t
    t = texto(uso(novo_home(), 'Bash', command='git commit -m x'))
    assert t == COMMIT, t
    h = novo_home()
    (h / '.claude' / 'session').mkdir(parents=True)
    (h / '.claude' / 'session' / 's1.json').write_text(json.dumps({'task': '[1] - A'}))
    r = hook(h, {'hook_event_name': 'UserPromptSubmit', 'session_id': 's1', 'prompt': 'oi'})
    assert r.returncode == 0 and r.stdout == INICIO + '\n', r.stdout


def test_limite_de_20_minutos_entre_lembretes():
    h = novo_home()
    assert texto(uso(h))
    assert texto(uso(h)) == ''
    envelhece(h, 'lembrete-commit-s1', 19)
    assert texto(uso(h)) == ''
    envelhece(h, 'lembrete-commit-s1', 21)
    assert texto(uso(h))


def test_nota_recente_no_diario_silencia_e_antiga_nao():
    h = novo_home()
    envelhece(h, 'nota-s1', 19)
    assert texto(uso(h)) == ''
    envelhece(h, 'nota-s1', 21)
    assert texto(uso(h))


def test_entrada_invalida_nao_falha_nem_fala():
    h = novo_home()
    for r in (hook(h, 'não é json', bruto=True), hook(h, '', bruto=True), uso(h, sessao='../x')):
        assert r.returncode == 0 and r.stdout == '', (r.returncode, r.stdout)


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
