#!/usr/bin/env python3
"""Dossiê do dia para o agente relator: junta o diário, as janelas do hook, os commits e as validações.

Uso: python3 relatorio.py [AAAA-MM-DD] [--gap MIN]   (JSON na saída; padrão: hoje, intervalo de 60 min)

Só lê. Fontes: ~/vault/Trabalho/50-Diario/AAAA-MM-DD.md (blocos que cada sessão escreveu), janelas.py (hook de tempo),
git do vault, do harness e das VMs (RELATORIO_VMS, padrão "nexus monitoria"; vazio desliga). Quem escreve o
texto do status report é o agente; este script só reúne e confere, sem inventar nada.
"""
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import diario  # noqa: E402  (regras de formato do bullet)

CABECALHO = re.compile(r'^## (\d{2}:\d{2}) \| (.+?) <!-- sessao:([A-Za-z0-9_-]+) -->\s*$')
BULLET = re.compile(r'^- (\d{2}:\d{2}) (.+)$')
TOLERANCIA_MIN = 10
SEM_CARD, SEM_TASK = '000', 'sem-task'


def minutos(hm):
    h, m = hm.split(':')
    return int(h) * 60 + int(m)


def duracao(min_):
    return '%dh%02d' % (min_ // 60, min_ % 60)


def chave_da_label(label):
    """Rótulo do bloco do diário ou /task da janela para a chave da tarefa: card, '000' ou 'sem-task'."""
    m = re.match(r'^TASK@(\d+):', label) or re.match(r'^\[(\d+)\]', label)
    if m:
        return m.group(1).zfill(3) if int(m.group(1)) == 0 else m.group(1)
    if label.startswith('Sem card'):
        return SEM_CARD
    return SEM_TASK


def titulo_da_label(label):
    label = re.sub(r'^(TASK@\d+:|Sem card:)\s*', '', label)
    label = re.sub(r'^\[\d+\]\s*-\s*', '', label)
    return label.strip()


def juntar_blocos(blocos):
    """Ordena os blocos [ini, fim] e funde os que se tocam, para o mesmo card com títulos de /task diferentes somar o tempo."""
    juntos = []
    for ini, fim in sorted(blocos, key=lambda b: minutos(b[0])):
        if juntos and minutos(ini) <= minutos(juntos[-1][1]):
            if minutos(fim) > minutos(juntos[-1][1]):
                juntos[-1][1] = fim
        else:
            juntos.append([ini, fim])
    return juntos


def ler_diario(caminho):
    """Blocos do diário: lista de {sessao, chave, label, inicio, bullets[{hora,texto}]}."""
    blocos = []
    if not caminho.exists():
        return blocos
    atual = None
    for linha in caminho.read_text().split('\n'):
        m = CABECALHO.match(linha)
        if m:
            atual = {'sessao': m.group(3), 'label': m.group(2), 'inicio': m.group(1),
                     'chave': chave_da_label(m.group(2)), 'bullets': []}
            blocos.append(atual)
            continue
        if linha.startswith('## '):
            atual = None
            continue
        b = BULLET.match(linha)
        if b and atual is not None:
            atual['bullets'].append({'hora': b.group(1), 'texto': b.group(2)})
    return blocos


def janelas_do_dia(dia, gap):
    r = subprocess.run([sys.executable, str(AQUI / 'janelas.py'), dia, '--json', '--gap', str(gap)],
                       capture_output=True, text=True, env=os.environ)
    try:
        return json.loads(r.stdout)
    except ValueError:
        return {'janelas': [], 'tarefas': {}, 'sobreposicoes': []}


def git_log(repo, dia, formato):
    r = subprocess.run(['git', '-C', str(repo), 'log', '--all', '--no-merges', '--since=%s 00:00' % dia,
                        '--until=%s 23:59' % dia, '--date=format:%H:%M', '--format=' + formato],
                       capture_output=True, text=True)
    return [l for l in r.stdout.split('\n') if l.strip()]


def commits_vault_e_harness(home, dia):
    vault, harness = [], []
    for l in git_log(home / 'vault' / 'Trabalho', dia, '%ad|%s'):
        hora, msg = l.split('|', 1)
        m = re.match(r'^tarefa@(\d+):\s*(.*)$', msg)
        vault.append({'hora': hora, 'card': m.group(1) if m else None, 'msg': m.group(2) if m else msg})
    for l in git_log(home / '.claude', dia, '%ad|%s'):
        hora, msg = l.split('|', 1)
        harness.append({'hora': hora, 'msg': msg})
    return vault, harness


SCRIPT_VM = ('for r in /sistema/*/ /usr/src/nexomni/; do [ -d "$r/.git" ] || continue; '
             'git -C "$r" log --all --no-merges --author="$(git -C "$r" config user.email)" '
             '--since="%(d)s 00:00" --until="%(d)s 23:59" --date=format:%%H:%%M '
             '--format="$(basename "$r")|%%ad|%%D|%%s"; done')


def commits_vms(dia):
    vms = os.environ.get('RELATORIO_VMS', 'nexus monitoria').split()
    commits, erros = [], {}
    for vm in vms:
        try:
            r = subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=5', vm, SCRIPT_VM % {'d': dia}],
                               capture_output=True, text=True, timeout=40)
        except subprocess.TimeoutExpired:
            erros[vm] = 'sem resposta'
            continue
        if r.returncode != 0:
            erros[vm] = (r.stderr.strip().split('\n')[-1] or 'falhou')[:120]
            continue
        for l in sorted(set(r.stdout.split('\n'))):
            partes = l.split('|', 3)
            if len(partes) < 4:
                continue
            repo, hora, refs, msg = partes
            m = re.match(r'^task@(\d+)\s*::\s*(.*)$', msg) or None
            card = m.group(1) if m else None
            if not card:
                n = re.search(r'(?:task|tarefa|card)[-_@/]?(\d{5,7})|\b(\d{6})\b', refs)
                card = (n.group(1) or n.group(2)) if n else None
            commits.append({'vm': vm, 'repo': repo, 'hora': hora, 'card': card, 'msg': m.group(2) if m else msg})
    return commits, erros


