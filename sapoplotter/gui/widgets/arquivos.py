"""Linha de um arquivo de dados: carregar, eixo X, atraso e coluna de tempo."""
import os

import customtkinter as ctk

from sapoplotter import core
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD, COR_BG_CARD2, COR_BORDA, COR_DANGER, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import parece_tempo


class LinhaArquivo(ctk.CTkFrame):
    """Um arquivo de dados da Serie Temporal: nome, [Procurar] [✕], coluna do eixo X e atraso (offset)."""

    def __init__(self, master, fid, pagina):
        super().__init__(master, fg_color=COR_BG_CARD2, corner_radius=10)
        self.fid = fid
        self.pagina = pagina
        self.df = None
        self.x = None
        self.caminho = None
        self.grid_columnconfigure(0, weight=1)

        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.grid(row=0, column=0, padx=8, pady=(8, 4), sticky="ew")
        topo.grid_columnconfigure(0, weight=1)
        self.lbl = ctk.CTkLabel(topo, text="", text_color=COR_TEXT, anchor="w")
        self.lbl.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(topo, text="Procurar...", width=84, fg_color="transparent", border_width=1,
                      border_color=COR_BORDA, text_color=COR_TEXT, hover_color=COR_BG_CARD,
                      command=lambda: pagina._carregar_arquivo(self)).grid(row=0, column=1, padx=(8, 0))
        ctk.CTkButton(topo, text="✕", width=28, fg_color="transparent", hover_color=COR_DANGER,
                      text_color=COR_TEXT_MUTED, command=lambda: pagina._remover_arquivo(self)).grid(
            row=0, column=2, padx=(6, 0))

        eixo = ctk.CTkFrame(self, fg_color="transparent")
        eixo.grid(row=1, column=0, padx=8, pady=(0, 8), sticky="ew")
        eixo.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(eixo, text="Eixo X", text_color=COR_TEXT_MUTED, font=ctk.CTkFont(size=11)).grid(
            row=0, column=0, padx=(0, 4))
        # readonly: so escolhe da lista (texto digitado no combo nao dispara o command e seria ignorado)
        self.cb_x = ctk.CTkComboBox(eixo, values=["—"], fg_color=COR_BG, button_color=COR_BORDA,
                                     button_hover_color=COR_ACCENT, command=self._x_mudou, state="readonly")
        self.cb_x.grid(row=0, column=1, sticky="ew")
        ctk.CTkLabel(eixo, text="Atraso (s)", text_color=COR_TEXT_MUTED, font=ctk.CTkFont(size=11)).grid(
            row=0, column=2, padx=(8, 4))
        self.e_offset = ctk.CTkEntry(eixo, width=52, fg_color=COR_BG)
        self.e_offset.insert(0, "0.0")
        self.e_offset.grid(row=0, column=3)

        # coluna de tempo: so ela recebe conversao ms->s e "zerar t inicial"; label padrao "t / s"
        self.sw_tempo = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(self, text="X e tempo  (ms→s e zerar t inicial)", variable=self.sw_tempo,
                        checkbox_width=18, checkbox_height=18, fg_color=COR_ACCENT, hover_color=COR_ACCENT_HOVER,
                        text_color=COR_TEXT_MUTED, font=ctk.CTkFont(size=11),
                        command=lambda: pagina._eixo_x_mudou(self)).grid(row=2, column=0, padx=8, pady=(0, 8), sticky="w")
        eixo.grid_configure(pady=(0, 4))

    def carregar(self, caminho):
        self.df = core.carregar_dados(caminho)  # pode levantar excecao (tratada pela pagina)
        self.caminho = caminho
        self.x = self.df.columns[0]  # padrao: 1a coluna (tempo)
        self.cb_x.configure(values=list(self.df.columns))
        self.cb_x.set(self.x)
        self.sw_tempo.set(parece_tempo(self.x))

    def x_padrao(self):
        """True se o eixo X e tempo (checkbox): so nesse caso converte ms->s e zera t inicial."""
        return self.df is not None and self.sw_tempo.get()

    def sincronizar_x(self):
        """Garante que self.x reflete o que esta no combo (chamado antes de gerar)."""
        col = self.cb_x.get()
        if self.df is not None and col in self.df.columns and col != self.x:
            self.x = col
            self.sw_tempo.set(parece_tempo(col))

    def _x_mudou(self, col):
        if self.df is not None and col in self.df.columns:
            self.x = col
            self.sw_tempo.set(parece_tempo(col))
            self.pagina._eixo_x_mudou(self)

    def renomear(self, nome):
        arq = os.path.basename(self.caminho) if self.caminho else "nenhum"
        self.lbl.configure(text=f"{nome}:  {arq}", text_color=COR_TEXT if self.caminho else COR_TEXT_MUTED)
