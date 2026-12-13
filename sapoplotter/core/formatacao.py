"""Formatacao de numeros e ticks: separador decimal (ponto/virgula) e escalas log."""
import matplotlib.ticker as ticker
import numpy as np

from sapoplotter.core.config import CONFIG


def trocar_separador(s):
    """Troca o ponto decimal por virgula num texto numerico, se CONFIG['decimal'] == ','."""
    if CONFIG.get("decimal", ".") != "," or not s:
        return s
    if '$' in s:  # mathtext/LaTeX: virgula entre chaves evita o espaco extra de pontuacao
        return s.replace('.', '{,}')
    return s.replace('.', ',')


def formatar_numero(v, n=None):
    n = CONFIG.get("n_decimais", 3) if n is None else n
    return trocar_separador(f"%.{n}f" % v)


class FormatadorEscalarSeparador(ticker.ScalarFormatter):
    """ScalarFormatter padrao (eixos sem casas fixas, ex: tempo) respeitando o separador decimal."""
    def __call__(self, x, pos=None):
        return trocar_separador(super().__call__(x, pos))
    def get_offset(self):
        return trocar_separador(super().get_offset())


def aplicar_separador_decimal(fig):
    """Aplica o separador decimal escolhido aos rotulos de todos os eixos da figura."""
    if CONFIG.get("decimal", ".") != ",":
        return
    for ax in fig.axes:
        for eixo in (ax.xaxis, ax.yaxis):
            f = eixo.get_major_formatter()
            if isinstance(f, ticker.FormatStrFormatter):
                eixo.set_major_formatter(ticker.FuncFormatter(
                    lambda x, pos, fs=f.fmt: trocar_separador(fs % x)))
            elif type(f) is ticker.ScalarFormatter:
                eixo.set_major_formatter(FormatadorEscalarSeparador())


def rotulo_log(v, pos=None):
    """Rotulo de tick em escala log como numero comum (0.03, 1, 1000), respeitando o separador decimal."""
    return trocar_separador(f"{v:g}")


def formatar_eixo(axis, log, fmt_str):
    """Escala linear: casas decimais fixas (fmt_str). Log: numeros comuns nas decadas."""
    if log:
        axis.set_major_formatter(ticker.FuncFormatter(rotulo_log))
        axis.set_minor_formatter(ticker.NullFormatter())
    else:
        axis.set_major_formatter(ticker.FormatStrFormatter(fmt_str))


def rotular_menores_log(axis, lim):
    """Eixo log com menos de ~1,5 decada quase nao tem ticks principais: rotula tambem os menores."""
    lo, hi = sorted(lim)
    if lo > 0 and np.log10(hi / lo) < 1.5:
        axis.set_minor_formatter(ticker.FuncFormatter(rotulo_log))
