#!/usr/bin/env python3
"""Testes de hooks/diario-lembrete.sh. Rodar: python3 lembrete_test.py (HOME falso; nunca toca no estado real)."""
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

HOOK = str(Path(__file__).resolve().parents[2] / 'hooks' / 'diario-lembrete.sh')


def novo_home(task='[165702] - Relatório', sessao='s1'):
    h = Path(tempfile.mkdtemp(prefix='lembrete-test-'))
    (h / '.claude' / 'session').mkdir(parents=True)
    if task:
        (h / '.claude' / 'session' / ('%s.json' % sessao)).write_text(json.dumps({'task': task}))
    return h


def hook(h, entrada, bruto=False):
    env = dict(os.environ, HOME=str(h))
    return subprocess.run([HOOK], input=entrada if bruto else json.dumps(entrada), env=env, capture_output=True, text=True)


def prompt(h, texto='oi', sessao='s1'):
    return hook(h, {'hook_event_name': 'UserPromptSubmit', 'session_id': sessao, 'prompt': texto})


def bash(h, comando, sessao='s1', ferramenta='Bash'):
    return hook(h, {'hook_event_name': 'PostToolUse', 'session_id': sessao, 'tool_name': ferramenta,
                    'tool_input': {'command': comando}})


def estado(h):
    return h / '.local' / 'state' / 'claude-esforco'


def test_inicio_lembra_uma_vez_depois_da_task():
    h = novo_home()
    r = prompt(h)
    assert r.returncode == 0 and '[165702] - Relatório' in r.stdout and 'diario.py' in r.stdout, r.stdout
    assert prompt(h).stdout == ''


def test_inicio_espera_a_task_existir():
    h = novo_home(task=None)
    assert prompt(h).stdout == '' and not (estado(h) / 'lembrete-inicio-s1').exists()
    (h / '.claude' / 'session' / 's1.json').write_text(json.dumps({'task': '[1] - A'}))
    assert 'diario.py' in prompt(h).stdout


def test_inicio_ignora_relatorio_de_subagente_e_sessao_invalida():
    h = novo_home()
    assert prompt(h, 'Another Claude session sent a message: x').stdout == ''
    assert prompt(h, 'oi', sessao='../x').stdout == ''
    assert hook(h, 'não é json', bruto=True).returncode == 0


def commit_gera_lembrete(h, comando, sessao='s1'):
    r = bash(h, comando, sessao)
    assert r.returncode == 0
    if not r.stdout:
        return False
    j = json.loads(r.stdout)['hookSpecificOutput']
    assert j['hookEventName'] == 'PostToolUse' and 'diario.py' in j['additionalContext']
    return True


def test_commit_lembra_e_nao_repete_dentro_do_intervalo():
    h = novo_home()
    assert commit_gera_lembrete(h, 'git commit -m "x"')
    assert not commit_gera_lembrete(h, 'git commit -m "y"')


def test_variacoes_de_commit():
    for c in ['git add a && git commit -m x', "ssh nexus 'git -C /sistema/nexus commit -m \"x\"'", 'git -C ~/vault/Trabalho commit -q -m x',
              'cd /x; git commit']:
        assert commit_gera_lembrete(novo_home(), c), c


def test_outros_comandos_nao_lembram():
    h = novo_home()
    for c in ['git status', 'git log --oneline', 'ls commit', 'git show abc | grep commit', 'echo commit', 'gitk commit']:
        assert not commit_gera_lembrete(h, c), c
    assert commit_gera_lembrete(h, 'git commit -m x')  # depois de comandos comuns, o commit de verdade ainda lembra
    assert not bash(novo_home(), 'git commit -m x', ferramenta='Edit').stdout


def test_nota_recente_silencia_e_antiga_nao():
    h = novo_home()
    estado(h).mkdir(parents=True)
    nota = estado(h) / 'nota-s1'
    nota.touch()
    assert not commit_gera_lembrete(h, 'git commit -m x')
    velho = time.time() - 1800
    os.utime(str(nota), (velho, velho))
    assert commit_gera_lembrete(h, 'git commit -m x')


def test_sessoes_nao_se_misturam():
    h = novo_home()
    assert commit_gera_lembrete(h, 'git commit -m x', sessao='s1')
    assert commit_gera_lembrete(h, 'git commit -m x', sessao='s2')


def edita_gera_lembrete(h, caminho, ferramenta='Edit', sessao='s1'):
    r = hook(h, {'hook_event_name': 'PostToolUse', 'session_id': sessao, 'tool_name': ferramenta,
                 'tool_input': {'file_path': caminho}})
    assert r.returncode == 0
    if not r.stdout:
        return False
    j = json.loads(r.stdout)['hookSpecificOutput']
    assert j['hookEventName'] == 'PostToolUse' and 'diario.py' in j['additionalContext'] and 'Estado atualizado' in j['additionalContext']
    return True


def test_estado_editado_lembra_e_nao_repete_dentro_do_intervalo():
    h = novo_home()
    assert edita_gera_lembrete(h, '/home/x/vault/Trabalho/10-Tarefas/nexus/tarefa@168914/estado.md')
    assert not edita_gera_lembrete(h, '/home/x/vault/Trabalho/10-Tarefas/nexus/tarefa@168914/estado.md', ferramenta='Write')


def test_estado_do_harness_tambem_lembra():
    assert edita_gera_lembrete(novo_home(), str(Path.home() / '.claude' / 'README.md'), ferramenta='Write')
    assert edita_gera_lembrete(novo_home(), '/home/x/.claude/README.md')


def test_outros_arquivos_nao_lembram_pelo_estado():
    h = novo_home()
    for c in ['/repo/src/estado.md', '/repo/README.md', '/x/tarefa@1/spec.md', '/x/vault/Trabalho/50-Diario/2026-12-16.md',
              '/x/tarefa@1/estado.md.bak', '/x/outro/.claude/README.md.old', '']:
        assert not edita_gera_lembrete(h, c), c


def test_estado_e_commit_dividem_o_mesmo_intervalo():
    h = novo_home()
    assert edita_gera_lembrete(h, '/x/vault/Trabalho/10-Tarefas/n/tarefa@1/estado.md')
    assert not commit_gera_lembrete(h, 'git commit -m x')
    h2 = novo_home()
    assert commit_gera_lembrete(h2, 'git commit -m x')
    assert not edita_gera_lembrete(h2, '/x/vault/Trabalho/10-Tarefas/n/tarefa@1/estado.md')


def test_estado_com_nota_recente_silencia():
    h = novo_home()
    estado(h).mkdir(parents=True)
    (estado(h) / 'nota-s1').touch()
    assert not edita_gera_lembrete(h, '/x/vault/Trabalho/10-Tarefas/n/tarefa@1/estado.md')


def test_todo_hook_do_settings_e_executavel():
    raiz = Path(__file__).resolve().parents[2]
    cfg = json.loads((raiz / 'settings.json').read_text())
    comandos = [h['command'] for grupos in cfg['hooks'].values() for g in grupos for h in g['hooks']]
    scripts = [c.replace('~/.claude/', '') for c in comandos if c.startswith('~/.claude/hooks/')]
    assert scripts
    for rel in scripts:
        assert os.access(str(raiz / rel), os.X_OK), 'sem permissão de execução: ' + rel


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
