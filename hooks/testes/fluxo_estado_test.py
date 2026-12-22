#!/usr/bin/env python3
"""Testes dos hooks de fluxo e estado: estado-prompt, estado-inicio, estado-compact, fluxo-skill,
fluxo-agente e conferir-implement-pocock. Rodar: python3 fluxo_estado_test.py
Cada teste monta um HOME falso com cópias dos hooks reais, fluxos de mentira e estado em pasta temporária,
então nada do ~/.claude de verdade é lido ou gravado."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
COPIADOS = ['fluxo-lib.sh', 'estado-prompt.sh', 'estado-inicio.sh', 'estado-compact.sh', 'fluxo-skill.sh',
            'fluxo-agente.sh', 'conferir-implement-pocock.sh']
SESSAO = 'sessao-1'


class Ambiente:
    def __init__(self, manifesto_beta=None):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        claude = self.home / '.claude'
        (claude / 'hooks').mkdir(parents=True)
        for nome in COPIADOS:
            shutil.copy2(HOOKS / nome, claude / 'hooks' / nome)
        self._fluxo('alfa', 'REGRAS-ALFA', {'skills': ['alfa:*', 'solo'], 'agentes': ['alfa-*']})
        self._fluxo('beta', 'REGRAS-BETA', manifesto_beta or {'skills': ['beta-skill']})
        (claude / 'README.md').write_text('README-FAKE\n')
        self.env = {'HOME': str(self.home), 'XDG_STATE_HOME': str(self.home / 'estado'),
                    'XDG_RUNTIME_DIR': str(self.home / 'run'), 'PATH': '/usr/local/bin:/usr/bin:/bin'}

    def _fluxo(self, nome, texto, manifesto):
        pasta = self.home / '.claude' / 'fluxos' / nome
        pasta.mkdir(parents=True)
        (pasta / 'fluxo.md').write_text(texto + '\n')
        (pasta / 'manifesto.json').write_text(json.dumps(manifesto))

    def roda(self, hook, entrada=None, args=(), env_extra=None, cmd_prefixo=()):
        env = dict(self.env, **(env_extra or {}))
        dados = json.dumps(entrada) if isinstance(entrada, dict) else (entrada or '')
        return subprocess.run([*cmd_prefixo, str(self.home / '.claude' / 'hooks' / hook), *args], input=dados,
                              capture_output=True, text=True, env=env)

    def prompt(self, texto, sessao=SESSAO):
        return self.roda('estado-prompt.sh', {'session_id': sessao, 'prompt': texto})

    def fluxo_gravado(self, sessao=SESSAO):
        f = self.home / 'estado' / 'claude-fluxos' / sessao
        return f.read_text().strip() if f.exists() else None

    def marcas(self, sessao=SESSAO):
        return self.home / 'run' / 'claude-estado' / sessao

    def close(self):
        self.tmp.cleanup()


def com_ambiente(fn):
    def embrulho():
        a = Ambiente()
        try:
            fn(a)
        finally:
            a.close()
    embrulho.__name__ = fn.__name__
    return embrulho


# estado-prompt.sh

@com_ambiente
def test_prompt_fluxo_escolhido_injeta_regras_e_grava(a):
    r = a.prompt('vamos começar fluxo@alfa')
    assert r.returncode == 0 and 'REGRAS-ALFA' in r.stdout, r.stdout
    assert a.fluxo_gravado() == 'alfa'


@com_ambiente
def test_prompt_fluxo_inexistente_avisa_e_lista(a):
    r = a.prompt('fluxo@zeta')
    assert r.returncode == 0 and 'fluxo@zeta não existe' in r.stdout and 'Disponíveis: alfa beta' in r.stdout, r.stdout
    assert a.fluxo_gravado() is None


@com_ambiente
def test_prompt_um_fluxo_por_sessao(a):
    a.prompt('fluxo@alfa')
    r = a.prompt('fluxo@beta')
    assert "já segue o fluxo 'alfa'" in r.stdout and 'REGRAS-BETA' not in r.stdout, r.stdout
    assert a.fluxo_gravado() == 'alfa'


@com_ambiente
def test_prompt_repetir_o_mesmo_fluxo_nao_reinjeta(a):
    a.prompt('fluxo@alfa')
    r = a.prompt('fluxo@alfa de novo')
    assert r.stdout == '', r.stdout


@com_ambiente
def test_prompt_nome_de_exemplo_nao_vale(a):
    for exemplo in ('fluxo@nome', 'fluxo@id', 'fluxo@xxx'):
        assert a.prompt('use ' + exemplo).stdout == '', exemplo


@com_ambiente
def test_prompt_gatilho_e_sem_diferenca_de_maiuscula(a):
    r = a.prompt('FLUXO@ALFA')
    assert 'REGRAS-ALFA' in r.stdout, r.stdout


@com_ambiente
def test_prompt_mensagem_de_subagente_e_ignorada(a):
    for texto in ('Another Claude session sent a message: fluxo@alfa', 'oi <agent-message from="x"> fluxo@alfa'):
        r = a.prompt(texto)
        assert r.returncode == 0 and r.stdout == '', texto
    assert a.fluxo_gravado() is None


@com_ambiente
def test_prompt_harness_carrega_readme_uma_vez_e_marca_ativo(a):
    r1 = a.prompt('harness@ briefing')
    assert 'README-FAKE' in r1.stdout and 'Fonte da verdade' in r1.stdout
    assert (a.marcas() / 'ativo').read_text().strip() == str(a.home / '.claude' / 'README.md')
    assert a.prompt('harness@ de novo').stdout == ''


@com_ambiente
def test_prompt_sem_gatilho_nao_imprime_nada(a):
    r = a.prompt('uma mensagem comum')
    assert r.returncode == 0 and r.stdout == ''


@com_ambiente
def test_prompt_sessao_com_caminho_nao_escapa_da_pasta(a):
    r = a.prompt('fluxo@alfa harness@', sessao='../../fuga')
    assert r.returncode == 0
    arquivos = [p.relative_to(a.home) for p in a.home.rglob('*') if 'fuga' in p.name]
    assert arquivos == [], arquivos
    assert (a.marcas('sem-sessao') / 'ativo').exists()


@com_ambiente
def test_prompt_json_invalido_nao_quebra(a):
    r = a.roda('estado-prompt.sh', 'isto não é json')
    assert r.returncode == 0 and r.stdout == ''


# estado-inicio.sh

@com_ambiente
def test_inicio_startup_lembra_gatilhos_sem_carregar_estado(a):
    for origem in ('startup', 'clear'):
        r = a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': origem})
        assert r.returncode == 0 and 'Nenhum fluxo de trabalho escolhido' in r.stdout, r.stdout
        assert 'disponíveis: alfa beta' in r.stdout and 'README-FAKE' not in r.stdout


@com_ambiente
def test_inicio_resume_nao_imprime_nada(a):
    r = a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': 'resume'})
    assert r.returncode == 0 and r.stdout == ''


@com_ambiente
def test_inicio_compact_reinjeta_fluxo_e_estado_ativo(a):
    a.prompt('fluxo@alfa harness@')
    r = a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': 'compact'})
    assert 'REGRAS-ALFA' in r.stdout and 'Contexto compactado' in r.stdout and 'README-FAKE' in r.stdout, r.stdout
    assert 'Nenhum fluxo de trabalho escolhido' not in r.stdout


@com_ambiente
def test_inicio_compact_sem_estado_ativo_so_reinjeta_o_fluxo(a):
    a.prompt('fluxo@alfa')
    r = a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': 'compact'})
    assert 'REGRAS-ALFA' in r.stdout and 'Contexto compactado' not in r.stdout, r.stdout


@com_ambiente
def test_inicio_compact_com_estado_ativo_apagado_nao_quebra(a):
    a.prompt('harness@')
    (a.home / '.claude' / 'README.md').unlink()
    r = a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': 'compact'})
    assert r.returncode == 0 and 'Contexto compactado' not in r.stdout


@com_ambiente
def test_inicio_chama_a_conferencia_da_implement(a):
    plugin = a.home / '.claude' / 'plugins' / 'cache' / 'mattpocock' / 'mattpocock-skills' / '1.0.0'
    _skill_do_plugin(plugin, 'corpo antigo')
    a.roda('conferir-implement-pocock.sh', args=['gravar'])
    _skill_do_plugin(plugin, 'corpo novo')
    r = a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': 'startup'})
    assert 'AVISO' in r.stdout and 'implement-pocock' in r.stdout, r.stdout


@com_ambiente
def test_inicio_startup_mostra_divergencia_do_readme_e_compact_nao(a):
    shutil.copy2(HOOKS / 'harness-check.py', a.home / '.claude' / 'hooks' / 'harness-check.py')
    r = a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': 'startup'})
    assert 'README do harness diverge' in r.stdout and 'estado-prompt' in r.stdout, r.stdout
    assert 'diverge' not in a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': 'compact'}).stdout
    assert a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': 'resume'}).stdout == ''


@com_ambiente
def test_inicio_sem_o_verificador_segue_normal(a):
    r = a.roda('estado-inicio.sh', {'session_id': SESSAO, 'source': 'startup'})
    assert r.returncode == 0 and 'fluxo@' in r.stdout and 'diverge' not in r.stdout, r.stdout


# estado-compact.sh

@com_ambiente
def test_compact_com_estado_ativo_aponta_o_arquivo_e_limpa_as_marcas(a):
    a.prompt('fluxo@alfa harness@')
    assert (a.marcas() / 'carregado-harness').exists()
    r = a.roda('estado-compact.sh', {'session_id': SESSAO})
    assert r.returncode == 0 and 'Fonte da verdade do trabalho: ' + str(a.home / '.claude' / 'README.md') in r.stdout
    assert 'Fluxo desta sessão: alfa' in r.stdout and 'NÃO GRAVADO' in r.stdout
    assert not (a.marcas() / 'carregado-harness').exists() and (a.marcas() / 'ativo').exists()
    assert 'README-FAKE' in a.prompt('harness@').stdout  # a marca saiu, então o estado entra de novo


@com_ambiente
def test_compact_sem_estado_nem_fluxo_diz_que_nao_identificou(a):
    r = a.roda('estado-compact.sh', {'session_id': SESSAO})
    assert r.returncode == 0 and 'nenhum foi identificado' in r.stdout
    assert 'Nenhum fluxo de trabalho escolhido nesta sessão' in r.stdout


# fluxo-skill.sh

def _skill(a, skill, sessao=SESSAO, **extra):
    return a.roda('fluxo-skill.sh', {'session_id': sessao, 'tool_input': {'skill': skill}}, **extra)


@com_ambiente
def test_skill_de_ninguem_sempre_passa(a):
    for sessao_com_fluxo in (False, True):
        if sessao_com_fluxo:
            a.prompt('fluxo@alfa')
        r = _skill(a, 'outra-skill')
        assert r.returncode == 0 and r.stderr == ''


@com_ambiente
def test_skill_de_fluxo_sem_fluxo_na_sessao_e_negada(a):
    r = _skill(a, 'alfa:abrir')
    assert r.returncode == 2 and 'nenhum fluxo foi escolhido' in r.stderr and 'fluxo@<nome>' in r.stderr, r.stderr


@com_ambiente
def test_skill_do_fluxo_da_sessao_passa_com_normalizacao(a):
    a.prompt('fluxo@alfa')
    for nome in ('alfa:abrir', '/ALFA:abrir', '  alfa:abrir ', 'solo'):
        assert _skill(a, nome).returncode == 0, nome


@com_ambiente
def test_skill_de_outro_fluxo_e_negada(a):
    a.prompt('fluxo@alfa')
    r = _skill(a, 'beta-skill')
    assert r.returncode == 2 and "segue o fluxo 'alfa'" in r.stderr and "do fluxo 'beta'" in r.stderr, r.stderr


@com_ambiente
def test_skill_sem_nome_ou_json_vazio_passa(a):
    assert _skill(a, '').returncode == 0
    assert a.roda('fluxo-skill.sh', '{}').returncode == 0


def test_skill_manifesto_invalido_nega():
    a = Ambiente(manifesto_beta={'skills': 'nao-e-lista'})
    try:
        r = _skill(a, 'qualquer')
        assert r.returncode == 2 and 'manifesto inválido' in r.stderr, r.stderr
    finally:
        a.close()


@com_ambiente
def test_skill_sem_jq_falha_fechado(a):
    r = _skill(a, 'alfa:abrir', env_extra={'PATH': ''}, cmd_prefixo=('/bin/bash',))
    assert r.returncode == 2 and 'jq não está instalado' in r.stderr, r.stderr


# fluxo-agente.sh (o manifesto do beta não tem "agentes", como o do fluxo org)

def _agente(a, nome, sessao=SESSAO, **extra):
    return a.roda('fluxo-agente.sh', {'session_id': sessao, 'tool_input': {'subagent_type': nome}}, **extra)


@com_ambiente
def test_agente_de_ninguem_sempre_passa(a):
    for fluxo in (None, 'fluxo@alfa'):
        if fluxo:
            a.prompt(fluxo)
        for nome in ('Explore', 'testador', 'relator', 'general-purpose', 'alfabeto'):
            r = _agente(a, nome)
            assert r.returncode == 0 and r.stderr == '', (nome, r.stderr)


@com_ambiente
def test_agente_do_fluxo_da_sessao_passa(a):
    a.prompt('fluxo@alfa')
    for nome in ('alfa-tela', 'Alfa-Tela'):
        r = _agente(a, nome)
        assert r.returncode == 0 and r.stderr == '', r.stderr


@com_ambiente
def test_agente_de_fluxo_sem_fluxo_na_sessao_e_negado(a):
    r = _agente(a, 'alfa-tela')
    assert r.returncode == 2 and 'nenhum fluxo foi escolhido' in r.stderr and 'alfa beta' in r.stderr, r.stderr


@com_ambiente
def test_agente_de_outro_fluxo_e_negado(a):
    a.prompt('fluxo@beta')
    r = _agente(a, 'alfa-tela')
    assert r.returncode == 2 and "do fluxo 'alfa'" in r.stderr and "segue o fluxo 'beta'" in r.stderr, r.stderr


@com_ambiente
def test_agente_escolha_vale_so_na_sessao_que_escolheu(a):
    a.prompt('fluxo@alfa')
    assert _agente(a, 'alfa-tela', sessao='sessao-2').returncode == 2


@com_ambiente
def test_agente_sem_tipo_passa(a):
    assert a.roda('fluxo-agente.sh', {'session_id': SESSAO, 'tool_input': {'prompt': 'x'}}).returncode == 0


def test_agente_lista_invalida_nega_e_nao_afeta_skill():
    a = Ambiente(manifesto_beta={'skills': ['beta-skill'], 'agentes': 'nao-e-lista'})
    try:
        r = _agente(a, 'Explore')
        assert r.returncode == 2 and 'manifesto inválido' in r.stderr, r.stderr
        assert _skill(a, 'qualquer').returncode == 0
    finally:
        a.close()


@com_ambiente
def test_agente_sem_jq_falha_fechado(a):
    r = _agente(a, 'alfa-tela', env_extra={'PATH': ''}, cmd_prefixo=('/bin/bash',))
    assert r.returncode == 2 and 'jq não está instalado' in r.stderr, r.stderr


# conferir-implement-pocock.sh

def _skill_do_plugin(raiz, corpo, frontmatter='name: implement'):
    pasta = raiz / 'skills' / 'engineering' / 'implement'
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / 'SKILL.md').write_text('---\n%s\n---\n%s\n' % (frontmatter, corpo))


def _plugin(a, versao='1.0.0'):
    (a.home / '.claude' / 'skills' / 'implement-pocock').mkdir(parents=True, exist_ok=True)
    return a.home / '.claude' / 'plugins' / 'cache' / 'mattpocock' / 'mattpocock-skills' / versao


@com_ambiente
def test_conferir_sem_plugin_fica_em_silencio(a):
    r = a.roda('conferir-implement-pocock.sh')
    assert r.returncode == 0 and r.stdout == ''


@com_ambiente
def test_conferir_em_dia_nao_avisa_e_mudanca_de_corpo_avisa(a):
    plugin = _plugin(a)
    _skill_do_plugin(plugin, 'roteiro')
    assert 'origem gravada: plugin 1.0.0' in a.roda('conferir-implement-pocock.sh', args=['gravar']).stdout
    assert a.roda('conferir-implement-pocock.sh').stdout == ''
    _skill_do_plugin(plugin, 'roteiro alterado')
    r = a.roda('conferir-implement-pocock.sh')
    assert r.returncode == 0 and 'AVISO' in r.stdout and '(versão 1.0.0)' in r.stdout, r.stdout
    a.roda('conferir-implement-pocock.sh', args=['gravar'])
    assert a.roda('conferir-implement-pocock.sh').stdout == ''


@com_ambiente
def test_conferir_mudanca_so_no_frontmatter_nao_avisa(a):
    plugin = _plugin(a)
    _skill_do_plugin(plugin, 'roteiro')
    a.roda('conferir-implement-pocock.sh', args=['gravar'])
    _skill_do_plugin(plugin, 'roteiro', frontmatter='name: implement\ndisable-model-invocation: true')
    assert a.roda('conferir-implement-pocock.sh').stdout == ''


@com_ambiente
def test_conferir_usa_a_maior_versao_do_plugin(a):
    _skill_do_plugin(_plugin(a, '1.9.0'), 'roteiro')
    _skill_do_plugin(_plugin(a, '1.10.0'), 'roteiro')
    assert 'plugin 1.10.0' in a.roda('conferir-implement-pocock.sh', args=['gravar']).stdout


@com_ambiente
def test_conferir_sem_hash_guardado_avisa(a):
    _skill_do_plugin(_plugin(a), 'roteiro')
    assert 'AVISO' in a.roda('conferir-implement-pocock.sh').stdout


if __name__ == '__main__':
    n = 0
    for nome, fn in sorted(globals().items()):
        if nome.startswith('test_') and callable(fn):
            fn()
            n += 1
    print('%d testes ok' % n)
