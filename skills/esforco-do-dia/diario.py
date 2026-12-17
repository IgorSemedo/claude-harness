#!/usr/bin/env python3
"""Anota um bullet no bloco desta sessão do diário do dia (~/vault/Trabalho/50-Diario/AAAA-MM-DD.md).

Uso: python3 diario.py "Resultado em uma frase, primeira pessoa, passado"

A sessão se identifica por CLAUDE_CODE_SESSION_ID; o card vem de ~/.claude/session/<id>.json (a /task).
Cada sessão escreve só no próprio bloco, então várias sessões gravam ao mesmo tempo sem se misturar.
Recusa (código 2) bullet com hash, nome de arquivo, termo interno de fluxo ou segredo.
DIARIO_AGORA (ISO, hora local) existe só para teste.
"""
import fcntl
import json
import os
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ID_OK = re.compile(r'^[A-Za-z0-9_-]+$')
TASK_RE = re.compile(r'^\[(\d{1,7})\]\s*-\s*(.+)$')
MAX_PALAVRAS = 45

REGRAS = [
    (re.compile(r'\b(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b'), 'hash de commit'),
    (re.compile(r'\S+\.(php|js|jsx|ts|tsx|py|sh|md|json|sql|css|html|yml|yaml|xml|log)\b', re.I), 'nome de arquivo'),
    (re.compile(r'(^|\s)(~/|/[\w.-]+/)\S*|\b(?=\S*[A-Za-z])\S+/\S+/\S+'), 'caminho de arquivo'),
    (re.compile(r'\bT\d{1,3}\b'), 'número de passo (T12)'),
    (re.compile(r'\b(tickets?|ADR)\b', re.I), 'termo interno de fluxo (ticket, ADR)'),
    (re.compile(r'(^|\s)/[a-z][\w-]*(\s|$)|\bfluxo@|\btarefa@'), 'comando ou gatilho interno'),
    (re.compile(r'\b(ghp_|github_pat_|sk-)\w+|\b(senha|password|token|secret)\s*[:=]', re.I), 'parece segredo'),
]


def agora():
    v = os.environ.get('DIARIO_AGORA')
    return datetime.fromisoformat(v) if v else datetime.now()


def motivos(texto):
    achados = []
    if not texto.strip():
        achados.append('texto vazio')
    if '\n' in texto or '\r' in texto:
        achados.append('mais de uma linha (um bullet, um assunto)')
    if len(texto.split()) > MAX_PALAVRAS:
        achados.append('mais de %d palavras' % MAX_PALAVRAS)
    for rx, nome in REGRAS:
        if rx.search(texto):
            achados.append(nome)
    return achados


def rotulo(home, sessao):
    """Devolve o rótulo do bloco a partir da /task da sessão."""
    f = home / '.claude' / 'session' / ('%s.json' % sessao)
    try:
        task = json.loads(f.read_text()).get('task', '')
    except (OSError, ValueError):
        task = ''
    task = re.sub(r'\s+', ' ', task.replace('-->', '').replace('<!--', '')).strip()
    m = TASK_RE.match(task)
    if not m:
        return 'Sem task'
    card, titulo = m.group(1), m.group(2).strip()
    if int(card) == 0:
        return 'Sem card: %s' % titulo
    return 'TASK@%s: %s' % (card, titulo)


def inicio_pelo_hook(home, sessao, dia):
    """Primeira mensagem da sessão no dia, gravada pelo hook de tempo; None se não houver."""
    f = home / '.local' / 'state' / 'claude-esforco' / ('%s.jsonl' % dia)
    menor = None
    try:
        for linha in f.read_text().splitlines():
            try:
                e = json.loads(linha)
                if e.get('sessao') != sessao:
                    continue
                t = datetime.fromisoformat(e['ts']).astimezone().replace(tzinfo=None)
            except (ValueError, KeyError):
                continue
            if menor is None or t < menor:
                menor = t
    except OSError:
        return None
    return menor


def inserir(linhas, marca, cabecalho, bullet):
    """Põe o bullet no fim do bloco da marca; cria o bloco no fim do arquivo se não existir."""
    for i, l in enumerate(linhas):
        if l.startswith('## ') and marca in l:
            fim = i + 1
            while fim < len(linhas) and not linhas[fim].startswith('## '):
                fim += 1
            pos = fim
            while pos > i + 1 and not linhas[pos - 1].strip():
                pos -= 1
            linhas.insert(pos, bullet)
            return linhas
    while linhas and not linhas[-1].strip():
        linhas.pop()
    return linhas + ['', cabecalho, bullet]


def gravar(arq, texto):
    fd, tmp = tempfile.mkstemp(prefix='.diario-', dir=str(arq.parent))
    try:
        with os.fdopen(fd, 'w') as f:
            f.write(texto)
        os.chmod(tmp, 0o644)
        os.replace(tmp, str(arq))
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def main(argv):
    texto = ' '.join(argv[1:]).strip()
    sessao = os.environ.get('CLAUDE_CODE_SESSION_ID', '')
    if not ID_OK.match(sessao):
        print('diario: sem CLAUDE_CODE_SESSION_ID válido; não sei em que bloco gravar.', file=sys.stderr)
        return 1
    achados = motivos(texto)
    if achados:
        print('diario: bullet recusado (%s). Reescreva em uma frase, primeira pessoa, passado, resultado '
              'primeiro, sem hash, arquivo, número de passo, ticket ou ADR.' % ', '.join(achados), file=sys.stderr)
        return 2

    home = Path.home()
    t = agora()
    dia = t.strftime('%Y-%m-%d')
    pasta = home / 'vault' / 'Trabalho' / '50-Diario'
    estado = home / '.local' / 'state' / 'claude-esforco'
    pasta.mkdir(parents=True, exist_ok=True)
    estado.mkdir(parents=True, exist_ok=True)
    arq = pasta / ('%s.md' % dia)
    marca = '<!-- sessao:%s -->' % sessao
    bullet = '- %s %s' % (t.strftime('%H:%M'), texto)

    with open(str(estado / 'diario.lock'), 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if arq.exists():
            linhas = arq.read_text().split('\n')
        else:
            linhas = ['---', 'tipo: diario', 'data: %s' % dia, '---', '', '# %s' % dia]
        rot = rotulo(home, sessao)
        ini = inicio_pelo_hook(home, sessao, dia) or t
        cabecalho = '## %s | %s %s' % (ini.strftime('%H:%M'), rot, marca)
        linhas = inserir(linhas, marca, cabecalho, bullet)
        gravar(arq, '\n'.join(linhas).rstrip('\n') + '\n')
        (estado / ('nota-%s' % sessao)).touch()  # lido pelo hook de lembrete, para não cobrar quem acabou de anotar
    print('diario: anotado às %s no bloco "%s".' % (t.strftime('%H:%M'), rot))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
