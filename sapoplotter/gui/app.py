"""Janela principal: barra lateral (destino, fonte, separador decimal) e navegacao entre paginas."""
import customtkinter as ctk
import matplotlib.pyplot as plt

from sapoplotter import core
from sapoplotter.gui.paginas.animacao import PaginaAnimacao
from sapoplotter.gui.paginas.calculadora import PaginaCalculadora
from sapoplotter.gui.paginas.metricas import PaginaMetricasPosicao
from sapoplotter.gui.paginas.pareto import PaginaPareto
from sapoplotter.gui.paginas.temporal import PaginaTemporal
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD, COR_BG_CARD2, COR_BORDA, COR_TEXT, COR_TEXT_MUTED


class SapoPlotterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SapoPlotter")
        self.geometry("1320x840")
        self.minsize(1080, 680)
        self.configure(fg_color=COR_BG)

        self.modo_rapido = ctk.BooleanVar(value=False)
        # proporcoes[destino]['1'|'2'][num_axes] = razao altura/largura (fh = fw * razao)
        self.proporcoes = {
            destino: {'1': {1: 0.55, 2: 1.15, 3: 1.15}, '2': {1: 0.55, 2: 0.8, 3: 0.85}}
            for destino in ("tcc", "artigo", "github")
        }

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._montar_sidebar()

        self.container = ctk.CTkFrame(self, fg_color=COR_BG)
        self.container.grid(row=0, column=1, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.paginas = {}
        for nome, Classe in [("temporal", PaginaTemporal), ("animacao", PaginaAnimacao), ("pareto", PaginaPareto),
                              ("metricas", PaginaMetricasPosicao), ("calculadora", PaginaCalculadora)]:
            pag = Classe(self.container, self)
            pag.grid(row=0, column=0, sticky="nsew")
            self.paginas[nome] = pag

        self._selecionar_pagina("temporal")

    def _montar_sidebar(self):
        barra = ctk.CTkFrame(self, width=240, fg_color=COR_BG_CARD, corner_radius=0)
        barra.grid(row=0, column=0, sticky="nsew")
        barra.grid_propagate(False)
        barra.grid_rowconfigure(3, weight=1)

        topo = ctk.CTkFrame(barra, fg_color="transparent")
        topo.grid(row=0, column=0, sticky="ew", padx=20, pady=(26, 4))
        linha_logo = ctk.CTkFrame(topo, fg_color="transparent")
        linha_logo.pack(anchor="w")
        ctk.CTkLabel(linha_logo, text="🐸", font=ctk.CTkFont(size=30)).pack(side="left")
        ctk.CTkLabel(linha_logo, text="📈", font=ctk.CTkFont(size=15), text_color=COR_ACCENT).pack(side="left", padx=(4, 0))
        ctk.CTkLabel(topo, text="SAPOPLOTTER", font=ctk.CTkFont(size=18, weight="bold"),
                     text_color=COR_TEXT).pack(anchor="w", pady=(6, 0))
        ctk.CTkLabel(topo, text="graficos cientificos padronizados", font=ctk.CTkFont(size=11),
                     text_color=COR_TEXT_MUTED).pack(anchor="w")

        ctk.CTkFrame(barra, height=1, fg_color=COR_BORDA).grid(row=1, column=0, sticky="ew", padx=20, pady=14)

        nav = ctk.CTkFrame(barra, fg_color="transparent")
        nav.grid(row=2, column=0, sticky="ew", padx=14)
        self.nav_botoes = {}
        itens = [
            ("temporal", "📈  Serie Temporal"),
            ("animacao", "🎬  Animacao"),
            ("pareto", "⚖️  Pareto (Trade-off)"),
            ("metricas", "📊  Metricas por Posicao"),
            ("calculadora", "🧮  Calculadora"),
        ]
        for nome, texto in itens:
            btn = ctk.CTkButton(nav, text=texto, anchor="w", corner_radius=10, height=40,
                                 fg_color="transparent", hover_color=COR_BG_CARD2, text_color=COR_TEXT,
                                 font=ctk.CTkFont(size=13), command=lambda n=nome: self._selecionar_pagina(n))
            btn.pack(fill="x", pady=3)
            self.nav_botoes[nome] = btn

        config = ctk.CTkFrame(barra, fg_color="transparent")
        config.grid(row=4, column=0, sticky="ew", padx=20, pady=(10, 4))
        ctk.CTkLabel(config, text="DESTINO", font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=COR_TEXT_MUTED).pack(anchor="w")
        self.seg_destino = ctk.CTkSegmentedButton(config, values=["tcc", "artigo", "github"],
                                                    fg_color=COR_BG_CARD2, selected_color=COR_ACCENT,
                                                    selected_hover_color=COR_ACCENT_HOVER,
                                                    unselected_color=COR_BG_CARD2, text_color=COR_TEXT,
                                                    command=self._destino_mudou)
        self.seg_destino.set("tcc")
        self.seg_destino.pack(fill="x", pady=(4, 10))
        ctk.CTkButton(config, text="Proporcoes...", height=26, fg_color="transparent", border_width=1,
                      border_color=COR_BORDA, text_color=COR_TEXT_MUTED, hover_color=COR_BG_CARD2,
                      font=ctk.CTkFont(size=11), command=self._abrir_proporcoes).pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(config, text="SEPARADOR DECIMAL", font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=COR_TEXT_MUTED).pack(anchor="w")
        self.seg_decimal = ctk.CTkSegmentedButton(config, values=["Ponto  0.5", "Virgula  0,5"],
                                                    fg_color=COR_BG_CARD2, selected_color=COR_ACCENT,
                                                    selected_hover_color=COR_ACCENT_HOVER,
                                                    unselected_color=COR_BG_CARD2, text_color=COR_TEXT)
        self.seg_decimal.set("Ponto  0.5")
        self.seg_decimal.pack(fill="x", pady=(4, 10))
        ctk.CTkSwitch(config, text="Modo rapido (sem LaTeX)", variable=self.modo_rapido,
                      progress_color=COR_ACCENT, font=ctk.CTkFont(size=11), text_color=COR_TEXT_MUTED).pack(anchor="w")

        ctk.CTkLabel(barra, text="sapoplotter · GUI", font=ctk.CTkFont(size=10),
                     text_color=COR_TEXT_MUTED).grid(row=5, column=0, pady=14)

    def _selecionar_pagina(self, nome):
        self.paginas[nome].tkraise()
        for n, btn in self.nav_botoes.items():
            selecionado = n == nome
            btn.configure(fg_color=COR_ACCENT if selecionado else "transparent",
                          text_color="#0b120d" if selecionado else COR_TEXT)
        pag = self.paginas[nome]
        if hasattr(pag, "atualizar_chip_destino"):
            pag.atualizar_chip_destino()

    def _destino_mudou(self, _valor=None):
        for pag in self.paginas.values():
            if hasattr(pag, "atualizar_chip_destino"):
                pag.atualizar_chip_destino()

    def _abrir_proporcoes(self):
        destino = self.seg_destino.get()
        valores = self.proporcoes[destino]

        popup = ctk.CTkToplevel(self)
        popup.title(f"Proporcoes — {destino}")
        popup.geometry("380x340")
        popup.configure(fg_color=COR_BG)
        popup.transient(self)
        popup.after(50, lambda: (popup.lift(), popup.focus_force(), popup.grab_set()))

        ctk.CTkLabel(popup, text=f"Proporcao altura / largura — destino \"{destino}\"",
                     font=ctk.CTkFont(size=14, weight="bold"), text_color=COR_ACCENT).pack(pady=(16, 4), padx=16, anchor="w")
        ctk.CTkLabel(popup, text="fh = fw × razao. Usada quando ha 1, 2 ou 3 graficos empilhados\n"
                                   "(principal [+ controle] [+ estimacao]) na Serie Temporal.",
                     font=ctk.CTkFont(size=11), text_color=COR_TEXT_MUTED, justify="left").pack(padx=16, anchor="w")

        tabela = ctk.CTkFrame(popup, fg_color=COR_BG_CARD, corner_radius=12)
        tabela.pack(fill="x", padx=16, pady=16)
        tabela.grid_columnconfigure((1, 2), weight=1)
        ctk.CTkLabel(tabela, text="", width=90).grid(row=0, column=0, padx=(12, 4), pady=(12, 4))
        ctk.CTkLabel(tabela, text="1 coluna", text_color=COR_TEXT_MUTED, font=ctk.CTkFont(size=11)).grid(row=0, column=1, pady=(12, 4))
        ctk.CTkLabel(tabela, text="2 colunas", text_color=COR_TEXT_MUTED, font=ctk.CTkFont(size=11)).grid(row=0, column=2, pady=(12, 4))

        entradas = {}
        for i, n in enumerate((1, 2, 3), start=1):
            ctk.CTkLabel(tabela, text=f"{n} grafico(s)", text_color=COR_TEXT, anchor="w").grid(
                row=i, column=0, sticky="w", padx=(12, 4), pady=6)
            e1 = ctk.CTkEntry(tabela, fg_color=COR_BG, width=80)
            e1.insert(0, str(valores['1'][n]))
            e1.grid(row=i, column=1, padx=4, pady=6)
            e2 = ctk.CTkEntry(tabela, fg_color=COR_BG, width=80)
            e2.insert(0, str(valores['2'][n]))
            e2.grid(row=i, column=2, padx=(4, 12), pady=6)
            entradas[n] = (e1, e2)

        def salvar():
            for n, (e1, e2) in entradas.items():
                try: valores['1'][n] = float(e1.get())
                except ValueError: pass
                try: valores['2'][n] = float(e2.get())
                except ValueError: pass
            popup.destroy()

        ctk.CTkButton(popup, text="Salvar", fg_color=COR_ACCENT, hover_color=COR_ACCENT_HOVER,
                      text_color="#0b120d", font=ctk.CTkFont(weight="bold"), command=salvar).pack(
            fill="x", padx=16, pady=(0, 16))

    def aplicar_destino(self):
        destino = self.seg_destino.get()
        if destino == 'tcc':
            core.CONFIG["fig_width_pt"] = 455.0
            core.CONFIG["fig_width_2col_pt"] = 455.0
            core.CONFIG["font_size"] = 12
            fonte, preamble = "serif", r"\usepackage{amsmath}\usepackage{mathptmx}"
        elif destino == 'github':
            core.CONFIG["fig_width_pt"] = 600.0
            core.CONFIG["fig_width_2col_pt"] = 800.0
            core.CONFIG["font_size"] = 14
            fonte, preamble = "sans-serif", r"\usepackage{amsmath}\usepackage{mathptmx}"
        else:
            core.CONFIG["fig_width_pt"] = 252.0
            core.CONFIG["fig_width_2col_pt"] = 516.0
            core.CONFIG["font_size"] = 10
            fonte, preamble = "serif", r"\usepackage{amsmath}"
        core.configurar_estilo(fonte, preamble)
        core.CONFIG["fh_ratios"] = self.proporcoes[destino]
        core.CONFIG["decimal"] = "," if self.seg_decimal.get().startswith("Virgula") else "."
        if self.modo_rapido.get():
            plt.rcParams["text.usetex"] = False


def main():
    """Abre a interface grafica."""
    app = SapoPlotterApp()
    app.mainloop()
