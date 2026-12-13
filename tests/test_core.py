"""Testes do motor (sem interface)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from sapoplotter import core
from sapoplotter.core import papel


@pytest.fixture(autouse=True)
def estilo_rapido():
    """Sem LaTeX (rapido) e CONFIG restaurado ao fim de cada teste."""
    copia = dict(core.CONFIG)
    usetex = plt.rcParams["text.usetex"]
    plt.rcParams["text.usetex"] = False
    yield
    core.CONFIG.clear()
    core.CONFIG.update(copia)
    plt.rcParams["text.usetex"] = usetex
    plt.close("all")


def _df(n=200):
    t = np.linspace(0, 7.5, n)
    return pd.DataFrame({"t": t, "h": 0.5237 * (1 - np.exp(-t / 1.2)), "u": 2.5 + np.exp(-t)})


def _temporal(curvas, fontes, **kw):
    """Chama o motor como a GUI chama: tudo por curvas_extras + fontes."""
    estilos = {k: v for k in ("est1", "est2", "est_u1", "est_u2", "est_e1", "est_e2") for v in ["-"]}
    estilos.update({k: 0 for k in ("n_markers1", "n_markers2", "n_markers_u1", "n_markers_u2",
                                   "n_markers_e1", "n_markers_e2")})
    return core.criar_plot_temporal(
        None, None, None, None, None, None, None, {"titulo": "", "lx": "x", "ly": "y"}, estilos,
        {"c1": None, "c2": None}, {"p1": 0.7, "p2": 0.8}, {"ox1": 20, "oy1": -15, "ox2": 20, "oy2": 15},
        curvas_extras=curvas, fontes=fontes, highlights=[], **kw)


def _rotulos(axis):
    axis.axes.figure.canvas.draw()
    return [t.get_text() for t in axis.get_ticklabels() if t.get_text()]


def test_n_fontes_e_xlim_cobre_todas():
    a, b = _df(), _df()
    b["t"] = b["t"] + 2
    fig = _temporal({"principal": [{"fonte": 1, "col": "h"}, {"fonte": 2, "col": "h"}, {"fonte": 3, "col": "h"}]},
                    {1: (a, "t"), 2: (b, "t")})  # fonte 3 nao existe: ignorada
    assert len(fig.axes) == 1
    assert len(fig.axes[0].get_lines()) == 2
    assert fig.axes[0].get_xlim() == pytest.approx((0, 9.5))


def test_controle_e_estimacao_so_aparecem_com_curvas():
    d = {1: (_df(), "t")}
    assert len(_temporal({"principal": [{"fonte": 1, "col": "h"}]}, d).axes) == 1
    fig = _temporal({"principal": [{"fonte": 1, "col": "h"}], "controle": [{"fonte": 1, "col": "u"}],
                     "estimacao": [{"fonte": 1, "col": "h"}]}, d)
    assert len(fig.axes) == 3


def test_valor_de_estabilizacao_e_marcacao_no_eixo():
    df = _df()
    assert core.valor_estabilizacao(df["h"], 5) == pytest.approx(df["h"].iloc[-10:].mean())
    fig = _temporal({"principal": [{"fonte": 1, "col": "h", "estab": True, "estab_pct": 5}]}, {1: (df, "t")})
    textos = [t.get_text() for t in fig.axes[0].texts if t.get_gid() == "estabilizacao"]
    assert textos == ["0.523"]


def test_separador_decimal_virgula():
    core.CONFIG["decimal"] = ","
    assert core.trocar_separador("0.5") == "0,5"
    assert core.trocar_separador("$t = 3.75$") == "$t = 3{,}75$"
    fig = _temporal({"principal": [{"fonte": 1, "col": "h"}]}, {1: (_df(), "t")})
    assert all("," in r for r in _rotulos(fig.axes[0].yaxis))


def test_escala_log_limites_e_marcacoes():
    r = np.logspace(np.log10(0.03), 3, 300)
    df = pd.DataFrame({"rho": r, "V0": 27 * r ** 0.55})
    marcacoes = [{"grafico": "principal", "tipo": "h", "y": 24, "valor_eixo": True},
                 {"grafico": "principal", "tipo": "v", "x": 0.781},
                 {"grafico": "principal", "tipo": "p", "x": 0.781, "y": 24}]
    fig = _temporal({"principal": [{"fonte": 1, "col": "V0"}]}, {1: (df, "rho")}, xscale="log",
                    yscales={"principal": "log"}, xlim=(0.03, 1000), ylim=(3, 1500), marcacoes=marcacoes)
    ax = fig.axes[0]
    assert (ax.get_xscale(), ax.get_yscale()) == ("log", "log")
    assert ax.get_xlim() == pytest.approx((0.03, 1000))
    assert "1000" in _rotulos(ax.xaxis)
    assert [t.get_text() for t in ax.texts if t.get_gid() == "estabilizacao"] == ["24"]
    assert len([ln for ln in ax.get_lines() if ln.get_gid() == "estabilizacao"]) == 3


def test_animador_ignora_marcacoes_e_conta_tempo():
    fig = _temporal({"principal": [{"fonte": 1, "col": "h", "estab": True}]}, {1: (_df(), "t")})
    anim = core.AnimadorTemporal(fig, fps=5, velocidade=5)
    assert len(anim.linhas) == 1
    anim.renderizar(2)
    assert anim.txt_tempo.get_text().startswith("$t = ")


def test_pareto():
    dm = pd.DataFrame({"J_IAE": [1.5, 2.25, 3.1, 4.2], "J_TV": [4.3, 3.2, 2.1, 1.05]})
    fig, _ = core.criar_plot_pareto(dm, "J_IAE", "J_TV", None, "min", "min",
                                    {"c_pontos": "b", "c_pareto": "r"}, {"titulo": "", "lx": "x", "ly": "y"})
    assert fig.axes


def test_carregar_e_normalizar(tmp_path):
    p = tmp_path / "a.csv"
    pd.DataFrame({" t ": [0, 500, 1000], "y": [1, 2, "x"]}).to_csv(p, index=False)
    df = core.carregar_dados(str(p))
    assert list(df.columns) == ["t", "y"]          # espacos removidos
    assert df["y"].isna().sum() == 1                # texto -> NaN
    assert core.normalizar_tempo(df.copy(), "t")["t"].max() == 1.0  # ms -> s


@pytest.mark.parametrize("destino,largura_in", [("tcc", 6.3), ("artigo", 3.49), ("artigo", 7.14), ("github", 8.3)])
def test_pagina_papel(destino, largura_in):
    img = np.ones((100, 200, 4))
    pagina = papel.montar_pagina(img, (largura_in, largura_in * 0.55), destino)
    assert len(pagina.axes) == 1           # a figura
    assert len(pagina.texts) > 5           # texto simulado em volta
    w, _h = pagina.get_size_inches()
    assert w >= largura_in                  # a figura cabe na pagina
