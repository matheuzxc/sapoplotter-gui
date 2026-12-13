"""Pre-visualizacao no papel: monta uma pagina simulada (lorem ipsum) com a figura no tamanho real.

Tudo em pontos tipograficos (1pt = 1/72in), com y medido do topo da pagina ate a linha de base.
Destinos:
  tcc    -> A4 ABNT (margens 3/2 cm, Times 12pt, entrelinha 1,5, legenda acima + "Fonte:" abaixo)
  artigo -> Carta, 2 colunas estilo IEEE (Times 10pt; figura de 1 coluna no meio da coluna,
            ou figura* de 2 colunas no topo da pagina)
  github -> README (texto sans-serif, titulo com filete, imagem no meio)
"""
import io
import random

import matplotlib.image as mpimg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.ft2font import FT2Font

LOREM = (
    "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et "
    "dolore magna aliqua ut enim ad minim veniam quis nostrud exercitation ullamco laboris nisi ut aliquip "
    "ex ea commodo consequat duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu "
    "fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt in culpa qui officia deserunt "
    "mollit anim id est laborum curabitur pretium tincidunt lacus nulla gravida orci a odio nullam varius "
    "turpis et commodo pharetra est eros bibendum elit nec luctus magna felis sollicitudin mauris integer in "
    "mauris eu nibh euismod gravida duis ac tellus et risus vulputate vehicula donec lobortis risus a elit "
    "etiam tempor ut ullamcorper ligula eu tempor congue eros est euismod turpis id tincidunt sapien risus a "
    "quam maecenas fermentum consequat mi donec fermentum pellentesque malesuada nulla a mi"
).split()

COR_TEXTO = "#1a1a1a"


def _paragrafos(seed=7):
    """Gerador infinito de paragrafos lorem ipsum (deterministico: a pagina nao 'pisca' ao regerar)."""
    rnd = random.Random(seed)
    i = 0
    while True:
        n = rnd.randint(55, 110)
        palavras = []
        inicio_frase = True
        for k in range(n):
            p = LOREM[i % len(LOREM)]
            i += 1
            if inicio_frase:
                p = p.capitalize()
                inicio_frase = False
            if k == n - 1:
                p += "."
            elif rnd.random() < 0.08:
                p += "."
                inicio_frase = True
            elif rnd.random() < 0.07:
                p += ","
            palavras.append(p)
        yield palavras


