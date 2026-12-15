#!/usr/bin/env python3
"""Janelas de atividade por tarefa, a partir dos eventos do hook esforco-registro.sh.

Uso: janelas.py [AAAA-MM-DD] [--gap MIN] [--json]

Janela = eventos da mesma sessão e da mesma tarefa com intervalo de até MIN minutos entre um e outro
(padrão 30). É tempo de atividade na sessão, uma estimativa: não mede reunião nem trabalho fora do Claude.
Sessões sem evento do hook (anteriores a ele) entram pelas transcrições, marcadas como tal.
"""
import datetime as dt
import glob
import json
import os
import re
import sys

ESTADO = os.path.expanduser('~/.local/state/claude-esforco')
SESSOES = os.path.expanduser('~/.claude/session')
PROJETOS = os.path.expanduser('~/.claude/projects')
SEM_TASK = '(sem task)'
MARCA_TASK = re.compile(r'Referência de tarefa definida para esta sessão: \\?"(\[\d{3,7}\] - [^"\\]+)')


def ler_eventos(dia, estado=ESTADO):
    """Eventos gravados pelo hook no dia, como dicts com ts (datetime com fuso), sessao, tipo, cwd, task."""
    caminho = os.path.join(estado, f'{dia}.jsonl')
    eventos = []
    if not os.path.exists(caminho):
        return eventos
    with open(caminho, encoding='utf-8') as f:
        for linha in f:
            try:
                d = json.loads(linha)
                d['ts'] = dt.datetime.strptime(d['ts'], '%Y-%m-%dT%H:%M:%S%z')
            except (ValueError, KeyError):
                continue
            d['origem'] = 'hook'
            eventos.append(d)
    return eventos


def task_da_sessao(sessao, sessoes=SESSOES):
    """Task gravada pelo plugin da organização para a sessão ainda ativa, se houver."""
    try:
        with open(os.path.join(sessoes, f'{sessao}.json'), encoding='utf-8') as f:
            t = json.load(f).get('task')
        return t if isinstance(t, str) and t.strip() else None
    except (OSError, ValueError):
        return None


def eventos_de_transcricao(dia, sessoes_com_evento, projetos=PROJETOS, sessoes=SESSOES):
    """Atividade de sessões do dia que não têm evento do hook, lida dos horários das transcrições."""
    eventos = []
    for caminho in glob.glob(os.path.join(projetos, '*', '*.jsonl')):
        sessao = os.path.basename(caminho)[:-6]
        if sessao in sessoes_com_evento:
            continue
        task = task_da_sessao(sessao, sessoes)
        achados = []
        try:
            with open(caminho, encoding='utf-8') as f:
                for linha in f:
                    if task is None:
                        m = MARCA_TASK.search(linha)
                        if m:
                            task = m.group(1)
                    try:
                        d = json.loads(linha)
                        if d.get('type') not in ('user', 'assistant') or not d.get('timestamp'):
                            continue
                        ts = dt.datetime.fromisoformat(d['timestamp'].replace('Z', '+00:00')).astimezone()
                    except ValueError:
                        continue
                    if ts.strftime('%Y-%m-%d') == dia:
                        achados.append(ts)
        except OSError:
            continue
        for ts in achados:
            eventos.append({'ts': ts, 'sessao': sessao, 'tipo': 'transcricao', 'cwd': '', 'task': None,
                            'origem': 'transcricao', 'task_fallback': task})
    return eventos


def janelas(eventos, gap_min=30, fallback=None):
    """Agrupa eventos em janelas por sessão e tarefa. fallback: sessao -> task para sessões sem /task gravado."""
    fallback = fallback or {}
    gap = dt.timedelta(minutes=gap_min)
    por_sessao = {}
    for e in sorted(eventos, key=lambda e: e['ts']):
        por_sessao.setdefault(e['sessao'], []).append(e)
    saida = []
    for sessao, evs in por_sessao.items():
        tem_task_gravada = any(e['tipo'] in ('task', 'task-end') for e in evs)
        atual = None
        if not tem_task_gravada:
            atual = next((e.get('task_fallback') for e in evs if e.get('task_fallback')), None) or fallback.get(sessao)
        janela = None
        for e in evs:
            if e['tipo'] == 'task':
                atual = e.get('task')
            if janela and (e['ts'] - janela['fim'] > gap or janela['task'] != (atual or SEM_TASK)):
                saida.append(janela)
                janela = None
            if janela is None:
                janela = {'sessao': sessao, 'task': atual or SEM_TASK, 'inicio': e['ts'], 'fim': e['ts'],
                          'cwd': e.get('cwd', ''), 'eventos': 0, 'origem': e.get('origem', 'hook')}
            janela['fim'] = e['ts']
            janela['eventos'] += 1
            if e['tipo'] == 'task-end':
                saida.append(janela)
                janela = None
                atual = None
        if janela:
            saida.append(janela)
    return sorted(saida, key=lambda j: j['inicio'])


