"""Fixtures compartilhadas: dados sinteticos e a janela da GUI (modo rapido, sem LaTeX)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

import sapoplotter.gui  # noqa: F401  (configura TkAgg + tema, como no app real)


@pytest.fixture(autouse=True)
def backend_agg():
    """Figuras do motor em Agg: a GUI embute as figuras com FigureCanvasTkAgg explicitamente, entao nao
    precisa do backend do pyplot; e o Tk no Windows falha ao abrir muitas janelas de figura seguidas."""
    plt.switch_backend("Agg")
    yield
    plt.close("all")


@pytest.fixture
def csvs(tmp_path):
    """Tres ensaios com tempo em ms (coluna 't_ms') + um arquivo cuja 1a coluna nao e tempo ('rho')."""
    t = np.linspace(0, 7500, 300)
    caminhos = []
    for i, ganho in enumerate([0.5, 0.7, 0.9], 1):
        p = tmp_path / f"arq{i}.csv"
        pd.DataFrame({"t_ms": t + 1000, "h": ganho * (1 - np.exp(-t / 1500)), "u": 2 + i * np.exp(-t / 1000),
                      "pos": np.linspace(0, 10 * i, 300)}).to_csv(p, index=False)
        caminhos.append(str(p))
    r = np.logspace(np.log10(0.03), 3, 400)
    p = tmp_path / "t6_rho.csv"
    pd.DataFrame({"rho": r, "t_ac": 1.6 + 1.59 * np.exp(-r / 0.15), "V0": 27 * r ** 0.55}).to_csv(p, index=False)
    caminhos.append(str(p))
    return caminhos


@pytest.fixture
def app(monkeypatch):
    """Janela principal em modo rapido; dialogos de arquivo/mensagem substituidos por uma fila/lista."""
    import tkinter
    import tkinter.messagebox as mb

    from sapoplotter.gui import utils
    from sapoplotter.gui.app import SapoPlotterApp
    from sapoplotter.gui.paginas import temporal as pag_temporal

    fila, mensagens = [], []
    escolher = lambda *a, **k: fila.pop(0) if fila else ""  # noqa: E731
    monkeypatch.setattr(utils, "escolher_arquivo", escolher)
    monkeypatch.setattr(pag_temporal, "escolher_arquivo", escolher)
    for nome in ("showerror", "showinfo", "showwarning"):
        monkeypatch.setattr(mb, nome, lambda t, m, _n=nome, **k: mensagens.append((_n, t, m)))

    # no Windows a leitura dos arquivos do Tcl/Tk as vezes falha ao abrir muitas janelas seguidas
    # (ex: antivirus lendo tk8.6/msgs/pt.msg); no app real a janela e criada uma unica vez
    for tentativa in range(3):
        try:
            janela = SapoPlotterApp()
            break
        except tkinter.TclError:
            if tentativa == 2:
                raise
    janela.modo_rapido.set(True)
    janela.update()
    janela.fila_arquivos, janela.mensagens = fila, mensagens
    yield janela
    janela.update()
    janela.destroy()
