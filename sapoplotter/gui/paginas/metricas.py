"""Pagina Metricas por Posicao (altura)."""
import customtkinter as ctk

from sapoplotter import core
from sapoplotter.gui.constantes import METRICAS_COLUNAS_PADRAO, SENTINEL_NENHUM
from sapoplotter.gui.paginas.base import PaginaBase
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD2, COR_BORDA, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import envolver_math, parse_float, parse_int, texto_seguro_latex, valor_opcional
from sapoplotter.gui.widgets.basicos import Cartao, SeletorLabel
from sapoplotter.gui.widgets.estilo_linha import LinhaEstiloMetrica, criar_cabecalho_linhas_metrica
from sapoplotter.gui.widgets.origem_dados import PainelOrigemDados


class PaginaMetricasPosicao(PaginaBase):
    def __init__(self, master, app):
        super().__init__(master, app, "Metricas por Posicao",
                          "Plota uma ou mais metricas em funcao da posicao (altura) do degrau. "
                          "Permite comparar uma segunda fonte (ex: outro controlador) sobreposta.")
        self.df = None
        self.df2 = None
        self.linhas = {}
        self.linhas2 = {}
        self.checks = {}

        c = self.cartao("Dados de Origem — Fonte A")
        self.origem = PainelOrigemDados(c, self._quando_dados_prontos)
        self.origem.grid(row=0, column=0, sticky="ew")

        c = self.cartao("Comparar com Fonte B (opcional)")
        self.origem2 = PainelOrigemDados(c, self._quando_dados_prontos2)
        self.origem2.grid(row=0, column=0, sticky="ew")

        c = self.cartao("Eixo de Posicao e Filtro")
        ctk.CTkLabel(c, text="Coluna de Posicao (altura/alvo)", text_color=COR_TEXT_MUTED, anchor="w").grid(row=0, column=0, sticky="w")
        self.cb_cx = ctk.CTkComboBox(c, values=METRICAS_COLUNAS_PADRAO, fg_color=COR_BG, button_color=COR_BORDA,
                                      button_hover_color=COR_ACCENT, command=lambda v: self._popular_metricas())
        self.cb_cx.set("Alvo (m)"); self.cb_cx.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        self.sw_inverter = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(c, text="Inverter eixos (posicao no eixo Y, metrica no eixo X)", variable=self.sw_inverter,
                      progress_color=COR_ACCENT, text_color=COR_TEXT, font=ctk.CTkFont(size=12)).grid(
            row=2, column=0, sticky="w", pady=(0, 8))

        ctk.CTkLabel(c, text="Filtrar por coluna (opcional, aplicado nas duas fontes)", text_color=COR_TEXT_MUTED, anchor="w").grid(row=3, column=0, sticky="w")
        self.cb_filtro = ctk.CTkComboBox(c, values=[SENTINEL_NENHUM] + METRICAS_COLUNAS_PADRAO, fg_color=COR_BG,
                                          button_color=COR_BORDA, button_hover_color=COR_ACCENT)
        self.cb_filtro.set(SENTINEL_NENHUM); self.cb_filtro.grid(row=4, column=0, sticky="ew", pady=(0, 8))
        ctk.CTkLabel(c, text="Valor do filtro", text_color=COR_TEXT_MUTED, anchor="w").grid(row=5, column=0, sticky="w")
        self.e_filtro_valor = ctk.CTkEntry(c, fg_color=COR_BG)
        self.e_filtro_valor.grid(row=6, column=0, sticky="ew")

        c = self.cartao("Metricas a Plotar")
        linha_botoes = ctk.CTkFrame(c, fg_color="transparent")
        linha_botoes.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        ctk.CTkButton(linha_botoes, text="Todas", width=70, fg_color=COR_BG_CARD2, hover_color=COR_BORDA,
                      command=lambda: self._marcar_todas(True)).pack(side="left")
        ctk.CTkButton(linha_botoes, text="Nenhuma", width=70, fg_color=COR_BG_CARD2, hover_color=COR_BORDA,
                      command=lambda: self._marcar_todas(False)).pack(side="left", padx=6)
        self.checks_container = ctk.CTkFrame(c, fg_color="transparent")
        self.checks_container.grid(row=1, column=0, sticky="ew")

        self.cartao_estilo_a = Cartao(self.form, titulo="Estilo — Fonte A")
        self.cartao_estilo_a.pack(fill="x", pady=(0, 14))
        corpo_a = self.cartao_estilo_a.corpo()
        criar_cabecalho_linhas_metrica(corpo_a).pack(fill="x", pady=(0, 4))
        self.linhas_container = ctk.CTkFrame(corpo_a, fg_color="transparent")
        self.linhas_container.pack(fill="x")

        self.cartao_estilo_b = Cartao(self.form, titulo="Estilo — Fonte B (comparacao)")
        self.cartao_estilo_b.pack(fill="x", pady=(0, 14))
        corpo_b = self.cartao_estilo_b.corpo()
        criar_cabecalho_linhas_metrica(corpo_b).pack(fill="x", pady=(0, 4))
        self.linhas2_container = ctk.CTkFrame(corpo_b, fg_color="transparent")
        self.linhas2_container.pack(fill="x")

        c = self.cartao("Textos")
        ctk.CTkLabel(c, text="Titulo", text_color=COR_TEXT_MUTED, anchor="w").grid(row=0, column=0, sticky="w")
        self.e_titulo = ctk.CTkEntry(c, fg_color=COR_BG, placeholder_text="(vazio = oculto)")
        self.e_titulo.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self.lbl_posicao = SeletorLabel(c, "Label da Posicao", texto_seguro_latex("Alvo (m)"))
        self.lbl_posicao.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        self.lbl_metrica = SeletorLabel(c, "Label da Metrica")
        self.lbl_metrica.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        ctk.CTkLabel(c, text="Casas decimais (na metrica)", text_color=COR_TEXT_MUTED, anchor="w").grid(row=4, column=0, sticky="w")
        self.e_decimais = ctk.CTkEntry(c, fg_color=COR_BG)
        self.e_decimais.insert(0, "3")
        self.e_decimais.grid(row=5, column=0, sticky="ew")

        self._atualizar_linhas_estilo()

    def _quando_dados_prontos(self, df):
        self.df = df
        cols = list(df.columns)
        self.cb_cx.configure(values=cols)
        self.cb_cx.set("Alvo (m)" if "Alvo (m)" in cols else cols[0])
        self.cb_filtro.configure(values=[SENTINEL_NENHUM] + cols)
        self.cb_filtro.set(SENTINEL_NENHUM)
        self.lbl_posicao.set(texto_seguro_latex(self.cb_cx.get()))
        self._popular_metricas()

    def _quando_dados_prontos2(self, df2):
        self.df2 = df2
        self._popular_metricas()

    def _popular_metricas(self):
        for w in self.checks_container.winfo_children():
            w.destroy()
        self.checks = {}
        if self.df is None:
            self._atualizar_linhas_estilo()
            return
        cx = self.cb_cx.get()
        cols = [c for c in self.df.columns if c != cx]
        if self.df2 is not None:
            cols_b = set(self.df2.columns)
            cols = [c for c in cols if c in cols_b]
        for col in cols:
            var = ctk.BooleanVar(value=True)
            ctk.CTkCheckBox(self.checks_container, text=col, variable=var, command=self._atualizar_linhas_estilo,
                            fg_color=COR_ACCENT, hover_color=COR_ACCENT_HOVER, text_color=COR_TEXT).pack(anchor="w", pady=2)
            self.checks[col] = var
        self._atualizar_linhas_estilo()

    def _marcar_todas(self, valor):
        for var in self.checks.values():
            var.set(valor)
        self._atualizar_linhas_estilo()

    def _atualizar_linhas_estilo(self):
        for w in self.linhas_container.winfo_children():
            w.destroy()
        for w in self.linhas2_container.winfo_children():
            w.destroy()
        self.linhas = {}
        self.linhas2 = {}
        selecionadas = [c for c, var in self.checks.items() if var.get()]
        if not selecionadas:
            ctk.CTkLabel(self.linhas_container, text="Nenhuma metrica selecionada.",
                         text_color=COR_TEXT_MUTED).pack(anchor="w", pady=6)
            ctk.CTkLabel(self.linhas2_container, text="Nenhuma metrica selecionada.",
                         text_color=COR_TEXT_MUTED).pack(anchor="w", pady=6)
            return

        comparar = self.df2 is not None
        for i, col in enumerate(selecionadas):
            cor_padrao = core.CORES_PRESET[str((i % 14) + 1)][1]
            sufixo_a = " (A)" if comparar else ""
            linha = LinhaEstiloMetrica(self.linhas_container, col, cor_padrao, estilo_padrao="o-",
                                        label_padrao=texto_seguro_latex(col + sufixo_a))
            linha.pack(fill="x", pady=4)
            self.linhas[col] = linha

        if comparar:
            for i, col in enumerate(selecionadas):
                cor_padrao = core.CORES_PRESET[str((i % 14) + 1)][1]
                linha2 = LinhaEstiloMetrica(self.linhas2_container, col, cor_padrao, estilo_padrao="s--",
                                             label_padrao=texto_seguro_latex(col + " (B)"))
                linha2.pack(fill="x", pady=4)
                self.linhas2[col] = linha2
        else:
            ctk.CTkLabel(self.linhas2_container, text="Carregue uma Fonte B acima para habilitar a comparacao.",
                         text_color=COR_TEXT_MUTED, wraplength=300, justify="left").pack(anchor="w", pady=6)

    def _filtrar(self, df, filtro_col):
        if not filtro_col or df is None or filtro_col not in df.columns:
            return df
        val = self.e_filtro_valor.get().strip()
        try:
            val_conv = float(val) if df[filtro_col].dtype != object else val
            return df[df[filtro_col] == val_conv]
        except Exception:
            return df

    def gerar(self):
        if self.df is None:
            raise ValueError("Carregue os dados da Fonte A primeiro (CSV ou arquivos brutos).")
        df = self.df
        cx = self.cb_cx.get()
        if cx not in df.columns:
            raise ValueError("Selecione a coluna do eixo X.")

        df2_ativo = self.df2 is not None
        if df2_ativo and cx not in self.df2.columns:
            raise ValueError(f"A coluna '{cx}' nao existe na Fonte B.")

        filtro_col = valor_opcional(self.cb_filtro)
        df = self._filtrar(df, filtro_col)
        df2 = self._filtrar(self.df2, filtro_col) if df2_ativo else None

        if df.empty:
            raise ValueError("Nenhum dado encontrado com os filtros aplicados (Fonte A).")
        if df2_ativo and df2.empty:
            raise ValueError("Nenhum dado encontrado com os filtros aplicados (Fonte B).")

        if not self.linhas:
            raise ValueError("Selecione ao menos uma metrica para plotar.")

        def _montar_series(linhas_dict):
            serie = []
            for col, linha in linhas_dict.items():
                serie.append({
                    'col': col,
                    'cor': linha.cor.get(),
                    'estilo': linha.estilo.get(),
                    'vazado': linha.estilo.vazado(),
                    'ms': parse_float(linha.ms, 4.0),
                    'n_marcadores': parse_int(linha.marcadores, 0),
                    'label': linha.label.get(),
                })
            return serie

        series = _montar_series(self.linhas)
        series2 = _montar_series(self.linhas2) if df2_ativo else None

        inverter = self.sw_inverter.get()
        label_posicao = envolver_math(self.lbl_posicao.get())
        label_metrica = envolver_math(self.lbl_metrica.get())
        labels = {
            'titulo': self.e_titulo.get().strip(),
            'lx': label_metrica if inverter else label_posicao,
            'ly': label_posicao if inverter else label_metrica,
        }
        core.CONFIG["n_decimais"] = parse_int(self.e_decimais, 3)

        return core.criar_plot_metricas_posicao(df, cx, series, labels,
                                               df2=df2 if df2_ativo else None, cx2=cx, series2=series2,
                                               inverter_eixos=inverter)
