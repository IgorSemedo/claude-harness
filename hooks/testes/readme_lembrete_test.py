#!/usr/bin/env python3
"""Testes do readme-lembrete.sh. Rodar: python3 readme_lembrete_test.py
Cada teste usa um HOME falso com um repositório git em ~/.claude; o harness de verdade nunca é lido."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

HOOK = str(Path(__file__).resolve().parents[1] / 'readme-lembrete.sh')


def novo_home():
    h = Path(tempfile.mkdtemp(prefix='readme-lembrete-'))
    (h / '.claude').mkdir()
    git(h, 'init', '-q')
    return h


def git(h, *args, data=None):
    env = {'HOME': str(h), 'PATH': os.environ['PATH'], 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t',
           'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}
    if data:
        env['GIT_COMMITTER_DATE'] = env['GIT_AUTHOR_DATE'] = data
    subprocess.run(['git', '-C', str(h / '.claude'), *args], env=env, check=True, capture_output=True)


def commita(h, arquivos, data=None):
    for a in arquivos:
        f = h / '.claude' / a
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f.read_text() + 'x\n' if f.exists() else 'x\n')
    git(h, 'add', '.')
    git(h, 'commit', '-q', '-m', 'm', data=data)


def hook(h, comando='git commit -m x', sessao='s1', bruto=None):
    entrada = bruto if bruto is not None else json.dumps({'hook_event_name': 'PostToolUse', 'session_id': sessao,
                                                           'tool_name': 'Bash', 'tool_input': {'command': comando}})
    return subprocess.run([HOOK], input=entrada, env={'HOME': str(h), 'PATH': os.environ['PATH']},
                          capture_output=True, text=True)


def texto(r):
    return json.loads(r.stdout)['hookSpecificOutput']['additionalContext'] if r.stdout else ''


def test_commit_no_harness_sem_readme_lembra_uma_vez():
    h = novo_home()
    commita(h, ['hooks/novo.sh'])
    t = texto(hook(h))
    assert 'hooks/novo.sh' in t and 'O que existe' in t and 'harness-check' in t, t
    assert hook(h).stdout == ''  # mesmo commit, mesma sessão


def test_commit_novo_lembra_de_novo_e_outra_sessao_tambem():
    h = novo_home()
    commita(h, ['skills/a/SKILL.md'])
    assert hook(h).stdout and hook(h, sessao='s2').stdout
    commita(h, ['agents/B.md'])
    assert 'agents/B.md' in texto(hook(h))


def test_commit_com_readme_junto_nao_lembra():
    h = novo_home()
    commita(h, ['hooks/novo.sh', 'README.md'])
    assert hook(h).stdout == ''


def test_commit_so_de_readme_claude_md_ou_testes_nao_lembra():
    h = novo_home()
    commita(h, ['CLAUDE.md'])
    assert hook(h).stdout == ''
    commita(h, ['hooks/testes/x_test.py'])
    assert hook(h).stdout == ''
    commita(h, ['skills/a/a_test.py'])
    assert hook(h).stdout == ''


def test_settings_e_fluxos_contam():
    h = novo_home()
    commita(h, ['settings.json'])
    assert 'settings.json' in texto(hook(h))
    commita(h, ['fluxos/p/fluxo.md'])
    assert 'fluxos/p/fluxo.md' in texto(hook(h))


def test_commit_antigo_ou_comando_que_nao_e_commit_nao_lembra():
    h = novo_home()
    commita(h, ['hooks/velho.sh'], data='2020-01-01T10:00:00')
    assert hook(h).stdout == ''
    commita(h, ['hooks/novo.sh'])
    assert hook(h, 'git status').stdout == '' and hook(h, 'ls hooks').stdout == ''


def test_sem_repositorio_sessao_invalida_ou_entrada_ruim_nao_quebram():
    h = Path(tempfile.mkdtemp(prefix='readme-lembrete-'))
    (h / '.claude').mkdir()
    assert hook(h).returncode == 0 and hook(h).stdout == ''
    h2 = novo_home()
    commita(h2, ['hooks/n.sh'])
    assert hook(h2, sessao='../x').stdout == ''
    assert hook(h2, bruto='não é json').returncode == 0


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
