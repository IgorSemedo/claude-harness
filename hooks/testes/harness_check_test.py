#!/usr/bin/env python3
"""Testes do harness-check.py, que compara o README do harness com o que existe em disco.
Rodar: python3 harness_check_test.py
Cada teste monta uma pasta temporária no formato do ~/.claude; o harness de verdade nunca é lido."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / 'harness-check.py'

README_BASE = """# claude-harness

## O que existe

| O quê | Onde | O que faz |
|---|---|---|
| Guarda | `hooks/guard-bash.sh` | bloqueia |
| Agentes | `agents/Explore.md` | busca |
| Skills | `skills/esforco-do-dia` | diário |
| Fluxos | `pocock` e `org` | processo |

## Onde parou

Atualizado em 20/12/2026.

## Pendências

| Pendência | Onde | Situação |
|---|---|---|
| algo | `hooks/guard-bash.sh` | aberta |
"""


class Raiz:
    def __init__(self, readme=README_BASE):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        for p in ['hooks/guard-bash.sh', 'agents/Explore.md', 'skills/esforco-do-dia/SKILL.md',
                  'fluxos/pocock/fluxo.md', 'fluxos/org/fluxo.md']:
            f = self.raiz / p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text('x\n')
        (self.raiz / 'README.md').write_text(readme)
        self.settings({'hooks': {'PreToolUse': [{'matcher': 'Bash', 'hooks': [
            {'type': 'command', 'command': '~/.claude/hooks/guard-bash.sh'}]}]}})

    def settings(self, dados):
        (self.raiz / 'settings.json').write_text(json.dumps(dados))

    def readme(self, texto):
        (self.raiz / 'README.md').write_text(texto)

    def roda(self):
        return subprocess.run([sys.executable, '-I', str(CHECK), str(self.raiz)], capture_output=True, text=True,
                              env={'HOME': str(self.raiz / 'home'), 'PATH': os.environ['PATH']})

    def close(self):
        self.tmp.cleanup()


def com_raiz(fn):
    def embrulho():
        r = Raiz()
        try:
            fn(r)
        finally:
            r.close()
    embrulho.__name__ = fn.__name__
    return embrulho


@com_raiz
def test_tudo_em_dia_fica_em_silencio(r):
    out = r.roda()
    assert out.returncode == 0 and out.stdout == '', out.stdout


@com_raiz
def test_caminho_citado_que_nao_existe_e_apontado(r):
    r.readme(README_BASE.replace('`hooks/guard-bash.sh` | aberta', '`~/vault/tarefas/x.md` | aberta'))
    out = r.roda().stdout
    assert '~/vault/tarefas/x.md' in out and 'Pendências' in out, out


@com_raiz
def test_caminho_com_curinga_ou_placeholder_nao_conta(r):
    r.readme(README_BASE.replace('| aberta |', '| `~/vault/<repo>/tarefa@<card>/` e `hooks/*.sh` | aberta |'))
    assert r.roda().stdout == ''


@com_raiz
def test_modelo_de_data_e_proximos_passos_nao_contam(r):
    r.readme(README_BASE.replace('| aberta |', '| `~/vault/50-Diario/AAAA-MM-DD.md` | aberta |')
             + '\n## Próximos passos\n\n- montar `fluxos/futuro/`\n')
    assert r.roda().stdout == ''


@com_raiz
def test_caminho_nas_decisoes_e_historico_e_nao_conta(r):
    r.readme(README_BASE + '\n## Decisões\n\n| 12/12 | apagado `~/projetos/claude` | motivo |\n')
    assert r.roda().stdout == ''


@com_raiz
def test_hook_em_disco_sem_citacao_e_apontado(r):
    (r.raiz / 'hooks' / 'novo-hook.sh').write_text('x\n')
    out = r.roda().stdout
    assert 'novo-hook' in out and 'sem menção' in out, out


@com_raiz
def test_agente_skill_e_fluxo_sem_citacao_sao_apontados(r):
    for p in ['agents/Novo.md', 'skills/outra/SKILL.md', 'fluxos/terceiro/fluxo.md']:
        f = r.raiz / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text('x\n')
    out = r.roda().stdout
    assert 'agents/Novo' in out and 'skills/outra' in out and 'fluxos/terceiro' in out, out


@com_raiz
def test_nome_dentro_de_outra_palavra_nao_vale_como_citacao(r):
    (r.raiz / 'hooks' / 'guard.sh').write_text('x\n')  # "guard" só aparece dentro de guard-bash
    assert 'guard.sh' in r.roda().stdout


@com_raiz
def test_hook_do_settings_sem_arquivo_e_apontado(r):
    r.settings({'hooks': {'Stop': [{'hooks': [{'type': 'command', 'command': '~/.claude/hooks/sumiu.sh'}]}]}})
    out = r.roda().stdout
    assert 'sumiu.sh' in out and 'settings.json' in out, out


@com_raiz
def test_hook_do_settings_que_nao_e_script_do_harness_e_ignorado(r):
    r.settings({'hooks': {'Notification': [{'hooks': [{'type': 'command', 'command': "notify-send 'a' 'b'"}]}]}})
    assert r.roda().stdout == ''


@com_raiz
def test_settings_ausente_ou_invalido_nao_quebra(r):
    (r.raiz / 'settings.json').write_text('{ruim')
    out = r.roda()
    assert out.returncode == 0, out.stderr
    (r.raiz / 'settings.json').unlink()
    assert r.roda().returncode == 0


def test_raiz_sem_readme_fica_em_silencio():
    with tempfile.TemporaryDirectory() as d:
        out = subprocess.run([sys.executable, '-I', str(CHECK), d], capture_output=True, text=True)
        assert out.returncode == 0 and out.stdout == '', (out.stdout, out.stderr)


@com_raiz
def test_muitas_divergencias_sao_resumidas(r):
    for i in range(15):
        (r.raiz / 'hooks' / ('h%02d.sh' % i)).write_text('x\n')
    linhas = r.roda().stdout.strip().splitlines()
    assert len(linhas) <= 14 and 'e mais' in linhas[-1], linhas


def _git(raiz, *args, data=None):
    env = {'HOME': str(raiz), 'PATH': os.environ['PATH'], 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t',
           'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}
    if data:
        env['GIT_COMMITTER_DATE'] = env['GIT_AUTHOR_DATE'] = data
    subprocess.run(['git', '-C', str(raiz), *args], env=env, check=True, capture_output=True)


@com_raiz
def test_onde_parou_mais_velho_que_o_ultimo_commit_e_apontado(r):
    _git(r.raiz, 'init', '-q')
    _git(r.raiz, 'add', '.')
    _git(r.raiz, 'commit', '-q', '-m', 'x', data='2026-12-25T10:00:00')
    out = r.roda().stdout
    assert '20/12/2026' in out and '25/12/2026' in out, out


@com_raiz
def test_onde_parou_com_ate_dois_dias_de_atraso_passa(r):
    _git(r.raiz, 'init', '-q')
    _git(r.raiz, 'add', '.')
    _git(r.raiz, 'commit', '-q', '-m', 'x', data='2026-12-22T10:00:00')
    assert r.roda().stdout == ''


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