def main(argv):
    dia = date.today().isoformat()
    gap = 60
    args = list(argv)
    if '--gap' in args:
        i = args.index('--gap')
        gap = int(args[i + 1])
        del args[i:i + 2]
    if args:
        dia = args[0]
    home = Path.home()

    blocos_d = ler_diario(home / 'vault' / 'Trabalho' / '50-Diario' / ('%s.md' % dia))
    jan = janelas_do_dia(dia, gap)
    vault, harness = commits_vault_e_harness(home, dia)
    vms, erros_vm = commits_vms(dia)

    # Agrupa por tarefa (card), juntando sessões diferentes da mesma tarefa.
    por = {}

    def item(chave, titulo=''):
        return por.setdefault(chave, {'chave': chave, 'titulo': titulo, 'sessoes': set(), 'janelas': [], 'fonte_tempo': set(),
                                      'bullets': [], 'commits': {'vault': [], 'vms': [], 'harness': []}})

    for task, v in jan.get('tarefas', {}).items():
        it = item(chave_da_label(task), titulo_da_label(task))
        it['janelas'] = juntar_blocos(it['janelas'] + v['blocos'])
    for j in jan.get('janelas', []):
        it = item(chave_da_label(j['task']), titulo_da_label(j['task']))
        it['sessoes'].add(j['sessao'])
        it['fonte_tempo'].add(j['origem'])
    for b in blocos_d:
        it = item(b['chave'], titulo_da_label(b['label']))
        it['sessoes'].add(b['sessao'])
        it['titulo'] = it['titulo'] or titulo_da_label(b['label'])
        it.setdefault('inicio_diario', b['inicio'])
        for x in b['bullets']:
            it['bullets'].append({**x, 'sessao': b['sessao']})
    for c in vault:
        item(c['card'] or 'outros')['commits']['vault'].append({'hora': c['hora'], 'msg': c['msg']})
    for c in vms:
        item(c['card'] or 'outros')['commits']['vms'].append(
            {k: c[k] for k in ('vm', 'repo', 'hora', 'msg')})
    if harness:
        item(SEM_CARD)['commits']['harness'] = harness

    validacoes = []
    saida = []
    for chave, it in sorted(por.items(), key=lambda kv: (kv[1]['janelas'][0][0] if kv[1]['janelas'] else
                                                           kv[1].get('inicio_diario', '99:99'))):
        it['bullets'].sort(key=lambda b: b['hora'])
        tem_tempo = bool(it['janelas'])
        tem_nota = bool(it['bullets'])
        origem_tempo = sorted(it.pop('fonte_tempo'))
        if tem_tempo:
            total = sum(minutos(f) - minutos(i) for i, f in it['janelas'])
            tempo = {'janelas': it['janelas'], 'duracao': duracao(total), 'fonte': '+'.join(origem_tempo)}
        elif tem_nota:
            horas = [minutos(b['hora']) for b in it['bullets']] + [minutos(it['inicio_diario'])]
            ini, fim = min(horas), max(horas)
            tempo = {'janelas': [['%02d:%02d' % divmod(ini, 60), '%02d:%02d' % divmod(fim, 60)]],
                     'duracao': duracao(fim - ini), 'fonte': 'diario'}
        else:
            tempo = None
        if chave not in ('outros',):
            nome = chave
            if tem_tempo and not tem_nota:
                validacoes.append({'tipo': 'bloco_sem_nota', 'tarefa': nome,
                                   'detalhe': 'tem tempo registrado e nenhuma nota no diário; usar commits e transcrição'})
            if tem_nota and not tem_tempo:
                validacoes.append({'tipo': 'nota_sem_tempo', 'tarefa': nome,
                                   'detalhe': 'tem nota e nenhuma janela do hook; o tempo é só o intervalo das notas'})
            if tem_tempo and tem_nota and 'hook' in origem_tempo:
                for b in it['bullets']:
                    h = minutos(b['hora'])
                    if not any(minutos(i) - TOLERANCIA_MIN <= h <= minutos(f) + TOLERANCIA_MIN for i, f in it['janelas']):
                        validacoes.append({'tipo': 'nota_fora_da_janela', 'tarefa': nome, 'hora': b['hora'],
                                           'detalhe': 'nota fora de qualquer janela de atividade da tarefa'})
            for b in it['bullets']:
                ms = diario.motivos(b['texto'])
                if ms:
                    validacoes.append({'tipo': 'formato', 'tarefa': nome, 'hora': b['hora'], 'detalhe': ', '.join(ms)})
        if chave == SEM_TASK:
            validacoes.append({'tipo': 'sem_task', 'tarefa': chave, 'detalhe': 'sessão sem /task; atribuir a um card'})
        saida.append({'chave': chave, 'titulo': it['titulo'], 'sessoes': sorted(it['sessoes']), 'tempo': tempo,
                      'bullets': it['bullets'], 'commits': it['commits'],
                      'transcricoes': sorted(str(p) for s in it['sessoes']
                                             for p in (home / '.claude' / 'projects').glob('*/%s.jsonl' % s))})

    for s in jan.get('sobreposicoes', []):
        validacoes.append({'tipo': 'sobreposicao', 'tarefa': ' e '.join(chave_da_label(t) for t in s['tasks']),
                           'detalhe': 'atividade nas duas tarefas entre %s e %s; dividir o tempo com o usuário' % (s['inicio'], s['fim'])})
    sess_tempo = {j['sessao'] for j in jan.get('janelas', [])}
    sess_nota = {b['sessao'] for b in blocos_d if b['bullets']}
    com_ambos = sess_tempo & sess_nota
    adesao = {'sessoes_com_tempo': len(sess_tempo), 'sessoes_com_nota': len(sess_tempo & sess_nota),
              'percentual': round(100 * len(com_ambos) / len(sess_tempo)) if sess_tempo else None}
    fontes = sorted({j['origem'] for j in jan.get('janelas', [])})

    print(json.dumps({'dia': dia, 'gap_min': gap, 'fonte_do_tempo': fontes, 'tarefas': saida,
                      'validacoes': validacoes, 'adesao': adesao, 'vms_sem_resposta': erros_vm,
                      'sobreposicoes': jan.get('sobreposicoes', [])}, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
