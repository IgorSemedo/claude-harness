#!/usr/bin/env python3
"""Testes de relatorio.py. Rodar: python3 relatorio_test.py (HOME falso, repositórios git temporários, sem ssh real)."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = str(Path(__file__).resolve().parent / 'relatorio.py')
DIA = '2026-12-15'


def novo_home():
    h = Path(tempfile.mkdtemp(prefix='relatorio-test-'))
    (h / '.claude' / 'session').mkdir(parents=True)
    (h / '.local' / 'state' / 'claude-esforco').mkdir(parents=True)
    (h / 'vault' / 'Trabalho' / '50-Diario').mkdir(parents=True)
    return h


def hook(h, linhas):
    """linhas: (hhmm, sessao, tipo, task|None)"""
    with open(str(h / '.local' / 'state' / 'claude-esforco' / ('%s.jsonl' % DIA)), 'a') as f:
        for hhmm, s, tipo, task in linhas:
            d = {'ts': '%sT%s:00-0300' % (DIA, hhmm), 'sessao': s, 'cwd': '/x', 'tipo': tipo}
            if task:
                d['task'] = task
            f.write(json.dumps(d) + '\n')


def diario(h, texto):
    (h / 'vault' / 'Trabalho' / '50-Diario' / ('%s.md' % DIA)).write_text('---\ntipo: diario\n---\n\n# %s\n\n%s\n' % (DIA, texto))


def git_commit(repo, hhmm, msg):
    repo.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TZ='America/Sao_Paulo', GIT_AUTHOR_DATE='%sT%s:00-0300' % (DIA, hhmm),
               GIT_COMMITTER_DATE='%sT%s:00-0300' % (DIA, hhmm), GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@x',
               GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@x')
    if not (repo / '.git').exists():
        subprocess.run(['git', 'init', '-q', str(repo)], env=env, check=True)
    subprocess.run(['git', '-C', str(repo), 'commit', '-q', '--allow-empty', '-m', msg], env=env, check=True)


def rodar(h, vms=''):
    env = dict(os.environ, HOME=str(h), TZ='America/Sao_Paulo', RELATORIO_VMS=vms)
    r = subprocess.run([sys.executable, SCRIPT, DIA], env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def tarefa(d, chave):
    return [t for t in d['tarefas'] if t['chave'] == chave][0]


def tipos(d):
    return sorted(v['tipo'] for v in d['validacoes'])


BLOCO = '## 09:00 | TASK@165702: A <!-- sessao:s1 -->\n- 09:05 Ajustei o período.\n- 09:11 Rodei as suítes.'


def test_dia_completo_sem_pendencias():
    h = novo_home()
    hook(h, [('09:00', 's1', 'task', '[165702] - A'), ('09:10', 's1', 'prompt', None), ('09:12', 's1', 'stop', None)])
    diario(h, BLOCO)
    d = rodar(h)
    t = tarefa(d, '165702')
    assert t['tempo']['duracao'] == '0h12' and t['tempo']['fonte'] == 'hook' and len(t['bullets']) == 2, t
    assert d['validacoes'] == [] and d['adesao'] == {'sessoes_com_tempo': 1, 'sessoes_com_nota': 1, 'percentual': 100}, d


def test_tempo_sem_nota_e_adesao_baixa():
    h = novo_home()
    hook(h, [('09:00', 's1', 'task', '[165702] - A'), ('09:12', 's1', 'stop', None),
             ('10:00', 's2', 'task', '[168914] - B'), ('10:30', 's2', 'stop', None)])
    diario(h, BLOCO)
    d = rodar(h)
    assert tipos(d) == ['bloco_sem_nota'] and d['validacoes'][0]['tarefa'] == '168914', d['validacoes']
    assert d['adesao']['percentual'] == 50, d['adesao']


def test_nota_fora_da_janela():
    h = novo_home()
    hook(h, [('09:00', 's1', 'task', '[165702] - A'), ('09:12', 's1', 'stop', None)])
    diario(h, BLOCO + '\n- 14:00 Anotei muito depois.')
    d = rodar(h)
    assert tipos(d) == ['nota_fora_da_janela'] and d['validacoes'][0]['hora'] == '14:00', d['validacoes']


def test_formato_escrito_a_mao_e_apontado():
    h = novo_home()
    hook(h, [('09:00', 's1', 'task', '[165702] - A'), ('09:12', 's1', 'stop', None)])
    diario(h, BLOCO + '\n- 09:10 Commitei f84634a2a7 no arquivo Relatorio.php.')
    d = rodar(h)
    v = [x for x in d['validacoes'] if x['tipo'] == 'formato']
    assert len(v) == 1 and 'hash de commit' in v[0]['detalhe'] and 'nome de arquivo' in v[0]['detalhe'], d['validacoes']


def test_nota_sem_hook_usa_o_intervalo_das_notas():
    h = novo_home()
    diario(h, BLOCO)
    d = rodar(h)
    t = tarefa(d, '165702')
    assert t['tempo']['fonte'] == 'diario' and t['tempo']['janelas'] == [['09:00', '09:11']], t['tempo']
    assert tipos(d) == ['nota_sem_tempo']


def test_duas_sessoes_da_mesma_tarefa_viram_uma_tarefa():
    h = novo_home()
    hook(h, [('09:00', 's1', 'task', '[165702] - A'), ('09:12', 's1', 'stop', None),
             ('11:00', 's3', 'task', '[165702] - A'), ('11:20', 's3', 'stop', None)])
    diario(h, BLOCO + '\n\n## 11:00 | TASK@165702: A <!-- sessao:s3 -->\n- 11:15 Publiquei o retorno no card.')
    d = rodar(h)
    assert len([t for t in d['tarefas'] if t['chave'] == '165702']) == 1
    t = tarefa(d, '165702')
    assert t['sessoes'] == ['s1', 's3'] and len(t['bullets']) == 3 and t['tempo']['duracao'] == '0h32', t


def test_sessoes_do_mesmo_card_com_titulos_diferentes_somam_o_tempo():
    h = novo_home()
    hook(h, [('09:00', 's1', 'task', '[165702] - ajustes da manha'), ('09:30', 's1', 'stop', None),
             ('14:00', 's2', 'task', '[165702] - ajustes da tarde'), ('14:20', 's2', 'stop', None)])
    diario(h, BLOCO)
    t = tarefa(rodar(h), '165702')
    assert t['tempo']['duracao'] == '0h50' and t['tempo']['janelas'] == [['09:00', '09:30'], ['14:00', '14:20']], t


def test_sem_task_e_sem_card():
    h = novo_home()
    diario(h, '## 09:00 | Sem task <!-- sessao:sx -->\n- 09:01 Fiz algo.\n\n## 10:00 | Sem card: harness <!-- sessao:sy -->\n- 10:01 Mexi no harness.')
    d = rodar(h)
    assert 'sem_task' in tipos(d)
    assert tarefa(d, '000')['titulo'] == 'harness'


def test_commits_do_vault_e_do_harness_por_card():
    h = novo_home()
    hook(h, [('09:00', 's1', 'task', '[165702] - A'), ('09:12', 's1', 'stop', None)])
    diario(h, BLOCO)
    git_commit(h / 'vault' / 'Trabalho', '09:30', 'tarefa@165702: T52 feita, PR na master')
    git_commit(h / 'vault' / 'Trabalho', '09:40', 'README: ajuste sem card')
    git_commit(h / '.claude', '10:00', 'diário: regra nova')
    d = rodar(h)
    assert [c['msg'] for c in tarefa(d, '165702')['commits']['vault']] == ['T52 feita, PR na master']
    assert [c['msg'] for c in tarefa(d, 'outros')['commits']['vault']] == ['README: ajuste sem card']
    assert [c['msg'] for c in tarefa(d, '000')['commits']['harness']] == ['diário: regra nova']


def test_vm_sem_resposta_vira_aviso_e_nao_quebra():
    h = novo_home()
    diario(h, BLOCO)
    d = rodar(h, vms='vm-que-nao-existe.invalid')
    assert 'vm-que-nao-existe.invalid' in d['vms_sem_resposta'], d['vms_sem_resposta']


def test_sem_nada_no_dia():
    d = rodar(novo_home())
    assert d['tarefas'] == [] and d['adesao']['percentual'] is None


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
