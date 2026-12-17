#!/usr/bin/env python3
"""Testes de diario.py. Rodar: python3 diario_test.py (sem dependência; falha com AssertionError).
Cada teste usa um HOME falso: nunca toca no vault de verdade."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SCRIPT = str(AQUI / 'diario.py')


def novo_home():
    h = Path(tempfile.mkdtemp(prefix='diario-test-'))
    (h / '.claude' / 'session').mkdir(parents=True)
    return h


def tarefa(h, sessao, task):
    (h / '.claude' / 'session' / ('%s.json' % sessao)).write_text(json.dumps({'task': task, 'session_id': sessao}))


def rodar(h, sessao, texto, agora='2026-12-15T10:00:00'):
    env = dict(os.environ, HOME=str(h), TZ='America/Sao_Paulo', DIARIO_AGORA=agora)
    env.pop('CLAUDE_CODE_SESSION_ID', None)
    if sessao is not None:
        env['CLAUDE_CODE_SESSION_ID'] = sessao
    return subprocess.run([sys.executable, SCRIPT, texto], env=env, capture_output=True, text=True)


def dia(h, d='2026-12-15'):
    return (h / 'vault' / 'Trabalho' / '50-Diario' / ('%s.md' % d)).read_text()


def test_cria_arquivo_com_bloco_e_bullet():
    h = novo_home()
    tarefa(h, 's1', '[165702] - Relatório de consumo')
    r = rodar(h, 's1', 'Ajustei o período do relatório para usar só datas.')
    assert r.returncode == 0, r.stderr
    t = dia(h)
    assert t.startswith('---\ntipo: diario\ndata: 2026-12-15\n---\n\n# 2026-12-15\n'), t
    assert '## 10:00 | TASK@165702: Relatório de consumo <!-- sessao:s1 -->\n- 10:00 Ajustei o período' in t, t


def test_segundo_bullet_vai_para_o_mesmo_bloco_em_ordem():
    h = novo_home()
    tarefa(h, 's1', '[165702] - A')
    rodar(h, 's1', 'Primeiro resultado.', '2026-12-15T10:00:00')
    rodar(h, 's1', 'Segundo resultado.', '2026-12-15T10:30:00')
    t = dia(h)
    assert t.count('## ') == 1
    assert t.index('- 10:00 Primeiro') < t.index('- 10:30 Segundo')


def test_duas_sessoes_ficam_em_blocos_separados():
    h = novo_home()
    tarefa(h, 's1', '[165702] - A')
    tarefa(h, 's2', '[168914] - B')
    rodar(h, 's1', 'Resultado da A.', '2026-12-15T10:00:00')
    rodar(h, 's2', 'Resultado da B.', '2026-12-15T10:05:00')
    rodar(h, 's1', 'Outro da A.', '2026-12-15T10:10:00')
    t = dia(h)
    a = t.index('TASK@165702'); b = t.index('TASK@168914')
    bloco_a, bloco_b = t[a:b], t[b:]
    assert 'Resultado da A.' in bloco_a and 'Outro da A.' in bloco_a and 'da B.' not in bloco_a, t
    assert 'Resultado da B.' in bloco_b and 'da A.' not in bloco_b, t


def test_escrita_ao_mesmo_tempo_nao_perde_nem_mistura():
    h = novo_home()
    tarefa(h, 's1', '[165702] - A')
    tarefa(h, 's2', '[168914] - B')
    env_base = dict(os.environ, HOME=str(h), TZ='America/Sao_Paulo', DIARIO_AGORA='2026-12-15T10:00:00')
    procs = []
    for i in range(12):
        for s in ('s1', 's2'):
            env = dict(env_base, CLAUDE_CODE_SESSION_ID=s)
            procs.append(subprocess.Popen([sys.executable, SCRIPT, 'Anotei o item %s%d.' % (s, i)], env=env,
                                          stdout=subprocess.PIPE, stderr=subprocess.PIPE))
    codigos = [p.wait() for p in procs]
    assert codigos == [0] * 24, codigos
    t = dia(h)
    a = t.index('TASK@165702'); b = t.index('TASK@168914')
    bloco_a = t[a:b] if a < b else t[a:]
    bloco_b = t[b:] if a < b else t[b:a]
    for i in range(12):
        assert 'item s1%d.' % i in bloco_a, (i, t)
        assert 'item s2%d.' % i in bloco_b, (i, t)
    assert 's2' not in bloco_a.replace('sessao:s1', '') and 's1' not in bloco_b.replace('sessao:s2', ''), t
    assert t.count('- 10:00 ') == 24


def test_recusa_formato_sem_alterar_o_arquivo():
    h = novo_home()
    tarefa(h, 's1', '[1] - A')
    ruins = ['Commitei f84634a2a7 na branch.', 'Alterei o arquivo RelatorioConsumo.php.',
             'Mexi em src/classes/Relatorio e ajustei.', 'Concluí a T12 do plano.', 'Fechei o ticket do card.',
             'Registrei o ADR do consumo.', 'Rodei /to-spec para a tarefa.', 'senha: abc123', '',
             'duas\nlinhas', ' '.join(['palavra'] * 50)]
    for r_ in ruins:
        r = rodar(h, 's1', r_)
        assert r.returncode == 2, (r_, r.returncode, r.stderr)
        assert 'recusado' in r.stderr, r.stderr
    assert not (h / 'vault' / 'Trabalho' / '50-Diario' / '2026-12-15.md').exists()


def test_aceita_texto_normal_com_data_numero_e_barra():
    h = novo_home()
    tarefa(h, 's1', '[1] - A')
    bons = ['Apaguei a massa de 01/12 a 14/12/2026 e os preços de teste.', 'Publiquei o retorno no card 165702 e na versão 6.3.',
            'Defini que o aviso sai por e-mail e/ou na tela, porque o PO pediu.', 'Resolvi o comentário 20137939 do card.']
    for b in bons:
        r = rodar(h, 's1', b)
        assert r.returncode == 0, (b, r.stderr)


def test_sem_task_e_task_zero():
    h = novo_home()
    rodar(h, 'sx', 'Anotei sem tarefa.')
    tarefa(h, 'sy', '[000] - analise e melhoria de harness')
    rodar(h, 'sy', 'Anotei no harness.')
    t = dia(h)
    assert '## 10:00 | Sem task <!-- sessao:sx -->' in t, t
    assert '## 10:00 | Sem card: analise e melhoria de harness <!-- sessao:sy -->' in t, t


def test_sem_id_de_sessao_nao_grava():
    h = novo_home()
    r = rodar(h, None, 'Resultado.')
    assert r.returncode == 1 and 'CLAUDE_CODE_SESSION_ID' in r.stderr
    r = rodar(h, 'a/b', 'Resultado.')
    assert r.returncode == 1
    assert not (h / 'vault').exists()


def test_inicio_do_bloco_vem_do_hook_quando_existe():
    h = novo_home()
    tarefa(h, 's1', '[165702] - A')
    d = h / '.local' / 'state' / 'claude-esforco'
    d.mkdir(parents=True)
    (d / '2026-12-15.jsonl').write_text(
        json.dumps({'ts': '2026-12-15T08:20:00-0300', 'sessao': 's1', 'tipo': 'prompt'}) + '\n' +
        json.dumps({'ts': '2026-12-15T08:05:00-0300', 'sessao': 'outra', 'tipo': 'prompt'}) + '\n')
    rodar(h, 's1', 'Resultado.', '2026-12-15T10:00:00')
    assert '## 08:20 | TASK@165702: A <!-- sessao:s1 -->' in dia(h), dia(h)


def test_titulo_com_marca_de_comentario_e_saneado():
    h = novo_home()
    tarefa(h, 's1', '[165702] - A --> B <!-- C')
    rodar(h, 's1', 'Resultado.')
    cab = [l for l in dia(h).split('\n') if l.startswith('## ')][0]
    assert cab.count('<!--') == 1 and cab.count('-->') == 1, cab


def test_nao_deixa_temporario_para_tras():
    h = novo_home()
    tarefa(h, 's1', '[1] - A')
    rodar(h, 's1', 'Resultado.')
    resto = [p.name for p in (h / 'vault' / 'Trabalho' / '50-Diario').iterdir()]
    assert resto == ['2026-12-15.md'], resto


def test_marca_a_nota_para_o_hook_de_lembrete():
    h = novo_home()
    tarefa(h, 's1', '[1] - A')
    rodar(h, 's1', 'Resultado.')
    assert (h / '.local' / 'state' / 'claude-esforco' / 'nota-s1').exists()
    rodar(h, 's2', 'Mais um resultado com   hash f84634a2a7.')
    assert not (h / '.local' / 'state' / 'claude-esforco' / 'nota-s2').exists()


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
