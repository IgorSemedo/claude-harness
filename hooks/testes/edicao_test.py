#!/usr/bin/env python3
"""Testes dos hooks de escrita: travessao.sh e format.sh. Rodar: python3 edicao_test.py
O travessão aparece aqui só como escape (U+2014) para este arquivo não disparar o próprio aviso."""
import json
import os
import stat
import subprocess
import tempfile
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
TRAVESSAO = '\u2014'


def roda(hook, entrada, env_extra=None):
    env = dict(os.environ, **(env_extra or {}))
    return subprocess.run([str(HOOKS / hook)], input=json.dumps(entrada), capture_output=True, text=True, env=env)


def executavel(caminho, corpo):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text('#!/usr/bin/env bash\n' + corpo)
    caminho.chmod(caminho.stat().st_mode | stat.S_IXUSR)


# travessao.sh

def test_travessao_no_write_avisa_com_a_linha():
    with tempfile.TemporaryDirectory() as d:
        arq = Path(d) / 'nota.md'
        texto = 'primeira\nsegunda %s com travessão\nterceira\n' % TRAVESSAO
        arq.write_text(texto)
        r = roda('travessao.sh', {'tool_input': {'file_path': str(arq), 'content': texto}})
        assert r.returncode == 2 and 'linhas 2' in r.stderr and str(arq) in r.stderr, r.stderr


def test_travessao_no_edit_olha_so_o_texto_novo():
    with tempfile.TemporaryDirectory() as d:
        arq = Path(d) / 'nota.md'
        arq.write_text('antiga %s linha\nnova linha %s aqui\n' % (TRAVESSAO, TRAVESSAO))
        r = roda('travessao.sh', {'tool_input': {'file_path': str(arq), 'new_string': 'nova linha %s aqui' % TRAVESSAO}})
        assert r.returncode == 2 and 'linhas 2' in r.stderr and '1,' not in r.stderr, r.stderr


def test_travessao_antigo_no_arquivo_nao_avisa_se_a_edicao_nao_traz():
    with tempfile.TemporaryDirectory() as d:
        arq = Path(d) / 'nota.md'
        arq.write_text('antiga %s linha\ntexto limpo\n' % TRAVESSAO)
        r = roda('travessao.sh', {'tool_input': {'file_path': str(arq), 'new_string': 'texto limpo'}})
        assert r.returncode == 0 and r.stderr == ''


def test_travessao_sem_travessao_passa():
    r = roda('travessao.sh', {'tool_input': {'file_path': '/nao/existe', 'content': 'hífen - e en–dash'}})
    assert r.returncode == 0 and r.stderr == ''


def test_travessao_arquivo_ausente_ainda_avisa_sem_linhas():
    r = roda('travessao.sh', {'tool_input': {'file_path': '/nao/existe.md', 'content': 'a %s b' % TRAVESSAO}})
    assert r.returncode == 2 and 'Travessão gravado em /nao/existe.md.' in r.stderr and 'linhas' not in r.stderr


# format.sh

def _formata(arquivo, projeto, path_extra=None):
    env = {'CLAUDE_PROJECT_DIR': str(projeto)}
    if path_extra:
        env['PATH'] = '%s:%s' % (path_extra, os.environ['PATH'])
    return roda('format.sh', {'tool_input': {'file_path': str(arquivo)}}, env)


def test_format_json_usa_o_prettier_do_projeto():
    with tempfile.TemporaryDirectory() as d:
        projeto = Path(d)
        executavel(projeto / 'node_modules' / '.bin' / 'prettier', 'echo formatado >> "$2"\n')
        arq = projeto / 'a.json'
        arq.write_text('{}\n')
        r = _formata(arq, projeto)
        assert r.returncode == 0 and 'formatado' in arq.read_text()


def test_format_sem_prettier_no_projeto_nao_mexe():
    with tempfile.TemporaryDirectory() as d:
        arq = Path(d) / 'a.ts'
        arq.write_text('x\n')
        r = _formata(arq, d)
        assert r.returncode == 0 and arq.read_text() == 'x\n'


def test_format_extensao_fora_da_lista_nao_mexe():
    with tempfile.TemporaryDirectory() as d:
        projeto = Path(d)
        executavel(projeto / 'node_modules' / '.bin' / 'prettier', 'echo formatado >> "$2"\n')
        arq = projeto / 'a.md'
        arq.write_text('x\n')
        _formata(arq, projeto)
        assert arq.read_text() == 'x\n'


def test_format_python_so_com_ruff_configurado_no_projeto():
    with tempfile.TemporaryDirectory() as d:
        projeto, bin_falso = Path(d) / 'p', Path(d) / 'bin'
        projeto.mkdir()
        executavel(bin_falso / 'ruff', 'echo formatado >> "$2"\n')
        arq = projeto / 'a.py'
        arq.write_text('x = 1\n')
        _formata(arq, projeto, bin_falso)
        assert arq.read_text() == 'x = 1\n', 'sem [tool.ruff] não formata'
        (projeto / 'pyproject.toml').write_text('[tool.ruff]\nline-length = 100\n')
        _formata(arq, projeto, bin_falso)
        assert 'formatado' in arq.read_text()


def test_format_go_usa_gofmt_do_path():
    with tempfile.TemporaryDirectory() as d:
        bin_falso = Path(d) / 'bin'
        executavel(bin_falso / 'gofmt', 'echo formatado >> "$2"\n')
        arq = Path(d) / 'a.go'
        arq.write_text('package x\n')
        _formata(arq, d, bin_falso)
        assert 'formatado' in arq.read_text()


def test_format_arquivo_inexistente_ou_entrada_vazia_nao_quebra():
    assert _formata('/nao/existe.json', '/tmp').returncode == 0
    assert roda('format.sh', {}).returncode == 0


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
