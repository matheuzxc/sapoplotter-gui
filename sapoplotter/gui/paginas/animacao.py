"""Pagina Animacao: formulario da serie temporal + player e exportacao GIF/MP4."""
from tkinter import filedialog, messagebox
import os

from matplotlib.backends.backend_agg import FigureCanvasAgg
import customtkinter as ctk
import matplotlib.pyplot as plt

from sapoplotter import core
from sapoplotter.gui.paginas.temporal import PaginaTemporal
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD2, COR_BORDA, COR_DANGER, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import parse_float, parse_int
from sapoplotter.gui.widgets.basicos import Cartao


class PaginaAnimacao(PaginaTemporal):
    """Mesmo formulario da Serie Temporal + configuracao de animacao e um player no preview."""

    def __init__(self, master, app):
        super().__init__(master, app, "Animacao",
                          "Serie temporal evoluindo no tempo — previa interativa e exportacao em GIF/MP4.")
        self.animador = None
        self.frame_atual = 0
        self._job = None

        self._card_animacao()
        self._barra_player()
        self.btn_gerar.configure(text="▶  Gerar Previa")
        self.btn_exportar.configure(text="Exportar GIF/MP4", command=self._exportar_animacao)
        self.btn_papel.pack_forget()  # previa no papel e estatica; aqui o preview e o player

    # --- formulario ---
    def _card_animacao(self):
        card = Cartao(self.form, titulo="Animacao")
        card.pack(fill="x", pady=(0, 14), before=self.form.winfo_children()[0])
        c = card.corpo()

        def campo(r, col, label, valor):
            ctk.CTkLabel(c_grade, text=label, text_color=COR_TEXT_MUTED, anchor="w").grid(row=r, column=col, sticky="w", padx=4)
            e = ctk.CTkEntry(c_grade, fg_color=COR_BG, width=80)
            e.insert(0, valor)
            e.grid(row=r + 1, column=col, sticky="ew", padx=4, pady=(0, 8))
            return e

        c_grade = ctk.CTkFrame(c, fg_color="transparent")
        c_grade.grid(row=0, column=0, sticky="ew")
        c_grade.grid_columnconfigure((0, 1), weight=1)
        self.e_velocidade = campo(0, 0, "Velocidade (1 = tempo real)", "1.0")
        self.e_fps = campo(0, 1, "FPS (1–50)", "25")
        self.e_pausa = campo(2, 0, "Pausa no final (s)", "1.5")
        self.e_dpi = campo(2, 1, "DPI da exportacao", "150")

        self.sw_cursor = ctk.BooleanVar(value=True)
        self.sw_tempo = ctk.BooleanVar(value=True)
        self.sw_ponta = ctk.BooleanVar(value=True)
        for r, (txt, var) in enumerate([("Cursor vertical de tempo", self.sw_cursor),
                                        ("Mostrar contador de tempo", self.sw_tempo),
                                        ("Ponto na ponta das curvas", self.sw_ponta)], start=1):
            ctk.CTkSwitch(c, text=txt, variable=var, progress_color=COR_ACCENT,
                          text_color=COR_TEXT).grid(row=r, column=0, sticky="w", pady=(0, 6))

        ctk.CTkLabel(c, text="Formato de exportacao", text_color=COR_TEXT_MUTED, anchor="w").grid(row=4, column=0, sticky="w")
        self.seg_formato = ctk.CTkSegmentedButton(c, values=["GIF", "MP4"], fg_color=COR_BG_CARD2,
                                                   selected_color=COR_ACCENT, selected_hover_color=COR_ACCENT_HOVER,
                                                   unselected_color=COR_BG_CARD2, text_color=COR_TEXT)
        self.seg_formato.set("GIF")
        self.seg_formato.grid(row=5, column=0, sticky="ew", pady=(4, 6))
        ctk.CTkLabel(c, text="Dica: ative \"Modo rapido (sem LaTeX)\" para previas mais fluidas.\n"
                             "MP4 requer o ffmpeg instalado no PATH.",
                     font=ctk.CTkFont(size=10), text_color=COR_TEXT_MUTED, justify="left", anchor="w").grid(
            row=6, column=0, sticky="w")

    def _params_animacao(self):
        return {
            'fps': min(50, max(1, parse_int(self.e_fps, 25))),
            'velocidade': parse_float(self.e_velocidade, 1.0),
            'pausa_final': parse_float(self.e_pausa, 1.5),
            'cursor': self.sw_cursor.get(),
            'mostrar_tempo': self.sw_tempo.get(),
            'ponta': self.sw_ponta.get(),
        }

    # --- player ---
    def _barra_player(self):
        barra = ctk.CTkFrame(self.direita, fg_color="transparent")
        barra.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        barra.grid_columnconfigure(1, weight=1)
        self.btn_play = ctk.CTkButton(barra, text="▶", width=40, fg_color=COR_BG_CARD2, hover_color=COR_BORDA,
                                       text_color=COR_TEXT, command=self._alternar_play, state="disabled")
        self.btn_play.grid(row=0, column=0, padx=(0, 10))
        self.slider = ctk.CTkSlider(barra, from_=0, to=1, button_color=COR_ACCENT,
                                     button_hover_color=COR_ACCENT_HOVER, progress_color=COR_ACCENT,
                                     command=self._ao_arrastar, state="disabled")
        self.slider.set(0)
        self.slider.grid(row=0, column=1, sticky="ew")
        self.lbl_frame = ctk.CTkLabel(barra, text="—", text_color=COR_TEXT_MUTED, width=190, anchor="e")
        self.lbl_frame.grid(row=0, column=2, padx=(10, 0))

    def _mostrar(self, fig):
        self._pausar()
        super()._mostrar(fig)
        try:
            self.animador = core.AnimadorTemporal(fig, **self._params_animacao())
        except Exception as exc:
            self.animador = None
            self.btn_play.configure(state="disabled")
            messagebox.showerror("Erro ao preparar animacao", str(exc))
            return
        n = self.animador.n_frames
        self.slider.configure(from_=0, to=max(1, n - 1), number_of_steps=max(1, n - 1), state="normal")
        self.btn_play.configure(state="normal")
        self.frame_atual = 0
        self._alternar_play()

    def _ir_para(self, i):
        a = self.animador
        self.frame_atual = i
        a.renderizar(i)
        self.canvas.blit(a.fig.bbox)
        self.slider.set(i)
        self.lbl_frame.configure(text=f"frame {i + 1}/{a.n_frames}  ·  {a.duracao:.1f}s @ {a.fps}fps")

    def _passo(self):
        self._ir_para(self.frame_atual)
        if self.frame_atual >= self.animador.n_frames - 1:
            self._pausar()
            return
        self.frame_atual += 1
        self._job = self.after(int(1000 / self.animador.fps), self._passo)

    def _alternar_play(self):
        if self.animador is None:
            return
        if self._job is not None:
            self._pausar()
            return
        if self.frame_atual >= self.animador.n_frames - 1:
            self.frame_atual = 0
        self.btn_play.configure(text="⏸")
        self._passo()

    def _pausar(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        self.btn_play.configure(text="▶")

    def _ao_arrastar(self, valor):
        if self.animador is None:
            return
        self._pausar()
        self._ir_para(int(round(valor)))

    # --- exportacao ---
    def _exportar_animacao(self):
        if self.animador is None:
            return
        ext = ".mp4" if self.seg_formato.get() == "MP4" else ".gif"
        caminho = filedialog.asksaveasfilename(defaultextension=ext, filetypes=[(ext[1:].upper(), f"*{ext}")],
                                                title="Salvar animacao como")
        if not caminho:
            return
        if not caminho.lower().endswith(ext):
            caminho += ext
        self._pausar()
        for b in (self.btn_gerar, self.btn_exportar, self.btn_play):
            b.configure(state="disabled")

        fig = None
        try:
            # figura nova, fora do preview (que estica a figura): sai no tamanho oficial do destino
            self.app.aplicar_destino()
            fig = self.gerar()
            FigureCanvasAgg(fig)
            anim = core.AnimadorTemporal(fig, **self._params_animacao())

            def progresso(i, n):
                if i % 5 == 0 or i == n - 1:
                    self.status.configure(text=f"Renderizando {i + 1}/{n}...", text_color=COR_TEXT_MUTED)
                    self.update_idletasks()

            anim.salvar(caminho, dpi=parse_int(self.e_dpi, 150), progresso=progresso)
            self.status.configure(text=f"Salvo: {os.path.basename(caminho)}", text_color=COR_ACCENT)
        except Exception as exc:
            self.status.configure(text="Erro ao exportar animacao", text_color=COR_DANGER)
            messagebox.showerror("Erro ao exportar animacao", str(exc))
        finally:
            if fig is not None:
                plt.close(fig)
            for b in (self.btn_gerar, self.btn_exportar, self.btn_play):
                b.configure(state="normal")