class Diagramador:
    """Escreve texto justificado numa Figure de matplotlib medindo as palavras de verdade."""

    def __init__(self, fig, largura_pt, altura_pt, familia, tamanho, entrelinha):
        self.fig, self.W, self.H = fig, largura_pt, altura_pt
        self.familia, self.tamanho, self.entrelinha = familia, tamanho, entrelinha
        self._cache = {}
        self._fontes = {}
        self.paragrafos = _paragrafos()
        self.espaco = self.medir("a a") - self.medir("aa")

    def medir(self, s, tamanho=None, peso="normal"):
        """Largura (pt) do texto, medida com o FreeType (avancos reais dos glifos)."""
        chave = (s, tamanho, peso)
        if chave not in self._cache:
            tam = tamanho or self.tamanho
            if (tam, peso) not in self._fontes:
                ft = FT2Font(findfont(FontProperties(family=self.familia, weight=peso)))
                ft.set_size(tam, 72)  # 72 dpi: 1 pixel = 1 pt
                self._fontes[(tam, peso)] = ft
            ft = self._fontes[(tam, peso)]
            ft.set_text(s, 0.0)
            self._cache[chave] = ft.get_width_height()[0] / 64.0
        return self._cache[chave]

    def texto(self, x, y, s, tamanho=None, peso="normal", estilo="normal", ha="left", cor=COR_TEXTO):
        self.fig.text(x / self.W, 1 - y / self.H, s, fontsize=tamanho or self.tamanho, fontweight=peso,
                      fontstyle=estilo, family=self.familia, ha=ha, va="baseline", color=cor, usetex=False)

    def linhas_quebradas(self, palavras, largura, recuo=0.0, tamanho=None):
        """Quebra gulosa: lista de (palavras_da_linha, eh_ultima_linha)."""
        linhas, atual, larg_atual, limite = [], [], 0.0, largura - recuo
        esp = self.espaco * (tamanho or self.tamanho) / self.tamanho
        for p in palavras:
            w = self.medir(p, tamanho)
            extra = w if not atual else esp + w
            if atual and larg_atual + extra > limite:
                linhas.append((atual, False))
                atual, larg_atual, limite = [p], w, largura
            else:
                atual.append(p)
                larg_atual += extra
        if atual:
            linhas.append((atual, True))
        return linhas

    def escrever_linha(self, x, y, palavras, largura, justificar, tamanho=None):
        if not justificar or len(palavras) == 1:
            self.texto(x, y, " ".join(palavras), tamanho)
            return
        larguras = [self.medir(p, tamanho) for p in palavras]
        folga = (largura - sum(larguras)) / (len(palavras) - 1)
        for p, w in zip(palavras, larguras):
            self.texto(x, y, p, tamanho)
            x += w + folga

    def encher(self, x, largura, y, y_max, recuo=0.0, justificar=True, espaco_paragrafo=0.0):
        """Preenche a coluna [x, x+largura] com paragrafos de y (1a linha de base) ate y_max."""
        while y <= y_max:
            linhas = self.linhas_quebradas(next(self.paragrafos), largura, recuo)
            for i, (palavras, ultima) in enumerate(linhas):
                if y > y_max:
                    return y
                r = recuo if i == 0 else 0.0
                self.escrever_linha(x + r, y, palavras, largura - r, justificar and not ultima)
                y += self.entrelinha
            y += espaco_paragrafo
        return y

    def legenda(self, x, largura, y, texto, tamanho, centralizar_curta=True):
        """Legenda de figura (centralizada se couber numa linha, senao justificada). Devolve o y seguinte."""
        palavras = texto.split()
        entrelinha = tamanho * 1.2
        if centralizar_curta and self.medir(texto, tamanho) <= largura:
            self.texto(x + largura / 2, y, texto, tamanho, ha="center")
            return y + entrelinha
        for palavras_l, ultima in self.linhas_quebradas(palavras, largura, tamanho=tamanho):
            self.escrever_linha(x, y, palavras_l, largura, not ultima, tamanho)
            y += entrelinha
        return y

    def imagem(self, img, x, y_topo, larg, alt):
        ax = self.fig.add_axes([x / self.W, 1 - (y_topo + alt) / self.H, larg / self.W, alt / self.H])
        ax.imshow(img, aspect="auto", interpolation="antialiased")
        ax.set_axis_off()


def renderizar_figura(fig, tamanho_in, dpi=300):
    """PNG (array RGBA) da figura no tamanho oficial, sem mexer no tamanho que o preview estiver usando."""
    tamanho_preview = tuple(fig.get_size_inches())
    fig.set_size_inches(*tamanho_in)
    try:
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=dpi, facecolor="white")
    finally:
        fig.set_size_inches(*tamanho_preview)
    buf.seek(0)
    return mpimg.imread(buf)


def montar_pagina(img, tamanho_in, destino, dpi=100):
    """Figure da pagina simulada com a figura `img` (array) de `tamanho_in` polegadas."""
    fw, fh = tamanho_in[0] * 72.0, tamanho_in[1] * 72.0
    if destino == "tcc":
        return _pagina_tcc(img, fw, fh, dpi)
    if destino == "github":
        return _pagina_github(img, fw, fh, dpi)
    return _pagina_artigo(img, fw, fh, dpi)


def _nova(largura_pt, altura_pt, dpi):
    fig = Figure(figsize=(largura_pt / 72.0, altura_pt / 72.0), dpi=dpi, facecolor="white")
    return fig


