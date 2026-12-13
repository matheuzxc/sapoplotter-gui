"""Anotacoes sobre os eixos: labels flutuantes, linha de estabilizacao, marcacoes manuais e estilo de marcadores."""
import matplotlib.pyplot as plt
import pandas as pd

from sapoplotter.core.config import CONFIG
from sapoplotter.core.formatacao import formatar_numero, rotulo_log


def adicionar_label_flutuante(ax, x, y, texto, cor, pct_ancora, off_x, off_y):
    if len(x) == 0 or not texto: return 
    idx = int((len(x) - 1) * pct_ancora)
    x_pos, y_pos = x.iloc[idx], y.iloc[idx]

    ax.annotate(texto, xy=(x_pos, y_pos), xytext=(off_x, off_y), 
                textcoords="offset points", color=cor, fontsize=CONFIG["font_size"],
                verticalalignment='center', clip_on=False)


def valor_estabilizacao(y, pct_final=5.0):
    """Valor de regime (estabilizacao) = media dos ultimos `pct_final`% de pontos validos da curva."""
    y = pd.Series(y).dropna()
    if y.empty: return None
    n = max(1, int(round(len(y) * max(0.1, min(100.0, pct_final)) / 100.0)))
    return float(y.iloc[-n:].mean())


def marcar_estabilizacao(ax, valor, cor, texto=None):
    """Linha tracejada horizontal no valor de regime + o valor exato escrito no eixo Y (na cor da curva),
    alinhado com os rotulos dos ticks; o fundo branco cobre um tick que caia no mesmo lugar."""
    ax.axhline(valor, linestyle='--', color=cor, linewidth=0.8, alpha=0.85, zorder=1.5, gid='estabilizacao')
    recuo = plt.rcParams['ytick.major.size'] + plt.rcParams['ytick.major.pad']
    ax.annotate(texto or formatar_numero(valor), xy=(0, valor),
                xycoords=('axes fraction', 'data'), xytext=(-recuo, 0), textcoords='offset points',
                ha='right', va='center', color=cor, fontsize=CONFIG["font_size"], annotation_clip=False,
                zorder=5, gid='estabilizacao', bbox=dict(boxstyle='square,pad=0.1', fc='white', ec='none'))


def desenhar_marcacao(ax, m):
    """Marcacao manual: {'tipo': 'h'|'v'|'p', 'x', 'y', 'cor', 'valor_eixo'} (estatica na animacao)."""
    cor = m.get('cor') or '#808080'
    tipo, x, y = m.get('tipo'), m.get('x'), m.get('y')
    if tipo == 'h' and y is not None:
        if m.get('valor_eixo'):
            marcar_estabilizacao(ax, y, cor, texto=rotulo_log(y))  # valor como digitado (24, 0.781)
        else:
            ax.axhline(y, linestyle='--', color=cor, linewidth=0.8, zorder=1.5, gid='estabilizacao')
    elif tipo == 'v' and x is not None:
        ax.axvline(x, linestyle='--', color=cor, linewidth=0.8, zorder=1.5, gid='estabilizacao')
    elif tipo == 'p' and x is not None and y is not None:
        ax.plot([x], [y], 'o', color=cor, markerfacecolor='none', markersize=m.get('ms') or 7,
                markeredgewidth=1.0, zorder=4, gid='estabilizacao')


def kwargs_marcador(curva):
    """kwargs extras do ax.plot para uma curva (dict) da GUI: tamanho do marcador e marcador vazado."""
    kw = {'markersize': curva.get('ms') or 4}
    if curva.get('vazado'):
        kw['markerfacecolor'] = 'white'
        kw['markeredgewidth'] = 1.0
    return kw
