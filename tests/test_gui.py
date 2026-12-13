"""Testes de fumaca da interface: fluxos principais de ponta a ponta (com janela Tk real, modo rapido)."""
import pandas as pd
import pytest

from sapoplotter import core
from sapoplotter.gui.utils import parece_tempo


def _carregar(app, pagina, caminhos):
    """Carrega o 1o arquivo na linha existente e os demais pelo [+ Arquivo]."""
    app.fila_arquivos.extend(caminhos)
    pagina._carregar_arquivo(pagina.arquivos[0])
    for _ in caminhos[1:]:
        pagina._adicionar_arquivo()


@pytest.mark.parametrize("nome,esperado", [("t", True), ("Time", True), ("t_ms", True), ("Tempo (s)", True),
                                           ("time [ms]", True), ("rho", False), ("t_ac", False), ("V0", False)])
def test_parece_tempo(nome, esperado):
    assert parece_tempo(nome) is esperado


def test_varios_arquivos_curvas_e_remocao(app, csvs):
    p = app.paginas["temporal"]
    _carregar(app, p, csvs[:3])
    p._adicionar_arquivo()  # cancelado: nao sobra linha vazia
    assert [a.lbl.cget("text") for a in p.arquivos] == [
        "Arquivo 1:  arq1.csv", "Arquivo 2:  arq2.csv", "Arquivo 3:  arq3.csv"]
    principal = p.curvas["principal"]
    assert [ln.cb_arq.get() for ln in principal.linhas] == ["Arquivo 1", "Arquivo 2", "Arquivo 3"]

    ctrl = p.curvas["controle"]
    ctrl.adicionar()
    ctrl.linhas[0]._arquivo_mudou("Arquivo 3")
    ctrl.linhas[0].selecionar_coluna("u")
    fig = p.gerar()
    assert [len(ax.get_lines()) for ax in fig.axes] == [3, 1]
    assert fig.axes[0].get_xlim() == pytest.approx((0, 7.5))  # ms -> s e t inicial zerado

    p._remover_arquivo(p.arquivos[1])
    assert [a.lbl.cget("text") for a in p.arquivos] == ["Arquivo 1:  arq1.csv", "Arquivo 2:  arq3.csv"]
    assert [ln.cb_arq.get() for ln in principal.linhas] == ["Arquivo 1", "Arquivo 2"]
    assert len(p.gerar().axes[0].get_lines()) == 2


def test_eixo_x_escolhido_e_label(app, csvs):
    p = app.paginas["temporal"]
    _carregar(app, p, csvs[:2])
    a2 = p.arquivos[1]
    a2.cb_x.set("pos")  # sem disparar o command: o gerar sincroniza
    fig = p.gerar()
    assert fig.axes[-1].get_xlabel() == r"$\text{pos}$"
    assert fig.axes[0].get_xlim() == pytest.approx((0, 20))
    a2._x_mudou("t_ms")
    assert p.lbl_x.get() == p._lbl_x_padrao


def test_primeira_coluna_que_nao_e_tempo(app, csvs):
    p = app.paginas["temporal"]
    _carregar(app, p, csvs[3:])
    a = p.arquivos[0]
    assert a.x == "rho" and not a.sw_tempo.get()
    fig = p.gerar()
    assert fig.axes[0].get_xlim()[0] == pytest.approx(0.03)  # nao foi zerado


def test_eixos_log_e_marcacoes(app, csvs):
    p = app.paginas["temporal"]
    _carregar(app, p, csvs[3:])
    p.curvas["principal"].linhas[0].selecionar_coluna("V0")
    p.log_x.set(True)
    p.log_y.set(True)
    p.e_xlim_min.insert(0, "0,03")
    p.e_xlim_max.insert(0, "1000")
    p._adicionar_marcacao()
    m = p.marcacoes[0]
    m.e_y.insert(0, "24")
    ax = p.gerar().axes[0]
    assert (ax.get_xscale(), ax.get_yscale()) == ("log", "log")
    assert ax.get_xlim() == pytest.approx((0.03, 1000))
    assert [t.get_text() for t in ax.texts if t.get_gid() == "estabilizacao"] == ["24"]


def test_separador_decimal_pela_barra_lateral(app, csvs):
    p = app.paginas["temporal"]
    _carregar(app, p, csvs[:1])
    app.seg_decimal.set("Virgula  0,5")
    app.aplicar_destino()
    assert core.CONFIG["decimal"] == ","
    app.seg_decimal.set("Ponto  0.5")
    app.aplicar_destino()
    assert core.CONFIG["decimal"] == "."


@pytest.mark.parametrize("destino,cols", [("tcc", "1"), ("artigo", "1"), ("artigo", "2"), ("github", "1")])
def test_previa_no_papel_e_escala_real(app, csvs, destino, cols):
    p = app.paginas["temporal"]
    _carregar(app, p, csvs[:1])
    app.seg_destino.set(destino)
    p.seg_cols.set(cols)
    p._gerar_seguro()
    assert not app.mensagens
    p._alternar_papel()
    app.update()
    assert p.modo_papel and p.canvas_papel is not None
    p._alternar_escala_real()
    assert p.escala_real and not p.modo_papel  # modos exclusivos


def test_animacao(app, csvs):
    pa = app.paginas["animacao"]
    assert not pa.btn_papel.winfo_ismapped()
    _carregar(app, pa, csvs[:1])
    anim = core.AnimadorTemporal(pa.gerar(), fps=5, velocidade=5)
    anim.renderizar(3)
    assert anim.n_frames > 3


def test_metricas_por_posicao(app):
    dm = pd.DataFrame({"Arquivo": [1, 2, 3, 4], "Alvo (m)": [.1, .15, .2, .25],
                       "J_IAE": [1.5, 2.25, 3.1, 4.2], "J_TV": [4.3, 3.2, 2.1, 1.05]})
    pm = app.paginas["metricas"]
    pm._quando_dados_prontos(dm)
    assert pm.gerar().axes
