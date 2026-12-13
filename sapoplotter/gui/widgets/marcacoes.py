"""Editor de uma marcacao manual (linha horizontal/vertical ou ponto)."""
import customtkinter as ctk

from sapoplotter.gui.constantes import GRAFICOS_TEMPORAL, TIPOS_MARCACAO
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD2, COR_BORDA, COR_DANGER, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.widgets.basicos import SeletorCor, entrada_pequena


class LinhaMarcacao(ctk.CTkFrame):
    """Marcacao manual: tipo, grafico, X/Y, cor e (linha horizontal) valor escrito no eixo Y."""

    def __init__(self, master, ao_remover):
        super().__init__(master, fg_color=COR_BG_CARD2, corner_radius=10)
        self.grid_columnconfigure(0, weight=1)
        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.grid(row=0, column=0, padx=8, pady=(8, 4), sticky="ew")
        topo.grid_columnconfigure((0, 1), weight=1)
        kw = {"fg_color": COR_BG, "button_color": COR_BORDA, "button_hover_color": COR_ACCENT, "state": "readonly"}
        self.cb_tipo = ctk.CTkComboBox(topo, values=[t for t, _ in TIPOS_MARCACAO], **kw)
        self.cb_tipo.set(TIPOS_MARCACAO[0][0])
        self.cb_tipo.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.cb_graf = ctk.CTkComboBox(topo, values=[t for _, t in GRAFICOS_TEMPORAL], **kw)
        self.cb_graf.set(GRAFICOS_TEMPORAL[0][1])
        self.cb_graf.grid(row=0, column=1, sticky="ew")
        ctk.CTkButton(topo, text="✕", width=28, fg_color="transparent", hover_color=COR_DANGER,
                      text_color=COR_TEXT_MUTED, command=lambda: ao_remover(self)).grid(row=0, column=2, padx=(6, 0))

        valores = ctk.CTkFrame(self, fg_color="transparent")
        valores.grid(row=1, column=0, padx=8, pady=(0, 8), sticky="ew")
        self.cor = SeletorCor(valores, "", "#808080")
        self.cor.grid(row=0, column=0)
        self.e_x = entrada_pequena(valores, "X", "", 1)
        self.e_y = entrada_pequena(valores, "Y", "", 3)
        self.e_x.configure(width=56); self.e_y.configure(width=56)
        self.sw_valor = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(valores, text="valor no eixo", variable=self.sw_valor, checkbox_width=18,
                        checkbox_height=18, fg_color=COR_ACCENT, hover_color=COR_ACCENT_HOVER,
                        text_color=COR_TEXT, font=ctk.CTkFont(size=11)).grid(row=0, column=5, padx=(8, 0))

    def dados(self):
        def num(e):
            txt = e.get().strip().replace(',', '.')
            try:
                return float(txt) if txt else None
            except ValueError:
                return None
        tipo = dict(TIPOS_MARCACAO)[self.cb_tipo.get()]
        graf = next(g for g, t in GRAFICOS_TEMPORAL if t == self.cb_graf.get())
        return {'grafico': graf, 'tipo': tipo, 'x': num(self.e_x), 'y': num(self.e_y),
                'cor': self.cor.get(), 'valor_eixo': self.sw_valor.get()}
