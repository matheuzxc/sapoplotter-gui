"""Motor de animacao: revela as curvas de uma figura ao longo do eixo X (GIF/MP4)."""
import os

import matplotlib.pyplot as plt
import numpy as np

from sapoplotter.core.config import CONFIG
from sapoplotter.core.formatacao import trocar_separador


class AnimadorTemporal:
    """Anima uma figura ja montada (ex: por criar_plot_temporal): cada linha e revelada
    progressivamente ao longo do eixo X, mantendo os limites/estilos da figura completa.

    velocidade = segundos de dados por segundo de animacao (1.0 = tempo real).
    """

    def __init__(self, fig, fps=30, velocidade=1.0, pausa_final=1.0,
                 cursor=True, mostrar_tempo=True, ponta=True, max_frames=3000):
        self.fig = fig
        self.fps = max(1, int(fps))
        self.linhas, self.anotacoes, self.cursores, self.pontas = [], [], [], []

        # coleta tudo ANTES de adicionar os artistas auxiliares (cursor/ponta tambem sao linhas)
        for ax in fig.axes:
            for linha in ax.get_lines():
                if linha.get_gid() == 'estabilizacao':
                    continue  # linha de regime fica estatica (aparece desde o inicio)
                x = np.asarray(linha.get_xdata(), dtype=float)
                y = np.asarray(linha.get_ydata(), dtype=float)
                self.linhas.append((linha, x, y))
            for txt in ax.texts:
                if hasattr(txt, 'xy') and txt.get_gid() != 'estabilizacao':  # labels flutuantes (annotate) aparecem quando a curva chega nelas
                    self.anotacoes.append((txt, float(txt.xy[0])))

        if ponta:
            for linha, x, _y in self.linhas:
                # zorder=1 e a referencia em criar_plot_temporal: sem ponto na ponta
                if linha.get_zorder() >= 2 and len(x):
                    p, = linha.axes.plot([], [], 'o', color=linha.get_color(), markersize=3.5, zorder=3)
                    self.pontas.append((p, linha))

        ax_principal = fig.axes[0]
        self.t_ini, self.t_fim = ax_principal.get_xlim()
        if cursor:
            for ax in fig.axes:
                self.cursores.append(ax.axvline(self.t_ini, color='#888888', linewidth=0.8, alpha=0.6, zorder=0))
        self.txt_tempo = None
        if mostrar_tempo:
            # usetex=False: o texto muda a cada frame e o LaTeX recompilaria um .tex por frame
            self.txt_tempo = ax_principal.text(0.99, 0.97, "", transform=ax_principal.transAxes,
                                               ha='right', va='top', fontsize=CONFIG["font_size"] * 0.85,
                                               color='#444444', usetex=False,
                                               math_fontfamily='stix' if 'serif' in plt.rcParams['font.family'] else 'dejavusans')

        dur_dados = self.t_fim - self.t_ini
        velocidade = velocidade if velocidade and velocidade > 0 else 1.0
        n_anim = int(np.ceil(dur_dados / velocidade * self.fps)) + 1
        if n_anim > max_frames:
            raise ValueError(f"A animacao teria {n_anim} frames (limite {max_frames}). "
                             "Aumente a velocidade ou reduza o FPS.")
        self.tempos = np.linspace(self.t_ini, self.t_fim, max(2, n_anim))
        self.n_frames = len(self.tempos) + int(round(max(0.0, pausa_final) * self.fps))
        self.duracao = self.n_frames / self.fps

        # blitting: eixos/ticks/textos estaticos sao renderizados uma vez (fundo) e so os
        # artistas animados sao redesenhados por frame. O fundo e recapturado a cada draw
        # completo do canvas (ex: resize do preview).
        self.animados = ([c for c in self.cursores] + [l for l, _x, _y in self.linhas]
                         + [p for p, _l in self.pontas] + [t for t, _x in self.anotacoes]
                         + ([self.txt_tempo] if self.txt_tempo is not None else []))
        for a in self.animados:
            a.set_animated(True)
        self._fundo = None
        self._cid = None
        self.conectar_canvas()

    def conectar_canvas(self):
        """(Re)liga o callback de fundo ao canvas atual da figura (chamar apos trocar o canvas)."""
        if self._cid is not None:
            self.fig.canvas.mpl_disconnect(self._cid)
        self._fundo = None
        self._cid = self.fig.canvas.mpl_connect('draw_event', self._ao_desenhar_canvas)

    def _ao_desenhar_canvas(self, _evento):
        self._fundo = self.fig.canvas.copy_from_bbox(self.fig.bbox)
        self._desenhar_animados()

    def _desenhar_animados(self):
        for a in self.animados:
            self.fig.draw_artist(a)

    def desenhar_frame(self, i):
        """Atualiza o estado dos artistas para o frame i (nao renderiza)."""
        t = self.tempos[min(int(i), len(self.tempos) - 1)]
        for linha, x, y in self.linhas:
            idx = np.searchsorted(x, t, side='right')
            linha.set_data(x[:idx], y[:idx])
        for p, linha in self.pontas:
            xd, yd = linha.get_xdata(), linha.get_ydata()
            p.set_data(xd[-1:], yd[-1:])
        for txt, x_anc in self.anotacoes:
            txt.set_visible(t >= x_anc)
        for c in self.cursores:
            c.set_xdata([t, t])
        if self.txt_tempo is not None:
            self.txt_tempo.set_text(trocar_separador(fr"$t = {t - self.t_ini:.2f}\,\mathrm{{s}}$"))

    def renderizar(self, i):
        """Atualiza e renderiza o frame i no buffer do canvas (sem blit para a tela)."""
        self.desenhar_frame(i)
        if self._fundo is None:
            self.fig.canvas.draw()  # dispara _ao_desenhar_canvas (fundo + animados)
        else:
            self.fig.canvas.restore_region(self._fundo)
            self._desenhar_animados()

    def salvar(self, caminho, dpi=150, progresso=None):
        """Exporta como .gif (Pillow) ou .mp4 (ffmpeg). Requer a figura num canvas Agg
        (ex: FigureCanvasAgg(fig)). progresso(i, n) e chamado a cada frame."""
        import shutil, subprocess
        from PIL import Image

        self.fig.set_dpi(dpi)
        self._fundo = None

        def frame_rgba(i):
            self.renderizar(i)
            return np.asarray(self.fig.canvas.buffer_rgba())

        ext = os.path.splitext(caminho)[1].lower()
        if ext == '.mp4':
            ffmpeg = shutil.which(plt.rcParams['animation.ffmpeg_path']) or shutil.which('ffmpeg')
            if not ffmpeg:
                raise RuntimeError("Exportar MP4 requer o ffmpeg instalado e no PATH. Use GIF ou instale o ffmpeg.")
            alt, larg = frame_rgba(0).shape[:2]
            cmd = [ffmpeg, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba',
                   '-s', f'{larg}x{alt}', '-r', str(self.fps), '-i', '-',
                   '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-vcodec', 'libx264', '-pix_fmt', 'yuv420p', caminho]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                for i in range(self.n_frames):
                    proc.stdin.write(frame_rgba(i).tobytes())
                    if progresso: progresso(i, self.n_frames)
            finally:
                proc.stdin.close()
                erro = proc.stderr.read().decode(errors='replace')
                proc.wait()
            if proc.returncode != 0:
                raise RuntimeError(f"ffmpeg falhou:\n{erro}")
        else:
            # paleta unica tirada do ultimo frame (contem todas as cores): evita "piscar" entre frames
            paleta = Image.fromarray(frame_rgba(self.n_frames - 1)[..., :3]).quantize(colors=256)
            frames = []
            for i in range(self.n_frames):
                frames.append(Image.fromarray(frame_rgba(i)[..., :3]).quantize(palette=paleta, dither=0))
                if progresso: progresso(i, self.n_frames)
            frames[0].save(caminho, save_all=True, append_images=frames[1:],
                           duration=int(round(1000 / self.fps)), loop=0)
        return True
