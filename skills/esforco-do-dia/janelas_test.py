#!/usr/bin/env python3
"""Testes de janelas.py. Rodar: python3 janelas_test.py (sem dependência; falha com AssertionError)."""
import datetime as dt
import json
import os
import tempfile

import janelas as J

TZ = dt.timezone(dt.timedelta(hours=-3))


def ev(hhmm, tipo, sessao='s1', task=None, cwd='/x'):
    h, m = map(int, hhmm.split(':'))
    d = {'ts': dt.datetime(2026, 12, 15, h, m, tzinfo=TZ), 'sessao': sessao, 'tipo': tipo, 'cwd': cwd}
    if task:
        d['task'] = task
    return d


def minutos(td):
    return int(td.total_seconds() // 60)


def test_intervalo_longo_separa_janelas():
    js = J.janelas([ev('09:00', 'task', task='[1] - A'), ev('09:10', 'stop'), ev('09:20', 'prompt'),
                    ev('09:25', 'stop'), ev('11:00', 'prompt'), ev('11:05', 'stop')])
    assert [(J.hm(j['inicio']), J.hm(j['fim'])) for j in js] == [('09:00', '09:25'), ('11:00', '11:05')]
    totais, _ = J.resumo(js)
    assert minutos(totais['[1] - A']['duracao']) == 30


def test_intervalo_no_limite_nao_separa():
    js = J.janelas([ev('09:00', 'task', task='[1] - A'), ev('09:30', 'stop')], gap_min=30)
    assert len(js) == 1 and minutos(js[0]['fim'] - js[0]['inicio']) == 30


def test_troca_de_task_na_sessao():
    js = J.janelas([ev('09:00', 'task', task='[1] - A'), ev('09:10', 'stop'), ev('09:20', 'task-end'),
                    ev('09:25', 'task', task='[2] - B'), ev('09:40', 'stop')])
    assert [(j['task'], J.hm(j['inicio']), J.hm(j['fim'])) for j in js] == [
        ('[1] - A', '09:00', '09:20'), ('[2] - B', '09:25', '09:40')]


def test_evento_antes_do_task_fica_sem_task():
    js = J.janelas([ev('09:00', 'prompt'), ev('09:05', 'task', task='[1] - A'), ev('09:10', 'stop')])
    assert [j['task'] for j in js] == [J.SEM_TASK, '[1] - A']


def test_sessao_sem_task_gravado_usa_fallback():
    js = J.janelas([ev('09:00', 'prompt'), ev('09:10', 'stop')], fallback={'s1': '[9] - Z'})
    assert js[0]['task'] == '[9] - Z'


def test_fallback_nao_vale_se_a_sessao_gravou_task():
    js = J.janelas([ev('09:00', 'task-end'), ev('09:10', 'prompt')], fallback={'s1': '[9] - Z'})
    assert all(j['task'] == J.SEM_TASK for j in js)


def test_duas_sessoes_na_mesma_task_nao_contam_duas_vezes():
    js = J.janelas([ev('09:00', 'task', 's1', '[1] - A'), ev('09:30', 'stop', 's1'),
                    ev('09:15', 'task', 's2', '[1] - A'), ev('09:45', 'stop', 's2')])
    totais, sobre = J.resumo(js)
    assert minutos(totais['[1] - A']['duracao']) == 45 and not sobre


def test_sobreposicao_entre_tasks_e_apontada():
    js = J.janelas([ev('09:00', 'task', 's1', '[1] - A'), ev('09:30', 'stop', 's1'),
                    ev('09:10', 'task', 's2', '[2] - B'), ev('09:40', 'stop', 's2')])
    _, sobre = J.resumo(js)
    assert len(sobre) == 1 and J.hm(sobre[0]['inicio']) == '09:10' and J.hm(sobre[0]['fim']) == '09:30'


def test_ler_eventos_ignora_linha_ruim():
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, '2026-12-15.jsonl'), 'w', encoding='utf-8') as f:
            f.write(json.dumps({'ts': '2026-12-15T09:00:00-0300', 'sessao': 's', 'tipo': 'prompt', 'cwd': '/'}) + '\n')
            f.write('lixo\n')
            f.write(json.dumps({'sessao': 's'}) + '\n')
        evs = J.ler_eventos('2026-12-15', d)
        assert len(evs) == 1 and evs[0]['ts'].utcoffset() == dt.timedelta(hours=-3)
        assert J.ler_eventos('2026-12-14', d) == []


if __name__ == '__main__':
    testes = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
    for t in testes:
        t()
    print(f'{len(testes)} testes ok')
