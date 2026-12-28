#!/usr/bin/env python3
"""Testes do estado-tarefa.py e do vault-pre-commit.sh. Rodar: python3 estado_tarefa_test.py
Cada teste monta um repositório git temporário e um HOME falso; o vault real não é tocado."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
SCRIPT = HOOKS / 'estado-tarefa.py'
PRE_COMMIT = HOOKS / 'vault-pre-commit.sh'
TAREFA = '10-Tarefas/nexus/tarefa@1'
CABECALHO = '| Data | Quem | Decisão | Porquê |\n|---|---|---|---|\n'


def estado(extra='', proximo='Fazer o passo.'):
    return ('# Objetivo\n\nLimitar o consumo.\n%s\n# Plano\n\n## Fase 1\n\n# Onde parou\n\nCódigo feito.\n\n'
            '# Próximo passo\n\n%s\n\n# Não fazer\n\n- Nada.\n' % (extra, proximo))


def estado_com(n):
    """estado.md válido com exatamente n caracteres, a maior parte acentuada (2 bytes cada)."""
    base = estado()
    texto = base + 'á' * (n - len(base))
    assert len(texto) == n
    return texto


def decisoes(*linhas, assunto='Contagem'):
    return '# Decisões\n\n## %s\n\n%s%s' % (assunto, CABECALHO, ''.join(l + '\n' for l in linhas))


class Vault:
    def __init__(self):
        self.d = Path(tempfile.mkdtemp(prefix='estado-tarefa-'))
        self.raiz = self.d / 'vault'
        self.home = self.d / 'home'
        self.raiz.mkdir()
        (self.home / '.claude' / 'hooks').mkdir(parents=True)
        if SCRIPT.exists():
            shutil.copy(SCRIPT, self.home / '.claude' / 'hooks' / SCRIPT.name)
        self.env = {'HOME': str(self.home), 'PATH': os.environ['PATH'], 'GIT_CONFIG_GLOBAL': '/dev/null',
                    'GIT_CONFIG_NOSYSTEM': '1', 'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t.test',
                    'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t.test'}
        self.git('init', '-q')

    def git(self, *args, ok=True):
        r = subprocess.run(['git', *args], cwd=self.raiz, env=self.env, capture_output=True, text=True)
        if ok:
            assert r.returncode == 0, (args, r.stderr)
        return r

    def grava(self, caminho, texto):
        f = self.raiz / caminho
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(texto, encoding='utf-8')
        return f

    def tarefa(self, pasta=TAREFA, **arquivos):
        """Grava e põe no stage os três arquivos; None deixa o arquivo de fora."""
        conteudo = {'estado': estado(), 'decisoes': decisoes(), 'historico': '# Histórico\n'}
        conteudo.update(arquivos)
        for nome, texto in conteudo.items():
            if texto is not None:
                self.grava('%s/%s.md' % (pasta, nome), texto)
        self.git('add', '-A')

    def commit(self):
        self.git('commit', '-qm', 'base', '--allow-empty')

    def roda(self, *args, entrada=None):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.raiz, env=self.env, input=entrada,
                              capture_output=True, text=True)

    def confere(self):
        return self.roda('pre-commit')

    def liga_hook(self):
        (self.raiz / '.git' / 'hooks' / 'pre-commit').symlink_to(PRE_COMMIT)


def passa(v):
    r = v.confere()
    assert r.returncode == 0 and r.stderr == '', (r.returncode, r.stderr)


def barra(v, *trechos):
    r = v.confere()
    assert r.returncode == 1, (r.returncode, r.stderr)
    for t in trechos:
        assert t in r.stderr, (t, r.stderr)


def test_teto_do_estado_e_10000_caracteres_e_nao_bytes():
    v = Vault()
    v.tarefa(estado=estado_com(10000))
    r = v.confere()
    assert r.returncode == 0, r.stderr
    v.tarefa(estado=estado_com(10001))
    barra(v, 'estado.md', 'historico.md')


def test_a_partir_de_8000_avisa_quanto_falta_sem_barrar():
    v = Vault()
    v.tarefa(estado=estado_com(7999))
    passa(v)
    v.tarefa(estado=estado_com(8000))
    r = v.confere()
    assert r.returncode == 0, r.stderr
    assert '2000' in r.stderr.replace('.', '') and 'Onde parou' in r.stderr and 'historico.md' in r.stderr, r.stderr


def test_secoes_de_nivel_1_exatas_e_na_ordem():
    v = Vault()
    trocada = estado().replace('# Plano', '# X').replace('# Onde parou', '# Plano').replace('# X', '# Onde parou')
    for ruim in (trocada, estado() + '\n# Decisões\n', estado().replace('# Não fazer', '## Não fazer')):
        v.tarefa(estado=ruim)
        barra(v, 'Próximo passo')


def test_titulo_dentro_de_bloco_de_codigo_nao_e_secao():
    v = Vault()
    v.tarefa(estado=estado('\n```bash\n# comentario\n```\n\n~~~~\n```\n# outro\n~~~~\n'))
    passa(v)


def test_tabela_de_decisao_no_estado_barra():
    v = Vault()
    v.tarefa(estado=estado('\n| Data | Decisão |\n|---|---|\n| 14/12 | Mês do calendário |\n'))
    barra(v, 'decisoes.md')


def test_falta_de_decisoes_ou_historico_barra():
    for nome in ('decisoes', 'historico'):
        v = Vault()
        v.tarefa(**{nome: None})
        barra(v, nome + '.md')


def test_exclusao_no_stage_tambem_confere_a_pasta():
    v = Vault()
    v.tarefa()
    v.commit()
    v.git('rm', '-q', TAREFA + '/decisoes.md')
    barra(v, 'decisoes.md')


def test_confere_o_indice_e_nao_o_disco():
    v = Vault()
    v.tarefa()
    v.grava(TAREFA + '/estado.md', estado_com(10001))
    passa(v)
    v.git('add', '-A')
    v.grava(TAREFA + '/estado.md', estado())
    barra(v, 'estado.md')


def test_tabela_de_arquivos_so_cobra_nome_simples_da_primeira_coluna():
    v = Vault()
    tabela = ('\n| Arquivo | Quando ler |\n|---|---|\n| `decisoes.md`, `issues/01.md`, `adr/0001-*`, `*.png` | usa '
              '`outro.md` |\n')
    v.tarefa(estado=estado(tabela))
    passa(v)
    v.tarefa(estado=estado(tabela + '| `decisoes.md` e `sumido.md` | já |\n'))
    barra(v, 'sumido.md')


def test_cabecalho_das_decisoes_e_exato():
    v = Vault()
    v.tarefa(decisoes='## A\n\n| Data | Decisão | Porquê |\n|---|---|---|\n| 14/12 | Mês | card |\n')
    barra(v, '| Data | Quem | Decisão | Porquê |')


def test_linha_de_decisao_incompleta_barra():
    ruins = ('| 14/12 | Igor | Mês |  |', '| 14/12 |  | Mês | card |', '|  | Igor | Mês | card |',
             '|  |  |  | card |', '| 14/12 | Igor | Mês | card | sobra |', '| 14/12 | Igor | Mês |')
    for linha in ruins:
        v = Vault()
        v.tarefa(decisoes=decisoes(linha))
        r = v.confere()
        assert r.returncode == 1 and 'decisoes.md' in r.stderr, (linha, r.returncode, r.stderr)


def test_nota_e_barra_vertical_escapada_ou_em_crases_passam():
    v = Vault()
    v.tarefa(decisoes=decisoes('| 14/12 | Igor | Usa a \\| b | porque `x || y` falha |',
                               '|  |  | Nota da linha acima: vale |  |',
                               '|  |  | Outra nota | com porquê |'))
    passa(v)


def test_assunto_acima_de_8000_barra_e_o_teto_e_por_assunto():
    def assunto(nome, n):
        return decisoes('| 14/12 | Igor | %s | card |' % ('é' * n), assunto=nome).replace('# Decisões\n\n', '')

    v = Vault()
    v.tarefa(decisoes=assunto('Voz', 5000) + assunto('Chat', 5000) + assunto('Tela', 7800))
    passa(v)
    v.tarefa(decisoes=assunto('Voz', 100) + assunto('Chat grande', 8000))
    barra(v, 'Chat grande')


def test_historico_so_cresce_no_fim():
    v = Vault()
    v.tarefa(historico='# Histórico\n\nPrimeiro.\n\n\n')
    passa(v)  # primeiro commit do repositório: não há HEAD para comparar
    v.commit()
    v.tarefa(historico='# Histórico\n\nPrimeiro.\nSegundo.\n')
    passa(v)
    for ruim in ('# Histórico\n\nReescrito.\n', '# Histórico\n\nNovo no topo.\nPrimeiro.\n', '# Histórico\n'):
        v.tarefa(historico=ruim)
        barra(v, 'historico.md')


def test_historico_novo_em_repositorio_com_commits_passa():
    v = Vault()
    v.commit()
    v.tarefa()
    passa(v)


def test_tarefa_encerrada_nao_e_conferida():
    v = Vault()
    v.tarefa(estado=estado('x' * 11000, proximo='Nenhum: entregue.'), decisoes=None, historico=None)
    passa(v)


def test_commit_alheio_passa_calado_mesmo_com_tarefa_ruim_no_repositorio():
    v = Vault()
    v.tarefa(estado=estado_com(10001))
    v.commit()
    v.grava('20-Areas/nexus/nota.md', 'nota\n')
    v.git('add', '-A')
    passa(v)


def test_pasta_sem_estado_nao_e_conferida():
    v = Vault()
    v.tarefa(estado=None, decisoes='## A\n\n| errado |\n|---|\n')
    passa(v)


def test_caminho_com_espaco_e_acento():
    v = Vault()
    pasta = '10-Tarefas/repositório do zé/tarefa@2 migração'
    v.tarefa(pasta)
    v.grava(pasta + '/anexo à parte.md', 'x\n')
    v.tarefa(pasta, estado=estado('\n| Arquivo | Quando |\n|---|---|\n| `anexo à parte.md` | já |\n'))
    passa(v)
    v.tarefa(pasta, estado=estado_com(10001))
    barra(v, pasta)


def test_criar_gera_tarefa_que_passa_no_conferidor():
    v = Vault()
    r = v.roda('criar', str(v.raiz / TAREFA), '# Título com | e `crase`')
    assert r.returncode == 0, r.stderr
    v.git('add', '-A')
    assert len(v.git('diff', '--cached', '--name-only').stdout.split()) == 3
    passa(v)
    texto = (v.raiz / TAREFA / 'estado.md').read_text()
    assert 'Título com' in texto
    proximo = texto.split('# Próximo passo', 1)[1].strip()
    assert not proximo.startswith('Nenhum'), 'tarefa nova não pode nascer encerrada'


def test_criar_nao_sobrescreve_e_diz_qual_pulou():
    v = Vault()
    v.grava(TAREFA + '/decisoes.md', 'meu\n')
    r = v.roda('criar', TAREFA, 'Título')
    assert r.returncode == 0, r.stderr
    assert (v.raiz / TAREFA / 'decisoes.md').read_text() == 'meu\n'
    assert (v.raiz / TAREFA / 'estado.md').exists() and (v.raiz / TAREFA / 'historico.md').exists()
    saida = r.stdout + r.stderr
    assert any('pul' in l.lower() and 'decisoes.md' in l for l in saida.splitlines()), saida


def test_commit_real_pelo_link_simbolico_e_recusado():
    v = Vault()
    v.liga_hook()
    v.tarefa(estado=estado_com(10001))
    r = v.git('commit', '-qm', 'x', ok=False)
    assert r.returncode != 0 and 'estado.md' in r.stderr and '10' in r.stderr, r.stderr
    assert v.git('rev-parse', '--verify', '-q', 'HEAD', ok=False).returncode != 0
    v.tarefa()
    v.git('commit', '-qm', 'x')


def test_commit_de_caminho_confere_o_indice_temporario():
    v = Vault()
    v.tarefa()
    v.commit()
    v.liga_hook()
    v.grava(TAREFA + '/estado.md', estado_com(10001))  # índice real segue válido
    r = v.git('commit', '-qm', 'x', '--', TAREFA + '/estado.md', ok=False)
    assert r.returncode != 0 and 'estado.md' in r.stderr, r.stderr
    v.grava('10-Tarefas/nexus/tarefa@2/estado.md', 'ruim\n')
    v.git('add', '10-Tarefas/nexus/tarefa@2/estado.md')  # ruim no índice real, fora do commit
    v.grava(TAREFA + '/estado.md', estado('mudou'))
    v.git('commit', '-qm', 'x', '--', TAREFA + '/estado.md')


def test_sem_o_script_o_commit_passa_com_aviso():
    v = Vault()
    (v.home / '.claude' / 'hooks' / SCRIPT.name).unlink()
    v.liga_hook()
    v.tarefa(estado=estado_com(10001))
    r = v.git('commit', '-qm', 'x')
    assert 'estado-tarefa.py' in r.stderr, r.stderr


def test_excecao_no_script_barra_com_mensagem():
    v = Vault()
    (v.home / '.claude' / 'hooks' / SCRIPT.name).write_text('raise RuntimeError("quebrei")\n')
    v.liga_hook()
    v.tarefa()
    r = v.git('commit', '-qm', 'x', ok=False)
    assert r.returncode != 0 and 'commit recusado' in r.stderr and 'quebrei' in r.stderr, r.stderr


def test_falha_do_git_dentro_do_conferidor_nao_libera():
    v = Vault()
    v.tarefa()
    v.env['GIT_INDEX_FILE'] = str(v.d / 'indice-corrompido')
    (v.d / 'indice-corrompido').write_text('lixo')
    r = v.confere()
    assert r.returncode != 0 and 'estado-tarefa' in r.stderr, (r.returncode, r.stderr)


def aviso(v, caminho=None, bruto=None):
    entrada = bruto if bruto is not None else json.dumps({'tool_name': 'Edit',
                                                          'tool_input': {'file_path': str(caminho)}})
    r = v.roda('aviso', entrada=entrada)
    assert r.returncode == 0 and r.stderr == '', (r.returncode, r.stderr)
    return json.loads(r.stdout)['hookSpecificOutput'] if r.stdout else None


def test_aviso_confere_o_disco_e_devolve_erros_e_avisos():
    v = Vault()
    v.tarefa()
    f = v.raiz / TAREFA / 'estado.md'
    assert aviso(v, f) is None
    v.grava(TAREFA + '/estado.md', estado_com(10001).replace('Código feito.', 'O Igor DECIDIU parar.'))
    saida = aviso(v, f)
    assert saida['hookEventName'] == 'PostToolUse'
    assert '10' in saida['additionalContext'] and 'decisoes.md' in saida['additionalContext'], saida


def test_indicio_de_decisao_solta_avisa_sem_barrar():
    for frase in ('Decisão do Igor: parar.', 'decidido ontem', 'O time Decidiu.'):
        v = Vault()
        v.tarefa(estado=estado(frase))
        r = v.confere()
        assert r.returncode == 0 and 'decisoes.md' in r.stderr, (frase, r.returncode, r.stderr)


def test_aviso_ignora_outro_arquivo_e_entrada_estranha():
    v = Vault()
    ruim = estado_com(10001)
    for caminho in (TAREFA + '/plano.md', '20-Areas/nexus/estado.md'):
        assert aviso(v, v.grava(caminho, ruim)) is None, caminho
    for bruto in ('não é json', '[]', '{"tool_input": 3}', '{"tool_input": {"file_path": 3}}', '',
                  json.dumps({'tool_input': {'file_path': str(v.raiz / TAREFA / 'sumiu' / 'estado.md')}}),
                  json.dumps({'tool_input': {'file_path': '/nao/existe/tarefa@9/estado.md'}})):
        assert aviso(v, bruto=bruto) is None, bruto


def test_barra_vertical_fora_de_tabela_conferida_barra():
    boa = '| 14/12 | Igor | Mês | card |\n'
    ruins = {'depois de linha em branco': decisoes(boa.strip()) + '\n| 15/12 | Igor | Dia |  |\n',
             'completa depois de linha em branco': decisoes(boa.strip()) + '\n| 15/12 | Igor | Dia | card |\n',
             'sem | inicial': decisoes(boa.strip()) + '15/12 | Igor | Dia |\n',
             'sem separadora': '## A\n\n| Data | Quem | Decisão | Porquê |\n| 15/12 |  | Dia |  |\n',
             'solta no texto': '## A\n\nVale a | b.\n'}
    for caso, texto in ruins.items():
        v = Vault()
        v.tarefa(decisoes=texto)
        r = v.confere()
        assert r.returncode == 1 and 'decisoes.md' in r.stderr, (caso, r.returncode, r.stderr)


def test_tabela_fora_de_assunto_barra():
    tabela = CABECALHO + '| 14/12 | Igor | Mês | card |\n'
    for texto in ('# Decisões\n\n' + tabela, '## A\n\nx\n\n# Outra parte\n\n' + tabela):
        v = Vault()
        v.tarefa(decisoes=texto)
        barra(v, 'decisoes.md', 'assunto')


def test_texto_fora_de_assunto_tem_o_mesmo_teto():
    for texto in ('# Decisões\n\n%s\n\n## A\n\nx\n', '## A\n\nx\n\n# Outra parte\n\n%s\n'):
        v = Vault()
        v.tarefa(decisoes=texto % ('é' * 7900))
        passa(v)
        v.tarefa(decisoes=texto % ('é' * 8001))
        barra(v, 'decisoes.md', 'fora de assunto')


def test_pathspec_literal_herdado_nao_pula_a_pasta():
    v = Vault()
    v.liga_hook()
    v.tarefa(estado=estado_com(10001))
    r = v.git('--literal-pathspecs', 'commit', '-qm', 'x', ok=False)
    assert r.returncode != 0 and 'estado.md' in r.stderr, (r.returncode, r.stderr)


def test_crase_no_texto_de_abertura_nao_abre_bloco():
    v = Vault()
    v.tarefa(estado=estado('\n```x``` é o comando.\n'))
    passa(v)


def test_bloco_de_codigo_sem_fechar_barra():
    v = Vault()
    v.tarefa(estado=estado() + '\n```\nsobrou\n')
    barra(v, 'estado.md', 'bloco de código')
    v.tarefa(estado=estado(), decisoes=decisoes() + '\n~~~\n| escondida |\n')
    barra(v, 'decisoes.md', 'bloco de código')


def test_coluna_de_decisao_sem_borda_em_negrito_ou_plural():
    for tabela in ('Data | Decisão\n---|---\n14/12 | Mês\n', '| Data | **Decisão** |\n|---|---|\n',
                   '| Data | Decisões |\n|:--|--:|\n', '| DECISÃO | Data |\n|---|---|\n'):
        v = Vault()
        v.tarefa(estado=estado('\n' + tabela))
        r = v.confere()
        assert r.returncode == 1 and 'coluna "Decisão"' in r.stderr, (tabela, r.returncode, r.stderr)


def test_mover_o_historico_para_fora_da_pasta_barra():
    v = Vault()
    v.tarefa()
    v.commit()
    (v.raiz / '20-Areas').mkdir()
    v.git('mv', TAREFA + '/historico.md', '20-Areas/historico.md')
    barra(v, 'historico.md')


def test_estado_com_crlf_passa():
    v = Vault()
    (v.raiz / TAREFA).mkdir(parents=True)
    v.tarefa(estado=None)
    (v.raiz / TAREFA / 'estado.md').write_bytes(estado('\n```\n# x\n```\n').replace('\n', '\r\n').encode('utf-8'))
    v.git('add', '-A')
    passa(v)


def test_aviso_calado_em_tarefa_encerrada():
    v = Vault()
    f = v.grava(TAREFA + '/estado.md', estado('x' * 11000, proximo='Nenhum: entregue.'))
    assert aviso(v, f) is None


def test_tabela_de_arquivos_aceita_subpasta_existente():
    v = Vault()
    v.grava(TAREFA + '/issues/01.md', 'x\n')
    v.tarefa(estado=estado('\n| Arquivo | Quando |\n|---|---|\n| `issues` | já |\n'))
    passa(v)


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
