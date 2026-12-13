"""Pagina Calculadora de Metricas por degrau."""
from tkinter import filedialog, messagebox, ttk
import os

import customtkinter as ctk

from sapoplotter import core
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD, COR_BG_CARD2, COR_BORDA, COR_DANGER, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import escolher_arquivo


class PaginaCalculadora(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COR_BG)
        self.app = app
        self.df = None
        self.arquivos = []
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 10))
        ctk.CTkLabel(cab, text="Calculadora de Metricas", font=ctk.CTkFont(size=22, weight="bold"),
                     text_color=COR_TEXT).pack(anchor="w")
        ctk.CTkLabel(cab, text="Calcula J_IAE, J_ISE, J_ITAE, J_Energia e J_TV por degrau, a partir dos ensaios brutos.",
                     font=ctk.CTkFont(size=12), text_color=COR_TEXT_MUTED).pack(anchor="w")

        barra = ctk.CTkFrame(self, fg_color="transparent")
        barra.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 10))
        self.lbl_arquivos = ctk.CTkLabel(barra, text="Nenhum arquivo selecionado", text_color=COR_TEXT_MUTED)
        self.lbl_arquivos.pack(side="left")
        self.btn_calcular = ctk.CTkButton(barra, text="🧮  Calcular", fg_color=COR_ACCENT, hover_color=COR_ACCENT_HOVER,
                                           text_color="#0b120d", font=ctk.CTkFont(weight="bold"),
                                           command=self._calcular, state="disabled")
        self.btn_calcular.pack(side="right", padx=(6, 0))
        ctk.CTkButton(barra, text="Selecionar arquivos...", fg_color="transparent", border_width=1,
                      border_color=COR_BORDA, text_color=COR_TEXT, hover_color=COR_BG_CARD2,
                      command=self._selecionar).pack(side="right")

        self.tabela_frame = ctk.CTkFrame(self, fg_color=COR_BG_CARD, corner_radius=14,
                                          border_width=1, border_color=COR_BORDA)
        self.tabela_frame.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 10))
        self.tabela_frame.grid_rowconfigure(0, weight=1)
        self.tabela_frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self.tabela_frame, text="🐸  Selecione os arquivos dos ensaios e clique em Calcular",
                     text_color=COR_TEXT_MUTED).grid(row=0, column=0, padx=20, pady=20)

        rodape = ctk.CTkFrame(self, fg_color="transparent")
        rodape.grid(row=3, column=0, sticky="ew", padx=24, pady=(0, 20))
        self.status = ctk.CTkLabel(rodape, text="", text_color=COR_TEXT_MUTED)
        self.status.pack(side="left")
        self.btn_exportar = ctk.CTkButton(rodape, text="Exportar CSV", fg_color="transparent", border_width=1,
                                           border_color=COR_BORDA, text_color=COR_TEXT, hover_color=COR_BG_CARD2,
                                           command=self._exportar, state="disabled")
        self.btn_exportar.pack(side="right")

    def _selecionar(self):
        caminhos = escolher_arquivo(multiplos=True)
        if not caminhos:
            return
        self.arquivos = list(caminhos)
        self.lbl_arquivos.configure(text=f"{len(self.arquivos)} arquivo(s) selecionado(s)")
        self.btn_calcular.configure(state="normal")

    def _calcular(self):
        self.status.configure(text="Calculando...", text_color=COR_TEXT_MUTED)
        self.update_idletasks()
        try:
            df = core.calcular_metricas_por_degrau(self.arquivos)
        except Exception as exc:
            self.status.configure(text="", text_color=COR_TEXT_MUTED)
            messagebox.showerror("Erro ao calcular", str(exc))
            return
        if df is None or df.empty:
            self.status.configure(text="Nenhuma metrica calculada.", text_color=COR_DANGER)
            return
        self.df = df
        self._popular_tabela(df)
        self.status.configure(text=f"{len(df)} linha(s) calculada(s).", text_color=COR_ACCENT)
        self.btn_exportar.configure(state="normal")

    def _popular_tabela(self, df):
        for w in self.tabela_frame.winfo_children():
            w.destroy()
        estilo = ttk.Style()
        estilo.theme_use("default")
        estilo.configure("Sapo.Treeview", background=COR_BG_CARD2, fieldbackground=COR_BG_CARD2,
                          foreground=COR_TEXT, rowheight=26, borderwidth=0)
        estilo.configure("Sapo.Treeview.Heading", background=COR_BG_CARD, foreground=COR_ACCENT,
                          font=("Segoe UI", 10, "bold"), borderwidth=0)
        estilo.map("Sapo.Treeview", background=[("selected", COR_ACCENT)], foreground=[("selected", "#0b120d")])

        arvore = ttk.Treeview(self.tabela_frame, style="Sapo.Treeview", columns=list(df.columns), show="headings")
        for col in df.columns:
            arvore.heading(col, text=col)
            arvore.column(col, width=110, anchor="center")
        for _, linha in df.iterrows():
            arvore.insert("", "end", values=list(linha))
        arvore.grid(row=0, column=0, sticky="nsew", padx=(12, 0), pady=12)
        barra_v = ctk.CTkScrollbar(self.tabela_frame, orientation="vertical", command=arvore.yview)
        barra_v.grid(row=0, column=1, sticky="ns", padx=(0, 12), pady=12)
        arvore.configure(yscrollcommand=barra_v.set)

    def _exportar(self):
        if self.df is None:
            return
        caminho = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                                initialfile="metricas_por_degrau.csv", title="Salvar CSV")
        if not caminho:
            return
        self.df.to_csv(caminho, index=False)
        self.status.configure(text=f"Salvo: {os.path.basename(caminho)}", text_color=COR_ACCENT)