def _pagina_tcc(img, fw, fh, dpi):
    W, H = 595.0, 842.0                     # A4
    esq, dir_, topo, base = 85.0, 57.0, 85.0, 57.0   # 3 cm / 2 cm
    larg = W - esq - dir_                   # 453pt ~ 16 cm (a figura do destino tcc tem 455pt)
    fig = _nova(W, H, dpi)
    d = Diagramador(fig, W, H, "Times New Roman", 12, 18)   # entrelinha 1,5
    recuo = 35.4                            # 1,25 cm
    d.texto(W - dir_, 57.0, "27", 10)       # numero da pagina (canto superior direito)
    y = topo + 12
    d.texto(esq, y, "4.2  RESULTADOS", 12, peso="bold")
    y += 18 * 2
    y = d.encher(esq, larg, y, y + 18 * 7, recuo)
    # legenda acima (ABNT), figura, fonte abaixo
    y += 6
    y = d.legenda(esq, larg, y, "Figura 3 – Lorem ipsum dolor sit amet, consectetur adipiscing elit.", 10)
    x_fig = esq + (larg - fw) / 2
    d.imagem(img, x_fig, y - 4, fw, fh)
    y += fh + 8
    d.texto(x_fig, y, "Fonte: Elaborado pelo autor (2026).", 10)
    y += 18 * 1.6
    d.encher(esq, larg, y, H - base, recuo)
    return fig


def _pagina_artigo(img, fw, fh, dpi):
    W, H = 612.0, 792.0                     # Carta (IEEE)
    col, sep = 252.0, 12.0
    esq = (W - 2 * col - sep) / 2           # 48pt
    topo, base = 54.0, 54.0
    fig = _nova(W, H, dpi)
    d = Diagramador(fig, W, H, "Times New Roman", 10, 12)
    xs = (esq, esq + col + sep)
    recuo = 10.0
    legenda = ("Fig. 3.  Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod "
               "tempor incididunt ut labore et dolore magna aliqua.")

    if fw > col + 1:   # figura de 2 colunas (figure*): no topo da pagina, ocupando a largura toda
        larg_total = 2 * col + sep
        x_fig = esq + (larg_total - fw) / 2
        d.imagem(img, x_fig, topo, fw, fh)
        y = topo + fh + 10
        y = d.legenda(esq, larg_total, y, legenda, 8)
        y_cols = y + 10
        y1 = y_cols
        d.texto(xs[0] + col / 2, y1, "IV. RESULTADOS", 10, ha="center")
        d.encher(xs[0], col, y1 + 16, H - base, recuo)
        d.encher(xs[1], col, y_cols, H - base, recuo)
        return fig

    # figura de 1 coluna: no meio da coluna da esquerda, texto em volta
    y = topo + 10
    d.texto(xs[0] + col / 2, y, "IV. RESULTADOS", 10, ha="center")
    y = d.encher(xs[0], col, y + 16, topo + 0.30 * (H - topo - base), recuo)
    y += 4
    x_fig = xs[0] + (col - fw) / 2
    d.imagem(img, x_fig, y, fw, fh)
    y += fh + 10
    y = d.legenda(xs[0], col, y, legenda, 8)
    d.encher(xs[0], col, y + 10, H - base, recuo)
    d.encher(xs[1], col, topo + 10, H - base, recuo)
    return fig


def _pagina_github(img, fw, fh, dpi):
    margem = 40.0
    W = max(fw + 2 * margem, 560.0)
    larg = W - 2 * margem
    H = 40 + 34 + 16 * 4 + 20 + fh + 24 + 16 * 5 + 30
    fig = _nova(W, H, dpi)
    d = Diagramador(fig, W, H, "Segoe UI", 11, 16)
    y = 40.0
    d.texto(margem, y, "Resultados", 18, peso="bold")
    fig.add_artist(_filete(fig, margem, y + 9, larg, W, H))
    y += 34
    y = d.encher(margem, larg, y, y + 16 * 3, justificar=False)
    y += 8
    d.imagem(img, margem, y, fw, fh)
    y += fh + 24
    d.encher(margem, larg, y, H - 30, justificar=False)
    return fig


def _filete(fig, x, y, larg, W, H):
    from matplotlib.lines import Line2D
    return Line2D([x / W, (x + larg) / W], [1 - y / H, 1 - y / H], transform=fig.transFigure,
                  color="#d0d7de", linewidth=0.8)
