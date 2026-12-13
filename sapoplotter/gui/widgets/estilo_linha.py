"""Seletores de estilo de linha/marcador."""
import customtkinter as ctk

from sapoplotter.gui.constantes import LINHA_POR_ROTULO, MARCADORES, MARCADOR_POR_ROTULO, TIPOS_LINHA
from sapoplotter.gui.tema import COR_ACCENT, COR_BG, COR_BG_CARD2, COR_BORDA, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import texto_seguro_latex
from sapoplotter.gui.widgets.basicos import SeletorCor, SeletorLabel, entrada_pequena


class SeletorEstiloLinha(ctk.CTkFrame):
    """Dois combos lado a lado: tipo de linha + marcador. get() devolve o formato matplotlib (ex: "o--")."""

    def __init__(self, master, padrao="-", vazado=False, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure((0, 1), weight=1)
        kw = {"fg_color": COR_BG, "button_color": COR_BORDA, "button_hover_color": COR_ACCENT, "width": 60}
        self.cb_linha = ctk.CTkComboBox(self, values=[r for r, _c in TIPOS_LINHA], **kw)
        self.cb_linha.grid(row=0, column=0, sticky="ew", padx=(0, 3))
        self.cb_marcador = ctk.CTkComboBox(self, values=[r for r, _c, _v in MARCADORES], **kw)
        self.cb_marcador.grid(row=0, column=1, sticky="ew", padx=(3, 0))
        self.set(padrao, vazado)

    def set(self, fmt, vazado=False):
        fmt = fmt or "-"
        linha = ""
        # pega o sufixo mais longo que casa ("--" e "-." antes de "-")
        for _r, c in sorted(TIPOS_LINHA, key=lambda t: -len(t[1])):
            if c and fmt.endswith(c):
                linha = c
                break
        marcador = fmt[:len(fmt) - len(linha)] if linha else fmt
        self.cb_linha.set(next(r for r, c in TIPOS_LINHA if c == linha))
        rotulo = next((r for r, c, v in MARCADORES if c == marcador and v == vazado), None) \
            or next((r for r, c, _v in MARCADORES if c == marcador), MARCADORES[0][0])
        self.cb_marcador.set(rotulo)

    def get(self):
        linha = LINHA_POR_ROTULO.get(self.cb_linha.get(), "-")
        marcador, _vaz = MARCADOR_POR_ROTULO.get(self.cb_marcador.get(), ("", False))
        return (marcador + linha) or "-"  # nem linha nem marcador: cai para linha solida

    def vazado(self):
        return MARCADOR_POR_ROTULO.get(self.cb_marcador.get(), ("", False))[1]


class LinhaEstiloMetrica(ctk.CTkFrame):
    """Bloco de estilo (cor/marcadores, linha+marcador, label) para uma metrica selecionada."""

    def __init__(self, master, coluna, cor_padrao, estilo_padrao="o-", label_padrao=None):
        super().__init__(master, fg_color=COR_BG_CARD2, corner_radius=10)
        self.coluna = coluna
        self.grid_columnconfigure(0, weight=1)

        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.grid(row=0, column=0, padx=10, pady=(10, 6), sticky="ew")
        ctk.CTkLabel(topo, text=coluna, font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=COR_TEXT, anchor="w", width=100).grid(row=0, column=0, padx=(0, 4))
        self.cor = SeletorCor(topo, "", cor_padrao)
        self.cor.grid(row=0, column=1, padx=4)
        self.marcadores = entrada_pequena(topo, "Nº", "0", 2)
        self.ms = entrada_pequena(topo, "Tam", "4", 4)

        self.estilo = SeletorEstiloLinha(self, estilo_padrao)
        self.estilo.grid(row=1, column=0, padx=10, pady=(0, 6), sticky="ew")

        self.label = SeletorLabel(self, "Label (legenda do grafico)",
                                   label_padrao if label_padrao is not None else texto_seguro_latex(coluna))
        self.label.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="ew")


def criar_cabecalho_linhas_metrica(master):
    """Legenda curta explicando o bloco de estilo de cada LinhaEstiloMetrica."""
    cab = ctk.CTkFrame(master, fg_color="transparent")
    ctk.CTkLabel(cab, text="Metrica · Cor · Nº marcadores (0 = todos) · Tamanho · Linha + Marcador · Label",
                 font=ctk.CTkFont(size=10, weight="bold"), text_color=COR_TEXT_MUTED, anchor="w",
                 wraplength=320, justify="left").pack(anchor="w", padx=2)
    return cab
