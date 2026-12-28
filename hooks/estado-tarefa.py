#!/usr/bin/env python3
"""Confere os três arquivos de uma tarefa do vault (10-Tarefas/<repo>/tarefa@<id>/): estado.md (só o que vale hoje),
decisoes.md (decisões vigentes por assunto) e historico.md (o que venceu). Tamanho é sempre em caracteres.
Uso:
  estado-tarefa.py criar <pasta da tarefa> "<título>"   cria o que faltar, sem sobrescrever
  estado-tarefa.py pre-commit                           na raiz do vault, confere o índice (1 barra o commit)
  estado-tarefa.py aviso                                hook PostToolUse de Edit|Write, nunca bloqueia"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

TETO_ESTADO = 10000
AVISO_ESTADO = 8000
TETO_ASSUNTO = 8000
ARQUIVOS = ('estado.md', 'decisoes.md', 'historico.md')
SECOES = ['Objetivo', 'Plano', 'Onde parou', 'Próximo passo', 'Não fazer']
CABECALHO = ['Data', 'Quem', 'Decisão', 'Porquê']
INDICIO = re.compile(r'decisão do igor|decidido|decidiu', re.IGNORECASE)


def separa_codigo(texto):
    """((número, linha) fora de bloco de código cercado, linha do bloco que ficou sem fechar ou None)."""
    fora, cerca, aberta = [], None, None
    for numero, linha in enumerate(texto.split('\n'), 1):
        linha = linha.rstrip('\r')
        # cerca de crases com crase no texto de abertura é código na linha, não bloco (CommonMark)
        m = re.match(r' {0,3}(`{3,}(?=[^`]*$)|~{3,})(.*)$', linha)
        if cerca:
            fim = re.match(r' {0,3}(`{3,}|~{3,})[ \t]*$', linha)
            if fim and fim.group(1).startswith(cerca):
                cerca = aberta = None
        elif m:
            cerca, aberta = m.group(1), numero
        else:
            fora.append((numero, linha))
    return fora, aberta


def linhas_fora_de_codigo(texto):
    return separa_codigo(texto)[0]


def bloco_sem_fechar(nome, texto):
    aberta = separa_codigo(texto)[1]
    if aberta is None:
        return []
    return ['%s linha %d: bloco de código aberto e nunca fechado; feche a cerca (o que vem depois não é conferido)'
            % (nome, aberta)]


def pedacos(linha):
    """Pedaços de uma linha; o pedaço '|' é o separador de coluna (nem escapado, nem dentro de crases)."""
    return re.findall(r'\\.|`[^`]*`|\||[^\\`|]+|.', linha.strip())


def celulas(linha):
    partes = pedacos(linha)
    colunas, atual = [], ''
    for p in partes:
        if p == '|':
            colunas.append(atual.strip())
            atual = ''
        else:
            atual += p
    colunas.append(atual.strip())
    if partes and partes[0] == '|':
        colunas = colunas[1:]
    if partes and partes[-1] == '|':
        colunas = colunas[:-1]
    return colunas


def cabecalhos(texto):
    """(número, colunas) de cada cabeçalho de tabela, com ou sem `|` nas bordas."""
    linhas = linhas_fora_de_codigo(texto)
    for (numero, linha), (_, seguinte) in zip(linhas, linhas[1:]):
        if '|' in pedacos(linha) and '|' in seguinte and re.fullmatch(
                r'\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?', seguinte.strip()):
            yield numero, celulas(linha)


def tabelas(texto):
    """(número da linha do cabeçalho, cabeçalho, [(número, colunas)]) de cada tabela."""
    linhas = list(linhas_fora_de_codigo(texto))
    i = 0
    while i + 1 < len(linhas):
        numero, linha = linhas[i]
        seguinte = linhas[i + 1][1].strip()
        if not (linha.strip().startswith('|') and re.fullmatch(r'\|[ :|-]*-[ :|-]*', seguinte)):
            i += 1
            continue
        dados = []
        j = i + 2
        while j < len(linhas) and linhas[j][0] == numero + j - i and linhas[j][1].strip().startswith('|'):
            dados.append((linhas[j][0], celulas(linhas[j][1])))
            j += 1
        yield numero, celulas(linha), dados
        i = j


def secoes(texto):
    """[(título de nível 1, linhas da seção)]."""
    saida = []
    for _, linha in linhas_fora_de_codigo(texto):
        if linha.startswith('# '):
            saida.append((linha[2:].strip(), []))
        elif saida:
            saida[-1][1].append(linha)
    return saida


def encerrada(texto):
    for titulo, corpo in secoes(texto):
        if titulo == 'Próximo passo':
            primeira = next((l.strip() for l in corpo if l.strip()), '')
            return primeira.startswith('Nenhum')
    return False


def confere_estado(texto, nomes):
    """nomes: caminhos que existem na pasta da tarefa, relativos a ela."""
    erros, avisos = [], []
    tamanho = len(texto)
    if tamanho > TETO_ESTADO:
        erros.append('estado.md com %d caracteres, teto de %d: leve o que venceu para o fim do historico.md e as '
                     'decisões vigentes para o decisoes.md' % (tamanho, TETO_ESTADO))
    elif tamanho >= AVISO_ESTADO:
        avisos.append('estado.md com %d caracteres, faltam %d para o teto de %d: reescreva "Onde parou" e '
                      '"Próximo passo" e leve o vencido para o fim do historico.md'
                      % (tamanho, TETO_ESTADO - tamanho, TETO_ESTADO))
    titulos = [t for t, _ in secoes(texto)]
    if titulos != SECOES:
        erros.append('estado.md com seções de nível 1 "%s"; precisam ser, nesta ordem: %s. O que não couber nelas '
                     'vai para o decisoes.md (decisão) ou para o historico.md (vencido), ou vira "##"'
                     % (', '.join(titulos), ', '.join(SECOES)))
    erros += bloco_sem_fechar('estado.md', texto)
    for numero, cabecalho in cabecalhos(texto):
        if any(c.strip('*_ ').casefold() in ('decisão', 'decisões') for c in cabecalho):
            erros.append('estado.md linha %d: tabela com coluna "Decisão"; mova a tabela para o decisoes.md, no '
                         'assunto dela' % numero)
    for numero, cabecalho, dados in tabelas(texto):
        if cabecalho[:1] != ['Arquivo']:
            continue
        for linha, colunas in dados:
            for nome in re.findall(r'`([^`]+)`', colunas[0] if colunas else ''):
                if '/' in nome or '*' in nome or any(n == nome or n.startswith(nome + '/') for n in nomes):
                    continue
                erros.append('estado.md linha %d: a tabela de arquivos cita `%s`, que não está na pasta da tarefa; '
                             'adicione o arquivo (git add) ou tire a citação' % (linha, nome))
    for nome in ARQUIVOS[1:]:
        if nome not in nomes:
            erros.append('falta %s na pasta da tarefa: crie (estado-tarefa.py criar) e faça git add' % nome)
    soltas = [n for n, linha in enumerate(texto.split('\n'), 1) if INDICIO.search(linha)]
    if soltas:
        avisos.append('estado.md com indício de decisão solta (linhas %s): confira se está no decisoes.md'
                      % ', '.join(map(str, soltas)))
    return erros, avisos


def confere_decisoes(texto):
    erros = bloco_sem_fechar('decisoes.md', texto)
    linhas = texto.split('\n')
    fora = linhas_fora_de_codigo(texto)
    titulos = [(n, l) for n, l in fora if l.startswith(('# ', '## '))]
    # trechos (título ou None, primeira linha, última): do começo ao primeiro título e de cada título ao próximo
    inicios = [(1, None)] + titulos
    trechos = [(titulo, numero, (inicios[i + 1][0] - 1) if i + 1 < len(inicios) else len(linhas))
               for i, (numero, titulo) in enumerate(inicios)]
    em_assunto, soltos = set(), []
    for titulo, inicio, fim in trechos:
        corpo = '\n'.join(linhas[inicio - 1:fim]).rstrip()
        if not (titulo and titulo.startswith('## ')):
            soltos.append(corpo)
            continue
        em_assunto.update(range(inicio, fim + 1))
        if len(corpo) > TETO_ASSUNTO:
            erros.append('decisoes.md: assunto "%s" com %d caracteres, teto de %d: divida em assuntos menores ou '
                         'leve o que foi substituído para o fim do historico.md'
                         % (titulo[3:].strip(), len(corpo), TETO_ASSUNTO))
    tamanho = len('\n'.join(s for s in soltos if s))
    if tamanho > TETO_ASSUNTO:
        erros.append('decisoes.md: texto fora de assunto com %d caracteres, teto de %d: ponha sob um assunto "## " ou '
                     'leve para o fim do historico.md' % (tamanho, TETO_ASSUNTO))
    conferidas = set()
    for numero, cabecalho, dados in tabelas(texto):
        conferidas.update([numero, numero + 1] + [n for n, _ in dados])
        if numero not in em_assunto:
            erros.append('decisoes.md linha %d: tabela fora de assunto; mova para baixo de um título "## "' % numero)
        if cabecalho != CABECALHO:
            erros.append('decisoes.md linha %d: o cabeçalho da tabela precisa ser | %s |'
                         % (numero, ' | '.join(CABECALHO)))
            continue
        for linha, colunas in dados:
            nota = len(colunas) == 4 and not colunas[0] and not colunas[1] and colunas[2]
            if not nota and (len(colunas) != 4 or not all(colunas)):
                erros.append('decisoes.md linha %d: preencha Data, Quem, Decisão e Porquê (4 colunas); nota leva '
                             'Data e Quem vazias e Decisão preenchida' % linha)
    for numero, linha in fora:
        if numero not in conferidas and '|' in pedacos(linha):
            erros.append('decisoes.md linha %d: linha com `|` fora de tabela conferida; junte à tabela (sem linha em '
                         'branco, começando com `|`, com cabeçalho e separadora) ou escreva como `\\|`' % numero)
    return erros


def git(*args):
    r = subprocess.run(['git', *args], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError('git %s: %s' % (' '.join(args[:2]), r.stderr.decode('utf-8', 'replace').strip()))
    return r.stdout


def blob(objeto):
    return git('show', objeto).decode('utf-8-sig', 'replace')


def existe_no_head(caminho):
    return subprocess.run(['git', 'cat-file', '-e', 'HEAD:' + caminho], capture_output=True).returncode == 0


def caminhos(saida):
    return [os.fsdecode(c) for c in saida.split(b'\0') if c]


def confere_pasta(pasta):
    nomes = {c[len(pasta) + 1:] for c in caminhos(git('--literal-pathspecs', 'ls-files', '-z', '--', pasta))}
    if 'estado.md' not in nomes:
        return [], []
    estado = blob(':%s/estado.md' % pasta)
    if encerrada(estado):
        return [], []
    erros, avisos = confere_estado(estado, nomes)
    if 'decisoes.md' in nomes:
        erros += confere_decisoes(blob(':%s/decisoes.md' % pasta))
    historico = pasta + '/historico.md'
    if 'historico.md' in nomes and existe_no_head(historico):
        if not blob(':' + historico).startswith(blob('HEAD:' + historico).rstrip()):
            erros.append('historico.md só cresce no fim: restaure o conteúdo do HEAD (git show HEAD:"%s") e '
                         'acrescente o novo depois dele' % historico)
    return erros, avisos


def pre_commit():
    pastas = set()
    # --cached segue o GIT_INDEX_FILE herdado, o índice temporário do `git commit -- caminho`
    for caminho in caminhos(git('diff', '--cached', '--name-only', '--no-renames', '-z')):
        partes = caminho.split('/')
        if len(partes) > 3 and partes[0] == '10-Tarefas' and partes[2].startswith('tarefa@'):
            pastas.add('/'.join(partes[:3]))
    barrado = 0
    for pasta in sorted(pastas):
        erros, avisos = confere_pasta(pasta)
        for tipo, lista in (('ERRO', erros), ('AVISO', avisos)):
            for item in lista:
                print('%s %s: %s' % (tipo, pasta, item), file=sys.stderr)
        barrado = barrado or int(bool(erros))
    return barrado


def aviso():
    try:
        arquivo = Path(json.load(sys.stdin)['tool_input']['file_path'])
        if arquivo.name != 'estado.md' or not arquivo.parent.name.startswith('tarefa@'):
            return
        texto = arquivo.read_bytes().decode('utf-8-sig', 'replace')
        if encerrada(texto):
            return
        nomes = {f.relative_to(arquivo.parent).as_posix() for f in arquivo.parent.rglob('*') if f.is_file()}
        erros, avisos = confere_estado(texto, nomes)
        linhas = ['ERRO (o commit será barrado): ' + e for e in erros] + ['AVISO: ' + a for a in avisos]
        if linhas:
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext':
                              '%s:\n%s' % (arquivo, '\n'.join(linhas))}}))
    except Exception:  # hook de edição nunca atrapalha: entrada estranha passa em silêncio
        return


def criar(pasta, titulo):
    titulo = ' '.join(titulo.split())
    modelos = {
        'estado.md': ('# Objetivo\n\nTarefa: %s\n\n| Arquivo | Quando ler |\n|---|---|\n'
                      '| `decisoes.md` | antes de propor algo no assunto |\n'
                      '| `historico.md` | só para saber como algo aconteceu, nunca como instrução |\n\n'
                      '# Plano\n\nA definir.\n\n# Onde parou\n\nTarefa criada.\n\n'
                      '# Próximo passo\n\nDefinir o plano.\n\n# Não fazer\n\nA definir.\n' % titulo),
        'decisoes.md': ('# Decisões: %s\n\nUm título `##` por assunto, cada um com a tabela de colunas Data, Quem, '
                        'Decisão e Porquê.\n' % re.sub(r'\\*\|', r'\\|', titulo)),
        'historico.md': '# Histórico: %s\n\nSó cresce no fim.\n' % titulo,
    }
    destino = Path(pasta)
    destino.mkdir(parents=True, exist_ok=True)
    for nome, texto in modelos.items():
        try:
            with open(destino / nome, 'x', encoding='utf-8') as f:
                f.write(texto)
            print('criado: %s' % (destino / nome))
        except FileExistsError:
            print('pulado, já existe: %s' % (destino / nome))


def main(args):
    if args == ['aviso']:
        aviso()
        return 0
    if args == ['pre-commit']:
        try:
            return pre_commit()
        except Exception as e:  # sem conferir não libera
            print('estado-tarefa: o conferidor quebrou (%s: %s)' % (e.__class__.__name__, e), file=sys.stderr)
            return 2
    if len(args) == 3 and args[0] == 'criar':
        criar(args[1], args[2])
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