def unir(intervalos):
    """Une intervalos (inicio, fim) que se tocam; devolve a lista unida."""
    unidos = []
    for i, f in sorted(intervalos):
        if unidos and i <= unidos[-1][1]:
            unidos[-1] = (unidos[-1][0], max(unidos[-1][1], f))
        else:
            unidos.append((i, f))
    return unidos


def resumo(js):
    """Total por tarefa (sessões simultâneas na mesma tarefa não contam duas vezes) e sobreposições entre tarefas."""
    por_task = {}
    for j in js:
        por_task.setdefault(j['task'], []).append((j['inicio'], j['fim']))
    totais = {}
    for task, ints in por_task.items():
        unidos = unir(ints)
        totais[task] = {'blocos': unidos, 'duracao': sum((f - i for i, f in unidos), dt.timedelta())}
    sobreposicoes = []
    tasks = list(por_task)
    for a in range(len(tasks)):
        for b in range(a + 1, len(tasks)):
            for ia, fa in totais[tasks[a]]['blocos']:
                for ib, fb in totais[tasks[b]]['blocos']:
                    ini, fim = max(ia, ib), min(fa, fb)
                    if fim > ini:
                        sobreposicoes.append({'tasks': (tasks[a], tasks[b]), 'inicio': ini, 'fim': fim})
    return totais, sobreposicoes


def hm(d):
    return d.strftime('%H:%M')


def dur(td):
    m = int(td.total_seconds() // 60)
    return f'{m // 60}h{m % 60:02d}'


def main(argv):
    dia = dt.date.today().isoformat()
    gap = 30
    como_json = '--json' in argv
    args = [a for a in argv if a != '--json']
    if '--gap' in args:
        i = args.index('--gap')
        gap = int(args[i + 1])
        del args[i:i + 2]
    if args:
        dia = args[0]
    eventos = ler_eventos(dia)
    com_evento = {e['sessao'] for e in eventos}
    eventos += eventos_de_transcricao(dia, com_evento)
    fallback = {e['sessao']: task_da_sessao(e['sessao']) for e in eventos}
    js = janelas(eventos, gap, {k: v for k, v in fallback.items() if v})
    totais, sobre = resumo(js)
    if como_json:
        print(json.dumps({
            'dia': dia, 'gap_min': gap,
            'janelas': [{**j, 'inicio': hm(j['inicio']), 'fim': hm(j['fim'])} for j in js],
            'tarefas': {t: {'duracao': dur(v['duracao']), 'blocos': [[hm(i), hm(f)] for i, f in v['blocos']]}
                        for t, v in totais.items()},
            'sobreposicoes': [{'tasks': s['tasks'], 'inicio': hm(s['inicio']), 'fim': hm(s['fim'])} for s in sobre],
        }, ensure_ascii=False, indent=2))
        return
    print(f'{dia} (janela quebra com intervalo acima de {gap} min; estimativa de atividade, não cronômetro)')
    if not js:
        print('Sem atividade registrada nesse dia.')
        return
    for t, v in sorted(totais.items(), key=lambda kv: kv[1]['blocos'][0][0]):
        print(f"- {t}: {dur(v['duracao'])} | " + ', '.join(f'{hm(i)}-{hm(f)}' for i, f in v['blocos']))
    origens = sorted({j['origem'] for j in js})
    print('Fontes: ' + ', '.join('eventos do hook' if o == 'hook' else 'transcrição (sem hook)' for o in origens))
    for s in sobre:
        print(f"Sobreposição: {s['tasks'][0]} e {s['tasks'][1]} entre {hm(s['inicio'])} e {hm(s['fim'])}")


if __name__ == '__main__':
    main(sys.argv[1:])
