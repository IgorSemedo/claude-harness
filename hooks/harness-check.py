#!/usr/bin/env python3
"""Compara o README do harness com o que existe em disco e imprime as divergências (nada, se estiver em dia).
Chamado pelo estado-inicio.sh no início da sessão. Só lê; nunca corrige nem bloqueia: sai sempre com 0.
Uso: harness-check.py [raiz]   (padrão: ~/.claude)
Confere: (1) caminhos citados em O que existe e Pendências (modelos com AAAA ou <x> não contam); (2) hook, agente, skill e fluxo
em disco sem menção no README; (3) hook do settings.json sem arquivo; (4) a data de Onde parou contra o último
commit. As Decisões são histórico e não entram."""
import json
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

SECOES_DE_ESTADO = ('O que existe', 'Pendências')  # Próximos passos cita o que ainda vai existir
PREFIXOS = ('hooks/', 'skills/', 'agents/', 'fluxos/', 'ambientes/')
LIMITE = 12
TOLERANCIA = timedelta(days=2)


def secoes(texto):
    atual, corpo, saida = None, [], {}
    for linha in texto.splitlines():
        if linha.startswith('## '):
            if atual:
                saida[atual] = '\n'.join(corpo)
            atual, corpo = linha[3:].strip(), []
        elif atual:
            corpo.append(linha)
    if atual:
        saida[atual] = '\n'.join(corpo)
    return saida


def caminhos_citados(trecho):
    for token in re.findall(r'`([^`\n]+)`', trecho):
        if re.search(r'[<>*{}\s]|AAAA', token) or not (token.startswith('~/') or token.startswith(PREFIXOS)):
            continue
        yield token.rstrip('/.,;:')


def citado(nome, readme):
    return re.search(r'[`/]' + re.escape(nome) + r'(?![\w-])', readme) is not None


def em_disco(raiz):
    for f in sorted((raiz / 'hooks').glob('*')):
        if f.is_file() and f.suffix in ('.sh', '.py'):
            yield 'hooks/' + f.name, f.stem
    for f in sorted((raiz / 'agents').glob('*.md')):
        yield 'agents/' + f.stem, f.stem
    for tipo in ('skills', 'fluxos'):
        for d in sorted((raiz / tipo).glob('*')):
            if d.is_dir():
                yield tipo + '/' + d.name, d.name


def hooks_do_settings(raiz):
    try:
        dados = json.loads((raiz / 'settings.json').read_text())
    except (OSError, ValueError):
        return
    for grupos in (dados.get('hooks') or {}).values():
        for grupo in grupos:
            for h in grupo.get('hooks', []):
                for nome in re.findall(r'\.claude/hooks/([\w.-]+)', h.get('command', '')):
                    yield nome


def ultimo_commit(raiz):
    try:
        r = subprocess.run(['git', '-C', str(raiz), 'log', '-1', '--format=%cs'], capture_output=True, text=True,
                           timeout=10)
        return date.fromisoformat(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def divergencias(raiz):
    try:
        readme = (raiz / 'README.md').read_text()
    except OSError:
        return []
    achados = []
    partes = secoes(readme)
    for nome in SECOES_DE_ESTADO:
        for token in caminhos_citados(partes.get(nome, '')):
            caminho = Path(token).expanduser() if token.startswith('~/') else raiz / token
            if not caminho.exists():
                achados.append('%s cita %s, que não existe' % (nome, token))
    for rotulo, stem in em_disco(raiz):
        if not citado(stem, readme):
            achados.append('%s está em disco e sem menção no README' % rotulo)
    for nome in hooks_do_settings(raiz):
        if not (raiz / 'hooks' / nome).exists():
            achados.append('settings.json chama hooks/%s, que não existe' % nome)
    m = re.search(r'Atualizado em (\d{2})/(\d{2})/(\d{4})', readme)
    commit = ultimo_commit(raiz)
    if m and commit:
        try:
            marca = date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            marca = None
        if marca and commit - marca > TOLERANCIA:
            achados.append('Onde parou diz "Atualizado em %s" e o último commit do harness é de %s'
                           % (marca.strftime('%d/%m/%Y'), commit.strftime('%d/%m/%Y')))
    return achados


def main():
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / '.claude'
    try:
        achados = divergencias(raiz)
    except Exception as e:  # um defeito aqui nunca pode atrapalhar o início da sessão
        print('harness-check: falhou (%s); README não conferido.' % e.__class__.__name__)
        return
    if not achados:
        return
    print('README do harness diverge do que existe (%d). Avise o Igor e proponha o ajuste; só inventário e '
          'caminho podem ser corrigidos sem ok, decisão e pendência não:' % len(achados))
    for a in achados[:LIMITE]:
        print('- ' + a)
    if len(achados) > LIMITE:
        print('- e mais %d' % (len(achados) - LIMITE))


if __name__ == '__main__':
    main()
