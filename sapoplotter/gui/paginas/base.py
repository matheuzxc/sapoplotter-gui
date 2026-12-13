"""Pagina base: formulario + preview (normal, escala real, previa no papel) + exportar."""
from tkinter import filedialog, messagebox
import os
import tkinter as tk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import customtkinter as ctk
import matplotlib.pyplot as plt

from sapoplotter import core
from sapoplotter.core import papel
from sapoplotter.gui.constantes import LARGURAS_POR_DESTINO
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD, COR_BG_CARD2, COR_BORDA, COR_DANGER, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.widgets.basicos import Cartao


class PaginaBase(ctk.CTkFrame):
    def __init__(self, master, app, titulo, descricao):
        super().__init__(master, fg_color=COR_BG)
        self.app = app
        self.fig_atual = None
        self.canvas = None
        self.tamanho_original = None  # (largura, altura) em polegadas calculado pelo motor, antes do preview esticar a figura

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(20, 10))
        cab.grid_columnconfigure(0, weight=1)

        textos = ctk.CTkFrame(cab, fg_color="transparent")
        textos.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(textos, text=titulo, font=ctk.CTkFont(size=22, weight="bold"), text_color=COR_TEXT).pack(anchor="w")
        ctk.CTkLabel(textos, text=descricao, font=ctk.CTkFont(size=12), text_color=COR_TEXT_MUTED).pack(anchor="w")

        self.chip_destino = ctk.CTkLabel(cab, text="", fg_color=COR_BG_CARD2, corner_radius=8,
                                          text_color=COR_TEXT_MUTED, font=ctk.CTkFont(size=11, weight="bold"))
        self.chip_destino.grid(row=0, column=1, sticky="e", padx=(10, 0), ipadx=10, ipady=4)

        self.form = ctk.CTkScrollableFrame(self, fg_color="transparent", width=380)
        self.form.grid(row=1, column=0, sticky="nsw", padx=(24, 12), pady=(0, 20))
        self.form.grid_columnconfigure(0, weight=1)

        self.direita = direita = ctk.CTkFrame(self, fg_color="transparent")
        direita.grid(row=1, column=1, sticky="nsew", padx=(12, 24), pady=(0, 20))
        direita.grid_rowconfigure(1, weight=1)
        direita.grid_columnconfigure(0, weight=1)

        barra = ctk.CTkFrame(direita, fg_color="transparent")
        barra.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.btn_gerar = ctk.CTkButton(barra, text="▶  Gerar Grafico", fg_color=COR_ACCENT,
                                        hover_color=COR_ACCENT_HOVER, text_color="#0b120d",
                                        font=ctk.CTkFont(weight="bold"), command=self._gerar_seguro)
        self.btn_gerar.pack(side="left")
        self.btn_exportar = ctk.CTkButton(barra, text="Exportar PDF/SVG", fg_color="transparent", border_width=1,
                                           border_color=COR_BORDA, text_color=COR_TEXT, hover_color=COR_BG_CARD2,
                                           command=self._exportar, state="disabled")
        self.btn_exportar.pack(side="left", padx=8)
        # so visualizacao: mostra a figura no tamanho oficial do destino (como sera salva) em vez de esticar
        self.escala_real = False
        self.btn_escala = ctk.CTkButton(barra, text="⤢  Escala real", width=120, fg_color="transparent",
                                         border_width=1, border_color=COR_BORDA, text_color=COR_TEXT,
                                         hover_color=COR_BG_CARD2, command=self._alternar_escala_real)
        self.btn_escala.pack(side="left")
        # so visualizacao: a figura no tamanho real dentro de uma pagina simulada (lorem ipsum) do destino
        self.modo_papel = False
        self.canvas_papel = None
        self.btn_papel = ctk.CTkButton(barra, text="📄  Previa no papel", width=140, fg_color="transparent",
                                        border_width=1, border_color=COR_BORDA, text_color=COR_TEXT,
                                        hover_color=COR_BG_CARD2, command=self._alternar_papel)
        self.btn_papel.pack(side="left", padx=(8, 0))
        self.status = ctk.CTkLabel(barra, text="", text_color=COR_TEXT_MUTED)
        self.status.pack(side="left", padx=8)

        self.preview = ctk.CTkFrame(direita, fg_color=COR_BG_CARD, corner_radius=14,
                                     border_width=1, border_color=COR_BORDA)
        self.preview.grid(row=1, column=0, sticky="nsew")
        ctk.CTkLabel(self.preview, text="🐸  O grafico aparecera aqui", text_color=COR_TEXT_MUTED,
                     font=ctk.CTkFont(size=14)).pack(expand=True)

        self.atualizar_chip_destino()

    def cartao(self, titulo):
        c = Cartao(self.form, titulo=titulo)
        c.pack(fill="x", pady=(0, 14))
        return c.corpo()

    def atualizar_chip_destino(self):
        destino = self.app.seg_destino.get()
        largura_pt = LARGURAS_POR_DESTINO.get(destino, 252.0)
        self.chip_destino.configure(text=f"Destino: {destino}  ·  {largura_pt:.0f}pt")

    def _gerar_seguro(self):
        self.status.configure(text="Gerando...", text_color=COR_TEXT_MUTED)
        self.update_idletasks()
        try:
            self.app.aplicar_destino()
            self.atualizar_chip_destino()
            fig = self.gerar()
        except Exception as exc:
            self.status.configure(text="Erro ao gerar grafico", text_color=COR_DANGER)
            messagebox.showerror("Erro ao gerar grafico", str(exc))
            return
        self._mostrar(fig)
        self.status.configure(text="Grafico gerado.", text_color=COR_ACCENT)
        self.btn_exportar.configure(state="normal")

    def _mostrar(self, fig):
        for w in self.preview.winfo_children():
            w.destroy()
        if self.fig_atual is not None and self.fig_atual is not fig:
            plt.close(self.fig_atual)
        self.fig_atual = fig
        # captura o tamanho "oficial" (calculado pelo motor: 252/455/600pt etc) antes do
        # FigureCanvasTkAgg comecar a esticar a figura pra preencher o painel de preview.
        self.tamanho_original = tuple(fig.get_size_inches())
        self.canvas_papel = None  # a pagina simulada e refeita para a figura nova

        # area rolavel que hospeda o canvas da figura: no modo normal o canvas ocupa a area toda;
        # na escala real ele fica no tamanho oficial (centralizado, com barras se nao couber)
        self.preview.grid_rowconfigure(0, weight=1)
        self.preview.grid_columnconfigure(0, weight=1)
        self.area = tk.Canvas(self.preview, bg=COR_BG_CARD, highlightthickness=0, bd=0)
        self.area.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        self.sb_x = ctk.CTkScrollbar(self.preview, orientation="horizontal", command=self.area.xview)
        self.sb_y = ctk.CTkScrollbar(self.preview, orientation="vertical", command=self.area.yview)
        self.area.configure(xscrollcommand=self.sb_x.set, yscrollcommand=self.sb_y.set)

        self.canvas = FigureCanvasTkAgg(fig, master=self.area)
        self._janela_fig = self.area.create_window(0, 0, window=self.canvas.get_tk_widget(), anchor="nw")
        self.area.bind("<Configure>", lambda _e: self._aplicar_escala())
        self.canvas.draw()
        self._aplicar_escala()

    def _estilo_toggle(self, botao, ligado, texto):
        botao.configure(text=texto + ("  ✓" if ligado else ""),
                        fg_color=COR_ACCENT if ligado else "transparent",
                        text_color="#0b120d" if ligado else COR_TEXT,
                        hover_color=COR_ACCENT_HOVER if ligado else COR_BG_CARD2)

    def _alternar_escala_real(self):
        self.escala_real = not self.escala_real
        if self.escala_real:
            self.modo_papel = False  # os dois modos sao exclusivos
        self._estilo_toggle(self.btn_escala, self.escala_real, "⤢  Escala real")
        self._estilo_toggle(self.btn_papel, self.modo_papel, "📄  Previa no papel")
        self._aplicar_escala()

    def _alternar_papel(self):
        self.modo_papel = not self.modo_papel
        if self.modo_papel:
            self.escala_real = False
        self._estilo_toggle(self.btn_escala, self.escala_real, "⤢  Escala real")
        self._estilo_toggle(self.btn_papel, self.modo_papel, "📄  Previa no papel")
        self._aplicar_escala()

    def _montar_papel(self):
        """Pagina simulada do destino atual com a figura no tamanho oficial (canvas proprio, na area rolavel)."""
        destino = self.app.seg_destino.get()
        img = papel.renderizar_figura(self.fig_atual, self.tamanho_original, dpi=300)
        # mesmo dpi "base" da figura do preview: o canvas Tk aplica a mesma escala de tela (como na Escala real)
        dpi_base = getattr(self.fig_atual, '_original_dpi', self.fig_atual.dpi)
        pagina = papel.montar_pagina(img, self.tamanho_original, destino, dpi=dpi_base)
        if self.canvas_papel is not None:
            self.area.delete(self._janela_papel)
            self.canvas_papel.get_tk_widget().destroy()
        self.canvas_papel = FigureCanvasTkAgg(pagina, master=self.area)
        self._janela_papel = self.area.create_window(0, 0, window=self.canvas_papel.get_tk_widget(), anchor="nw")
        self.canvas_papel.draw()

    def _aplicar_escala(self):
        """Escala real: canvas com o tamanho oficial da figura (centralizado, sem esticar).
        Desligado: canvas preenche o painel de preview (comportamento padrao). So afeta a tela."""
        if self.canvas is None:
            return
        area_l, area_a = self.area.winfo_width(), self.area.winfo_height()
        if area_l <= 1 or area_a <= 1:
            return  # area ainda nao foi desenhada; o <Configure> chama de novo
        if self.modo_papel and self.tamanho_original:
            if self.canvas_papel is None:
                self._montar_papel()
            self.area.itemconfigure(self._janela_fig, state="hidden")
            self.area.itemconfigure(self._janela_papel, state="normal")
            larg, alt = self.canvas_papel.get_width_height(physical=True)
            self.area.coords(self._janela_papel, max(0, (area_l - larg) // 2), 0 if alt > area_a else (area_a - alt) // 2)
            self.area.itemconfigure(self._janela_papel, width=larg, height=alt)
            self.area.configure(scrollregion=(0, 0, max(area_l, larg), max(area_a, alt)))
            precisa_x, precisa_y = larg > area_l, alt > area_a
            self._barras(precisa_x, precisa_y)
            return
        self.area.itemconfigure(self._janela_fig, state="normal")
        if self.canvas_papel is not None:
            self.area.itemconfigure(self._janela_papel, state="hidden")
        if self.escala_real and self.tamanho_original:
            self.fig_atual.set_size_inches(*self.tamanho_original)
            # pixels fisicos da tela = polegadas x dpi da figura (o canvas Tk converte de volta igual)
            larg, alt = self.canvas.get_width_height(physical=True)
            self.area.coords(self._janela_fig, max(0, (area_l - larg) // 2), max(0, (area_a - alt) // 2))
            self.area.itemconfigure(self._janela_fig, width=larg, height=alt)
            self.area.configure(scrollregion=(0, 0, max(area_l, larg), max(area_a, alt)))
            precisa_x, precisa_y = larg > area_l, alt > area_a
        else:
            self.area.coords(self._janela_fig, 0, 0)
            self.area.itemconfigure(self._janela_fig, width=area_l, height=area_a)
            self.area.configure(scrollregion=(0, 0, area_l, area_a))
            precisa_x = precisa_y = False
        self._barras(precisa_x, precisa_y)
        self.canvas.draw_idle()

    def _barras(self, precisa_x, precisa_y):
        if precisa_x:
            self.sb_x.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))
        else:
            self.sb_x.grid_remove(); self.area.xview_moveto(0)
        if precisa_y:
            self.sb_y.grid(row=0, column=1, sticky="ns", padx=(0, 8), pady=12)
        else:
            self.sb_y.grid_remove(); self.area.yview_moveto(0)

    def _exportar(self):
        if self.fig_atual is None:
            return
        caminho = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")],
                                                title="Salvar grafico como")
        if not caminho:
            return
        nome_base = os.path.splitext(caminho)[0]

        # o preview (fill="both", expand=True) reescreve fig.set_size_inches() a cada resize
        # do painel -- restaura o tamanho oficial so para o savefig, depois devolve pro preview.
        tamanho_preview = tuple(self.fig_atual.get_size_inches())
        if self.tamanho_original:
            self.fig_atual.set_size_inches(*self.tamanho_original)
        try:
            sucesso = core.exportar_figura(self.fig_atual, nome_base)
        finally:
            self.fig_atual.set_size_inches(*tamanho_preview)
            if self.canvas is not None:
                self.canvas.draw_idle()

        if sucesso:
            self.status.configure(text=f"Salvo: {os.path.basename(nome_base)}.pdf/.svg", text_color=COR_ACCENT)

    def gerar(self):
        raise NotImplementedError
