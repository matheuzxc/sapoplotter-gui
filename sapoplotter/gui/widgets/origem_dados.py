"""Painel de origem dos dados (CSV pronto x arquivos brutos)."""
from tkinter import messagebox
import os

import customtkinter as ctk

from sapoplotter import core
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG_CARD2, COR_BORDA, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import escolher_arquivo


class PainelOrigemDados(ctk.CTkFrame):
    """Bloco reutilizado por Pareto e Metricas por Posicao: CSV pronto x arquivos brutos."""

    def __init__(self, master, ao_carregar):
        super().__init__(master, fg_color="transparent")
        self.ao_carregar = ao_carregar
        self.df = None
        self.arquivos = []
        self.grid_columnconfigure(0, weight=1)

        self.seg = ctk.CTkSegmentedButton(self, values=["Arquivos brutos", "CSV pronto"],
                                           fg_color=COR_BG_CARD2, selected_color=COR_ACCENT,
                                           selected_hover_color=COR_ACCENT_HOVER, unselected_color=COR_BG_CARD2,
                                           text_color=COR_TEXT, command=self._ao_mudar_modo)
        self.seg.set("Arquivos brutos")
        self.seg.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        linha = ctk.CTkFrame(self, fg_color="transparent")
        linha.grid(row=1, column=0, sticky="ew")
        linha.grid_columnconfigure(0, weight=1)
        self.lbl = ctk.CTkLabel(linha, text="Nenhum arquivo selecionado", text_color=COR_TEXT_MUTED, anchor="w")
        self.lbl.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(linha, text="Selecionar...", width=100, fg_color="transparent", border_width=1,
                      border_color=COR_BORDA, text_color=COR_TEXT, hover_color=COR_BG_CARD2,
                      command=self._selecionar).grid(row=0, column=1, padx=(8, 0))

        self.btn_calcular = ctk.CTkButton(self, text="Calcular metricas", fg_color=COR_ACCENT,
                                           hover_color=COR_ACCENT_HOVER, text_color="#0b120d",
                                           command=self._calcular, state="disabled")
        self.btn_calcular.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        self._ao_mudar_modo()

    def _ao_mudar_modo(self, _valor=None):
        if self.seg.get() == "Arquivos brutos":
            self.btn_calcular.grid()
        else:
            self.btn_calcular.grid_remove()

    def _selecionar(self):
        if self.seg.get() == "CSV pronto":
            caminho = escolher_arquivo()
            if not caminho:
                return
            try:
                df = core.carregar_dados(caminho)
            except Exception as exc:
                messagebox.showerror("Erro ao carregar CSV", str(exc))
                return
            self.df = df
            self.lbl.configure(text=os.path.basename(caminho))
            self.ao_carregar(self.df)
        else:
            caminhos = escolher_arquivo(multiplos=True)
            if not caminhos:
                return
            self.arquivos = list(caminhos)
            self.lbl.configure(text=f"{len(self.arquivos)} arquivo(s) selecionado(s)")
            self.btn_calcular.configure(state="normal")

    def _calcular(self):
        try:
            df = core.calcular_metricas_por_degrau(self.arquivos)
        except Exception as exc:
            messagebox.showerror("Erro ao calcular metricas", str(exc))
            return
        if df is None or df.empty:
            messagebox.showwarning("Sem resultados", "Nenhuma metrica pode ser calculada com os arquivos selecionados.")
            return
        self.df = df
        self.lbl.configure(text=f"{len(self.arquivos)} arquivo(s) — {len(df)} linha(s) calculadas")
        self.ao_carregar(self.df)
