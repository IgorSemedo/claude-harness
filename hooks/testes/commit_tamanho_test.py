#!/usr/bin/env python3
"""Testes do commit-tamanho.sh. Rodar: python3 commit_tamanho_test.py
O ssh é um programa falso no PATH: devolve a saída combinada e grava os argumentos recebidos. Nada vai à rede;
o HOME é falso para o marcador de sessão."""
import json
import os
import stat
import subprocess
import tempfile
from pathlib import Path

HOOK = str(Path(__file__).resolve().parents[1] / 'commit-tamanho.sh')
AGORA = 1766300000


def ambiente():
    d = Path(tempfile.mkdtemp(prefix='commit-tamanho-'))
    (d / 'home').mkdir()
    (d / 'bin').mkdir()
    ssh = d / 'bin' / 'ssh'
    ssh.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$*" >> "$FAKE_SSH_LOG"\ncat "$FAKE_SSH_OUT"\n'
                   'exit "${FAKE_SSH_RC:-0}"\n')
    ssh.chmod(ssh.stat().st_mode | stat.S_IEXEC)
    return d


def saida_git(arquivos, hash='abc1234', criado=AGORA - 5, agora=AGORA):
    """arquivos: lista de (adicionadas, removidas) ou ('-', '-') para binário."""
    linhas = ['H:%s %d' % (hash, criado)]
    for i, (a, r) in enumerate(arquivos):
        linhas.append('%s\t%s\tsrc/f%d.php' % (a, r, i))
    linhas.append('NOW:%d' % agora)
    return '\n'.join(linhas) + '\n'


def hook(d, saida, comando="ssh nexus 'cd /sistema/nexus && git commit -m x'", sessao='s1', bruto=None, rc=0):
    (d / 'out').write_text(saida)
    entrada = bruto if bruto is not None else json.dumps({'hook_event_name': 'PostToolUse', 'session_id': sessao,
                                                           'tool_name': 'Bash', 'tool_input': {'command': comando}})
    env = {'HOME': str(d / 'home'), 'PATH': '%s:%s' % (d / 'bin', os.environ['PATH']),
           'FAKE_SSH_LOG': str(d / 'ssh.log'), 'FAKE_SSH_OUT': str(d / 'out'), 'FAKE_SSH_RC': str(rc)}
    return subprocess.run([HOOK], input=entrada, env=env, capture_output=True, text=True)


def texto(r):
    return json.loads(r.stdout)['hookSpecificOutput']['additionalContext'] if r.stdout else ''


def chamadas(d):
    f = d / 'ssh.log'
    return f.read_text().splitlines() if f.exists() else []


def test_acima_de_9_arquivos_avisa_uma_vez_por_commit_e_sessao():
    d = ambiente()
    s = saida_git([(1, 0)] * 12)
    t = texto(hook(d, s))
    assert '12 arquivos' in t and 'abc1234' in t and 'nexus' in t and '/to-tickets' in t, t
    assert hook(d, s).stdout == ''  # mesmo commit, mesma sessão
    assert hook(d, s, sessao='s2').stdout != ''
    assert 'abc9999' in texto(hook(d, saida_git([(1, 0)] * 12, hash='abc9999')))


def test_acima_de_544_linhas_avisa_e_soma_so_as_adicionadas():
    d = ambiente()
    t = texto(hook(d, saida_git([(300, 90), (245, 10)])))
    assert '545 linhas' in t, t


def test_no_limite_exato_nao_avisa():
    d = ambiente()
    assert hook(d, saida_git([(1, 0)] * 9)).stdout == ''
    assert hook(d, saida_git([(544, 0)]), sessao='s2').stdout == ''


def test_arquivos_de_teste_nao_contam():
    """A régua do time quase não tem teste (14 de 212 commits de PR); na 168914 os testes eram 2/3 das linhas."""
    d = ambiente()
    linhas = ['H:abc1234 %d' % (AGORA - 5), '200\t0\tclasses/a.php', '900\t0\ttestes/ia/ATest.php',
              '300\t0\ttests/Feature/BTest.php', '50\t0\tsrc/teste/c.php', 'NOW:%d' % AGORA]
    assert hook(d, '\n'.join(linhas) + '\n').stdout == ''
    t = texto(hook(d, saida_git([(1, 0)] * 9 + [(5, 0)]).replace('src/f0.php', 'testes/f0.php'), sessao='s2'))
    assert t == '', t  # 10 arquivos com um de teste: 9 de produção, no limite


def test_binario_conta_como_arquivo_e_nao_como_linha():
    d = ambiente()
    t = texto(hook(d, saida_git([('-', '-')] * 10 + [(5, 0)])))
    assert '11 arquivos' in t and '5 linhas' in t, t


def test_monitoria_e_o_repositorio_aparecem_no_aviso():
    d = ambiente()
    t = texto(hook(d, saida_git([(1, 0)] * 10), comando="ssh monitoria 'cd /sistema/monitoria && git add a && git commit -qm x'"))
    assert 'monitoria' in t, t


def test_o_ssh_recebe_so_vm_e_repositorio_validados():
    d = ambiente()
    hook(d, saida_git([(1, 0)]), comando="ssh nexus 'cd /sistema/nexus;rm -rf x && git commit -m x'")
    c = chamadas(d)
    assert len(c) == 1 and 'nexus' in c[0] and 'cd /sistema/nexus &&' in c[0] and 'rm -rf' not in c[0], c


def test_comando_que_nao_e_commit_por_ssh_nao_chama_o_ssh():
    d = ambiente()
    for c in ["ssh nexus 'cd /sistema/nexus && git status'", "ssh nexus ls /sistema/nexus", 'git commit -m x',
              "ssh producao 'cd /sistema/nexus && git commit -m x'", "ssh nexus 'git commit -m x'", 'ls']:
        assert hook(d, saida_git([(1, 0)] * 12), comando=c).stdout == '', c
    assert chamadas(d) == []


def test_commit_antigo_nao_avisa():
    d = ambiente()
    assert hook(d, saida_git([(1, 0)] * 12, criado=AGORA - 3600)).stdout == ''


def test_ssh_que_falha_ou_saida_vazia_nao_quebra():
    d = ambiente()
    r = hook(d, '', rc=255)
    assert r.returncode == 0 and r.stdout == ''
    r = hook(d, 'lixo\n')
    assert r.returncode == 0 and r.stdout == ''


def test_sessao_invalida_ou_entrada_ruim_nao_quebram():
    d = ambiente()
    assert hook(d, saida_git([(1, 0)] * 12), sessao='../x').stdout == ''
    assert hook(d, '', bruto='não é json').returncode == 0


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
