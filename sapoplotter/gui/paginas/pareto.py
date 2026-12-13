"""Pagina Pareto (trade-off entre metricas)."""
import customtkinter as ctk

from sapoplotter import core
from sapoplotter.gui.constantes import METRICAS_COLUNAS_PADRAO, SENTINEL_NENHUM
from sapoplotter.gui.paginas.base import PaginaBase
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD2, COR_BORDA, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import envolver_math, texto_seguro_latex, valor_opcional
from sapoplotter.gui.widgets.basicos import SeletorCor, SeletorLabel
from sapoplotter.gui.widgets.origem_dados import PainelOrigemDados


class PaginaPareto(PaginaBase):
    def __init__(self, master, app):
        super().__init__(master, app, "Pareto (Trade-off)",
                          "Compara controladores por duas metricas de custo e destaca a fronteira otima.")
        self.df = None

        c = self.cartao("Dados de Origem")
        self.origem = PainelOrigemDados(c, self._quando_dados_prontos)
        self.origem.grid(row=0, column=0, sticky="ew")

        c = self.cartao("Eixos e Filtro")
        cols0 = METRICAS_COLUNAS_PADRAO
        ctk.CTkLabel(c, text="Eixo X (custo 1)", text_color=COR_TEXT_MUTED, anchor="w").grid(row=0, column=0, sticky="w")
        self.cb_cx = ctk.CTkComboBox(c, values=cols0, fg_color=COR_BG, button_color=COR_BORDA, button_hover_color=COR_ACCENT)
        self.cb_cx.set("J_IAE"); self.cb_cx.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        ctk.CTkLabel(c, text="Eixo Y (custo 2)", text_color=COR_TEXT_MUTED, anchor="w").grid(row=2, column=0, sticky="w")
        self.cb_cy = ctk.CTkComboBox(c, values=cols0, fg_color=COR_BG, button_color=COR_BORDA, button_hover_color=COR_ACCENT)
        self.cb_cy.set("J_TV"); self.cb_cy.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        ctk.CTkLabel(c, text="Coluna de labels", text_color=COR_TEXT_MUTED, anchor="w").grid(row=4, column=0, sticky="w")
        self.cb_clabel = ctk.CTkComboBox(c, values=[SENTINEL_NENHUM] + cols0, fg_color=COR_BG, button_color=COR_BORDA, button_hover_color=COR_ACCENT)
        self.cb_clabel.set("Arquivo"); self.cb_clabel.grid(row=5, column=0, sticky="ew", pady=(0, 8))
        ctk.CTkLabel(c, text="Filtrar por coluna (opcional)", text_color=COR_TEXT_MUTED, anchor="w").grid(row=6, column=0, sticky="w")
        self.cb_filtro = ctk.CTkComboBox(c, values=[SENTINEL_NENHUM] + cols0, fg_color=COR_BG, button_color=COR_BORDA, button_hover_color=COR_ACCENT)
        self.cb_filtro.set(SENTINEL_NENHUM); self.cb_filtro.grid(row=7, column=0, sticky="ew", pady=(0, 8))
        ctk.CTkLabel(c, text="Valor do filtro", text_color=COR_TEXT_MUTED, anchor="w").grid(row=8, column=0, sticky="w")
        self.e_filtro_valor = ctk.CTkEntry(c, fg_color=COR_BG)
        self.e_filtro_valor.grid(row=9, column=0, sticky="ew")

        c = self.cartao("Otimizacao")
        ctk.CTkLabel(c, text="Eixo X", text_color=COR_TEXT_MUTED, anchor="w").grid(row=0, column=0, sticky="w")
        self.seg_objx = ctk.CTkSegmentedButton(c, values=["Minimizar", "Maximizar"], fg_color=COR_BG_CARD2,
                                                selected_color=COR_ACCENT, selected_hover_color=COR_ACCENT_HOVER,
                                                unselected_color=COR_BG_CARD2, text_color=COR_TEXT)
        self.seg_objx.set("Minimizar"); self.seg_objx.grid(row=1, column=0, sticky="ew", pady=(4, 8))
        ctk.CTkLabel(c, text="Eixo Y", text_color=COR_TEXT_MUTED, anchor="w").grid(row=2, column=0, sticky="w")
        self.seg_objy = ctk.CTkSegmentedButton(c, values=["Minimizar", "Maximizar"], fg_color=COR_BG_CARD2,
                                                selected_color=COR_ACCENT, selected_hover_color=COR_ACCENT_HOVER,
                                                unselected_color=COR_BG_CARD2, text_color=COR_TEXT)
        self.seg_objy.set("Minimizar"); self.seg_objy.grid(row=3, column=0, sticky="ew", pady=(4, 0))

        c = self.cartao("Estilo")
        self.cor_pontos = SeletorCor(c, "Cor dos subotimos", core.CORES_PRESET['11'][1])
        self.cor_pontos.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.cor_pareto = SeletorCor(c, "Cor da fronteira de Pareto", core.CORES_PRESET['1'][1])
        self.cor_pareto.grid(row=1, column=0, sticky="ew")

        c = self.cartao("Textos")
        ctk.CTkLabel(c, text="Titulo", text_color=COR_TEXT_MUTED, anchor="w").grid(row=0, column=0, sticky="w")
        self.e_titulo = ctk.CTkEntry(c, fg_color=COR_BG)
        self.e_titulo.insert(0, "Trade-off: Controle vs. Esforco")
        self.e_titulo.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self.lbl_x = SeletorLabel(c, "Eixo X")
        self.lbl_x.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        self.lbl_y = SeletorLabel(c, "Eixo Y")
        self.lbl_y.grid(row=3, column=0, sticky="ew")

    def _quando_dados_prontos(self, df):
        self.df = df
        cols = list(df.columns)
        for combo, padrao in ((self.cb_cx, "J_IAE"), (self.cb_cy, "J_TV")):
            combo.configure(values=cols)
            combo.set(padrao if padrao in cols else cols[0])
        self.cb_clabel.configure(values=[SENTINEL_NENHUM] + cols)
        self.cb_clabel.set("Arquivo" if "Arquivo" in cols else SENTINEL_NENHUM)
        self.cb_filtro.configure(values=[SENTINEL_NENHUM] + cols)
        self.cb_filtro.set(SENTINEL_NENHUM)
        if not self.lbl_x.get():
            self.lbl_x.set(texto_seguro_latex(self.cb_cx.get()))
        if not self.lbl_y.get():
            self.lbl_y.set(texto_seguro_latex(self.cb_cy.get()))

    def gerar(self):
        df = self.origem.df
        if df is None or df.empty:
            raise ValueError("Carregue dados validos primeiro (CSV ou arquivos brutos).")
        cx, cy = self.cb_cx.get(), self.cb_cy.get()
        if cx not in df.columns or cy not in df.columns:
            raise ValueError("Selecione colunas validas para os eixos X e Y.")
        clabel = valor_opcional(self.cb_clabel)

        filtro_col = valor_opcional(self.cb_filtro)
        if filtro_col:
            val = self.e_filtro_valor.get().strip()
            try:
                val_conv = float(val) if df[filtro_col].dtype != object else val
                df = df[df[filtro_col] == val_conv]
            except Exception:
                pass
        if df.empty:
            raise ValueError("Nenhum dado encontrado com os filtros aplicados.")

        obj_x = 'min' if self.seg_objx.get() == 'Minimizar' else 'max'
        obj_y = 'min' if self.seg_objy.get() == 'Minimizar' else 'max'

        labels = {
            'titulo': self.e_titulo.get().strip(),
            'lx': envolver_math(self.lbl_x.get()) or envolver_math(texto_seguro_latex(cx)),
            'ly': envolver_math(self.lbl_y.get()) or envolver_math(texto_seguro_latex(cy)),
        }
        cores = {'c_pontos': self.cor_pontos.get(), 'c_pareto': self.cor_pareto.get()}

        fig, _idx = core.criar_plot_pareto(df.reset_index(drop=True), cx, cy, clabel, obj_x, obj_y, cores, labels)
        return fig
