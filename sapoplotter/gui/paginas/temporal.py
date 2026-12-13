"""Pagina Serie Temporal: N arquivos, N curvas por grafico, eixos e marcacoes."""
from tkinter import messagebox

import customtkinter as ctk

from sapoplotter import core
from sapoplotter.gui.constantes import GRAFICOS_TEMPORAL, SENTINEL_NENHUM
from sapoplotter.gui.paginas.base import PaginaBase
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD2, COR_BORDA, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import envolver_math, escolher_arquivo, parse_float, parse_int, parse_limites, texto_seguro_latex, valor_opcional
from sapoplotter.gui.widgets.arquivos import LinhaArquivo
from sapoplotter.gui.widgets.basicos import SeletorCor, SeletorLabel
from sapoplotter.gui.widgets.curvas import ListaCurvas
from sapoplotter.gui.widgets.marcacoes import LinhaMarcacao


class PaginaTemporal(PaginaBase):
    def __init__(self, master, app, titulo="Serie Temporal",
                 descricao="Grafico principal com curva(s), sinal de controle e de estimacao opcionais."):
        super().__init__(master, app, titulo, descricao)
        self.arquivos = []   # LinhaArquivo, na ordem exibida (Arquivo 1, 2, ...)
        self._prox_fid = 1   # id estavel de cada arquivo (as curvas guardam o id, nao o numero exibido)

        self._card_dados()
        self._card_curvas()
        self._card_tempo()
        self._card_limites()
        self._card_marcacoes()
        self._card_textos()
        self._card_layout()

    # --- construcao do formulario ---
    def _card_dados(self):
        c = self.cartao("Dados")
        ctk.CTkLabel(c, text="Cada arquivo tem seu eixo X (padrao: 1a coluna, o tempo) e atraso em segundos.",
                     font=ctk.CTkFont(size=10), text_color=COR_TEXT_MUTED, wraplength=320,
                     justify="left", anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.lista_arquivos = ctk.CTkFrame(c, fg_color="transparent")
        self.lista_arquivos.grid(row=1, column=0, sticky="ew")
        self.lista_arquivos.grid_columnconfigure(0, weight=1)
        ctk.CTkButton(c, text="+  Arquivo", height=28, fg_color=COR_BG_CARD2, hover_color=COR_ACCENT_HOVER,
                      text_color=COR_ACCENT, font=ctk.CTkFont(weight="bold"),
                      command=self._adicionar_arquivo).grid(row=2, column=0, sticky="e", pady=(8, 0))
        self._nova_linha_arquivo()  # comeca com o Arquivo 1 (vazio)

    def _nova_linha_arquivo(self):
        linha = LinhaArquivo(self.lista_arquivos, self._prox_fid, self)
        self._prox_fid += 1
        linha.pack(fill="x", pady=(0, 6))
        self.arquivos.append(linha)
        self._renumerar_arquivos()
        return linha

    def _adicionar_arquivo(self):
        # reaproveita uma linha vazia; senao cria outra. Abre direto o seletor de arquivo.
        vazia = next((a for a in self.arquivos if a.df is None), None)
        linha = vazia or self._nova_linha_arquivo()
        if not self._carregar_arquivo(linha) and not vazia and len(self.arquivos) > 1:
            self._remover_arquivo(linha)  # cancelou: nao deixa uma linha vazia sobrando

    def _remover_arquivo(self, linha):
        for lista in self.curvas.values():
            lista.remover_arquivo(linha.fid)
        self.arquivos.remove(linha)
        linha.destroy()
        if not self.arquivos:
            self._nova_linha_arquivo()
        self._renumerar_arquivos()
        self._atualizar_referencia()
        self._atualizar_curvas()

    def _renumerar_arquivos(self):
        for i, a in enumerate(self.arquivos, 1):
            a.renomear(f"Arquivo {i}")

    def _arquivo_por_id(self, fid):
        return next((a for a in self.arquivos if a.fid == fid and a.df is not None), None)

    # interface usada por ListaCurvas/LinhaCurva
    def opcoes_arquivos(self):
        return [(a.fid, f"Arquivo {i}") for i, a in enumerate(self.arquivos, 1) if a.df is not None]

    def colunas_y(self, fid):
        """Colunas Y (sem a coluna do eixo X) do arquivo `fid`; [] se nao carregado."""
        a = self._arquivo_por_id(fid)
        return [] if a is None else [col for col in a.df.columns if col != a.x]

    def _combo(self, master, valores=None, largura=None):
        kwargs = {"fg_color": COR_BG, "button_color": COR_BORDA, "button_hover_color": COR_ACCENT}
        if largura: kwargs["width"] = largura
        combo = ctk.CTkComboBox(master, values=valores or ["—"], **kwargs)
        combo.set((valores or ["—"])[0])
        return combo

    def _card_curvas(self):
        c = self.cartao("Curvas")
        ctk.CTkLabel(c, text="Clique em  + Curva  para plotar uma coluna de qualquer arquivo carregado. Cada "
                             "curva tem seu arquivo, cor, linha, marcador, espessura e label. "
                             "Controle/Estimacao so aparecem se tiverem curvas.",
                     font=ctk.CTkFont(size=10), text_color=COR_TEXT_MUTED, wraplength=320,
                     justify="left", anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 6))

        # curvas[grafico] = ListaCurvas (cada curva escolhe o arquivo)
        self.curvas = {}
        r = 1
        for i, (grafico, titulo) in enumerate(GRAFICOS_TEMPORAL):
            if i:
                ctk.CTkFrame(c, height=1, fg_color=COR_BORDA).grid(row=r, column=0, sticky="ew", pady=(4, 10))
                r += 1
            ctk.CTkLabel(c, text=titulo, font=ctk.CTkFont(size=13, weight="bold"), text_color=COR_TEXT,
                         anchor="w").grid(row=r, column=0, sticky="w", pady=(0, 4))
            r += 1
            lista = ListaCurvas(c, self)
            lista.grid(row=r, column=0, sticky="ew", pady=(0, 8))
            self.curvas[grafico] = lista
            r += 1
            if grafico == "principal":
                r = self._bloco_referencia(c, r)

    def _bloco_referencia(self, c, r):
        ctk.CTkLabel(c, text="Referencia (opcional, Arquivo 1, tracejado)", text_color=COR_TEXT_MUTED,
                     anchor="w").grid(row=r, column=0, sticky="w")
        bloco = ctk.CTkFrame(c, fg_color=COR_BG_CARD2, corner_radius=10)
        bloco.grid(row=r + 1, column=0, sticky="ew", pady=(4, 8))
        bloco.grid_columnconfigure(0, weight=1)
        self.cb_ref = self._combo(bloco, [SENTINEL_NENHUM])
        self.cb_ref.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))
        self.cor_ref = SeletorCor(bloco, "", "#666666")
        self.cor_ref.grid(row=1, column=0, sticky="w", padx=8, pady=(0, 4))
        self.lbl_ref = SeletorLabel(bloco, "")
        self.lbl_ref.grid(row=2, column=0, sticky="ew", padx=8, pady=(0, 8))
        return r + 2

    def _atualizar_referencia(self):
        """A referencia vem sempre do Arquivo 1 (o primeiro da lista)."""
        a = self.arquivos[0] if self.arquivos else None
        cols = [] if a is None or a.df is None else [col for col in a.df.columns if col != a.x]
        atual = self.cb_ref.get()
        self.cb_ref.configure(values=[SENTINEL_NENHUM] + cols)
        self.cb_ref.set(atual if atual in cols else SENTINEL_NENHUM)

    def _atualizar_curvas(self):
        for lista in self.curvas.values():
            lista.atualizar_colunas()

    def _card_tempo(self):
        c = self.cartao("Tempo e Recorte")
        self.sw_zerar = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(c, text="Zerar tempo inicial (t=0)", variable=self.sw_zerar,
                      progress_color=COR_ACCENT, text_color=COR_TEXT).grid(row=0, column=0, sticky="w", pady=(0, 2))
        ctk.CTkLabel(c, text="Vale para os arquivos com o eixo X padrao (tempo). O atraso de cada "
                             "arquivo fica no card Dados.",
                     font=ctk.CTkFont(size=10), text_color=COR_TEXT_MUTED, wraplength=320,
                     justify="left", anchor="w").grid(row=1, column=0, sticky="w", pady=(0, 8))

        self.sw_recortar = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(c, text="Recortar eixo X", variable=self.sw_recortar,
                      progress_color=COR_ACCENT, text_color=COR_TEXT).grid(row=3, column=0, sticky="w", pady=(0, 8))

        linha = ctk.CTkFrame(c, fg_color="transparent")
        linha.grid(row=4, column=0, sticky="ew")
        linha.grid_columnconfigure((0, 1), weight=1)
        self.e_xmin = ctk.CTkEntry(linha, placeholder_text="x inicial", fg_color=COR_BG)
        self.e_xmin.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.e_xmax = ctk.CTkEntry(linha, placeholder_text="x final", fg_color=COR_BG)
        self.e_xmax.grid(row=0, column=1, sticky="ew", padx=(4, 0))

    def _card_limites(self):
        c = self.cartao("Eixos: escala e limites (vazio = automatico)")
        def par(label, r):
            ctk.CTkLabel(c, text=label, text_color=COR_TEXT_MUTED, anchor="w").grid(row=r, column=0, sticky="w")
            linha = ctk.CTkFrame(c, fg_color="transparent")
            linha.grid(row=r + 1, column=0, sticky="ew", pady=(0, 8))
            linha.grid_columnconfigure((0, 1), weight=1)
            e_min = ctk.CTkEntry(linha, placeholder_text="min", fg_color=COR_BG)
            e_min.grid(row=0, column=0, sticky="ew", padx=(0, 4))
            e_max = ctk.CTkEntry(linha, placeholder_text="max", fg_color=COR_BG)
            e_max.grid(row=0, column=1, sticky="ew", padx=(4, 0))
            log = ctk.BooleanVar(value=False)
            ctk.CTkCheckBox(linha, text="log", variable=log, width=50, checkbox_width=18, checkbox_height=18,
                            fg_color=COR_ACCENT, hover_color=COR_ACCENT_HOVER, text_color=COR_TEXT,
                            font=ctk.CTkFont(size=11)).grid(row=0, column=2, padx=(8, 0))
            return e_min, e_max, log
        self.e_xlim_min, self.e_xlim_max, self.log_x = par("Eixo X (compartilhado)", 0)
        self.e_ymin, self.e_ymax, self.log_y = par("Y Principal", 2)
        self.e_ymin_ctrl, self.e_ymax_ctrl, self.log_y_ctrl = par("Y Controle", 4)
        self.e_ymin_est, self.e_ymax_est, self.log_y_est = par("Y Estimacao", 6)

    def _card_marcacoes(self):
        c = self.cartao("Marcacoes")
        ctk.CTkLabel(c, text="Linhas tracejadas de referencia (ex: Y = 24 V) e pontos de operacao "
                             "(circulo vazado em X, Y), em qualquer um dos graficos.",
                     font=ctk.CTkFont(size=10), text_color=COR_TEXT_MUTED, wraplength=320,
                     justify="left", anchor="w").grid(row=0, column=0, sticky="w", pady=(0, 6))
        cab = ctk.CTkFrame(c, fg_color="transparent")
        cab.grid(row=1, column=0, sticky="ew")
        cab.grid_columnconfigure(0, weight=1)
        self.lbl_marcacoes = ctk.CTkLabel(cab, text="Nenhuma marcacao", text_color=COR_TEXT_MUTED, anchor="w")
        self.lbl_marcacoes.grid(row=0, column=0, sticky="w")
        ctk.CTkButton(cab, text="+  Marcacao", width=100, height=26, fg_color=COR_BG_CARD2,
                      hover_color=COR_ACCENT_HOVER, text_color=COR_ACCENT, font=ctk.CTkFont(weight="bold"),
                      command=self._adicionar_marcacao).grid(row=0, column=1)
        self.cont_marcacoes = ctk.CTkFrame(c, fg_color="transparent", height=1)
        self.cont_marcacoes.grid_columnconfigure(0, weight=1)
        self.marcacoes = []

    def _adicionar_marcacao(self):
        m = LinhaMarcacao(self.cont_marcacoes, self._remover_marcacao)
        m.pack(fill="x", pady=(4, 0))
        self.marcacoes.append(m)
        self._atualizar_marcacoes()

    def _remover_marcacao(self, m):
        self.marcacoes.remove(m)
        m.destroy()
        self._atualizar_marcacoes()

    def _atualizar_marcacoes(self):
        n = len(self.marcacoes)
        self.lbl_marcacoes.configure(text=f"{n} marcacao(oes)" if n else "Nenhuma marcacao")
        if n:
            self.cont_marcacoes.grid(row=2, column=0, sticky="ew")
        else:
            self.cont_marcacoes.grid_forget()

    def _card_textos(self):
        c = self.cartao("Textos")
        ctk.CTkLabel(c, text="Titulo", text_color=COR_TEXT_MUTED, anchor="w").grid(row=0, column=0, sticky="w")
        self.e_titulo = ctk.CTkEntry(c, fg_color=COR_BG, placeholder_text="(vazio = oculto)")
        self.e_titulo.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        self.lbl_x = SeletorLabel(c, "Eixo X", core.LEGENDAS_PRESET['9'])
        self.lbl_x.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        self._lbl_x_padrao = self._lbl_x_auto = self.lbl_x.get()
        self.lbl_y = SeletorLabel(c, "Eixo Y (Principal)", core.LEGENDAS_PRESET['10'])
        self.lbl_y.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        self.lbl_yctrl = SeletorLabel(c, "Eixo Y (Controle)", core.LEGENDAS_PRESET['11'])
        self.lbl_yctrl.grid(row=4, column=0, sticky="ew", pady=(0, 8))
        self.lbl_yest = SeletorLabel(c, "Eixo Y (Estimacao)", core.LEGENDAS_PRESET['8'])
        self.lbl_yest.grid(row=5, column=0, sticky="ew", pady=(0, 8))

        ctk.CTkLabel(c, text="Estilo da legenda", text_color=COR_TEXT_MUTED, anchor="w").grid(row=6, column=0, sticky="w")
        self.seg_legenda = ctk.CTkSegmentedButton(c, values=["Flutuante", "Caixa"], fg_color=COR_BG_CARD2,
                                                    selected_color=COR_ACCENT, selected_hover_color=COR_ACCENT_HOVER,
                                                    unselected_color=COR_BG_CARD2, text_color=COR_TEXT)
        self.seg_legenda.set("Flutuante")
        self.seg_legenda.grid(row=7, column=0, sticky="ew", pady=(4, 0))

        # botao de alternar: cada clique troca a orientacao (modo Caixa) e regera o preview
        self.orientacao_legenda = 'vertical'
        self.btn_orient_legenda = ctk.CTkButton(c, text="Legenda: Vertical  ↕", fg_color=COR_BG_CARD2,
                                                hover_color=COR_ACCENT_HOVER, text_color=COR_TEXT,
                                                command=self._alternar_orientacao_legenda)
        self.btn_orient_legenda.grid(row=8, column=0, sticky="ew", pady=(6, 0))

        # posicao da caixa de legenda: escolhe qual legenda e move com as setas (passo = 5% do eixo)
        ctk.CTkLabel(c, text="Mover legenda (modo Caixa)", text_color=COR_TEXT_MUTED, anchor="w").grid(
            row=9, column=0, sticky="w", pady=(10, 0))
        self.pos_legendas = {'principal': (0.0, 0.0), 'controle': (0.0, 0.0), 'estimacao': (0.0, 0.0)}
        self.seg_qual_legenda = ctk.CTkSegmentedButton(c, values=["Principal", "Controle", "Estimacao"],
                                                       fg_color=COR_BG_CARD2, selected_color=COR_ACCENT,
                                                       selected_hover_color=COR_ACCENT_HOVER,
                                                       unselected_color=COR_BG_CARD2, text_color=COR_TEXT)
        self.seg_qual_legenda.set("Principal")
        self.seg_qual_legenda.grid(row=10, column=0, sticky="ew", pady=(4, 6))

        pad = ctk.CTkFrame(c, fg_color="transparent")
        pad.grid(row=11, column=0)
        for txt, linha, col, d in [("↑", 0, 1, (0, 1)), ("←", 1, 0, (-1, 0)), ("↺", 1, 1, None),
                                   ("→", 1, 2, (1, 0)), ("↓", 2, 1, (0, -1))]:
            ctk.CTkButton(pad, text=txt, width=40, height=30, fg_color=COR_BG_CARD2, hover_color=COR_ACCENT_HOVER,
                          text_color=COR_TEXT, command=lambda d=d: self._mover_legenda(d)).grid(
                row=linha, column=col, padx=2, pady=2)

    def _mover_legenda(self, direcao, passo=0.05):
        nome = self.seg_qual_legenda.get().lower()
        if direcao is None:
            self.pos_legendas[nome] = (0.0, 0.0)
        else:
            dx, dy = self.pos_legendas[nome]
            self.pos_legendas[nome] = (round(dx + direcao[0] * passo, 3), round(dy + direcao[1] * passo, 3))
        # move direto na figura atual (sem regerar); a posicao fica guardada para gerar/exportar
        if self.fig_atual is None:
            return
        for ax in self.fig_atual.axes:
            leg = ax.get_legend()
            if leg is not None and leg.get_gid() == nome:
                dx, dy = self.pos_legendas[nome]
                leg.set_bbox_to_anchor((1 + dx, dy), transform=ax.transAxes)
                self.canvas.draw()
                if self.modo_papel:  # refaz a pagina com a legenda na posicao nova
                    self.canvas_papel = None
                    self._aplicar_escala()

    def _alternar_orientacao_legenda(self):
        self.orientacao_legenda = 'horizontal' if self.orientacao_legenda == 'vertical' else 'vertical'
        self.btn_orient_legenda.configure(
            text="Legenda: Horizontal  ↔" if self.orientacao_legenda == 'horizontal' else "Legenda: Vertical  ↕")
        if self.fig_atual is not None:
            self._gerar_seguro()

    def _card_layout(self):
        c = self.cartao("Layout")
        ctk.CTkLabel(c, text="Colunas do documento", text_color=COR_TEXT_MUTED, anchor="w").grid(row=0, column=0, sticky="w")
        self.seg_cols = ctk.CTkSegmentedButton(c, values=["1", "2"], fg_color=COR_BG_CARD2,
                                                selected_color=COR_ACCENT, selected_hover_color=COR_ACCENT_HOVER,
                                                unselected_color=COR_BG_CARD2, text_color=COR_TEXT)
        self.seg_cols.set("1")
        self.seg_cols.grid(row=1, column=0, sticky="ew", pady=(4, 8))

        ctk.CTkLabel(c, text="Casas decimais (eixo Y)", text_color=COR_TEXT_MUTED, anchor="w").grid(row=2, column=0, sticky="w")
        self.e_decimais = ctk.CTkEntry(c, fg_color=COR_BG)
        self.e_decimais.insert(0, "3")
        self.e_decimais.grid(row=3, column=0, sticky="ew", pady=(0, 8))

        self.sw_grid = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(c, text="Mostrar grade", variable=self.sw_grid,
                      progress_color=COR_ACCENT, text_color=COR_TEXT).grid(row=4, column=0, sticky="w")

    # --- carregamento de dados ---
    def _carregar_arquivo(self, linha):
        """Abre o seletor e carrega o CSV na linha `linha`. Retorna True se carregou."""
        caminho = escolher_arquivo()
        if not caminho:
            return False
        try:
            linha.carregar(caminho)
        except Exception as exc:
            messagebox.showerror("Erro ao carregar arquivo", str(exc))
            return False
        self._renumerar_arquivos()
        if linha is self.arquivos[0]:
            self._atualizar_referencia()
        self._atualizar_label_x()
        self._atualizar_curvas()
        # ao carregar um arquivo, ja cria a 1a curva dele no grafico principal (se ainda nao houver)
        if not self.curvas['principal'].usa_arquivo(linha.fid):
            self.curvas['principal'].adicionar(linha.fid)
        return True

    def _eixo_x_mudou(self, linha):
        # a coluna do eixo X sai da lista de colunas Y daquele arquivo
        if linha is self.arquivos[0]:
            self._atualizar_referencia()
        self._atualizar_label_x()
        self._atualizar_curvas()

    def _atualizar_label_x(self, arquivos=None):
        """Label do eixo X acompanha a coluna X escolhida (em qualquer arquivo), enquanto o usuario
        nao editar o texto: se algum arquivo usa X != tempo, o label vira o nome dessa coluna."""
        if not hasattr(self, '_lbl_x_padrao'):
            return
        atual = self.lbl_x.get()
        if atual not in (self._lbl_x_padrao, self._lbl_x_auto):
            return
        arquivos = [a for a in (arquivos or self.arquivos) if a.df is not None]
        custom = next((a for a in arquivos if not a.x_padrao()), None)
        novo = self._lbl_x_padrao if custom is None else texto_seguro_latex(custom.x)
        self._lbl_x_auto = novo
        self.lbl_x.set(novo)

    # --- geracao do grafico ---
    def gerar(self):
        carregados = [a for a in self.arquivos if a.df is not None]
        for a in carregados:
            a.sincronizar_x()
        if not carregados:
            raise ValueError("Carregue ao menos um arquivo (card Dados).")
        curvas = {grafico: [c for c in lista.get() if self._arquivo_por_id(c['fonte']) is not None]
                  for grafico, lista in self.curvas.items()}
        if not curvas['principal']:
            raise ValueError("Adicione ao menos uma curva no Grafico Principal (botao + Curva).")
        tem_ctrl, tem_est = bool(curvas['controle']), bool(curvas['estimacao'])

        # referencia: sempre do Arquivo 1
        arq_ref = self.arquivos[0] if self.arquivos[0].df is not None else None
        col_ref = valor_opcional(self.cb_ref) if arq_ref is not None else None

        # so os arquivos usados entram no grafico (e no intervalo do eixo X)
        usados = {c['fonte'] for lista in curvas.values() for c in lista}
        if col_ref: usados.add(arq_ref.fid)
        ativos = [a for a in carregados if a.fid in usados]

        dados = {}
        for a in ativos:
            df = a.df.copy()
            if a.x_padrao():
                df = core.normalizar_tempo(df, a.x)  # ms -> s, so na coluna de tempo
            dados[a.fid] = df

        # zerar: o t inicial do 1o arquivo (com eixo X = tempo) vira 0 e todos andam junto
        if self.sw_zerar.get():
            base = next((a for a in ativos if a.x_padrao() and not dados[a.fid].empty), None)
            if base is not None:
                t0 = dados[base.fid][base.x].iloc[0]
                for a in ativos:
                    if a.x_padrao():
                        dados[a.fid][a.x] = dados[a.fid][a.x] - t0

        for a in ativos:
            offset = parse_float(a.e_offset, 0.0)
            if offset:
                dados[a.fid][a.x] = dados[a.fid][a.x] + offset

        if self.sw_recortar.get():
            xmin_s, xmax_s = self.e_xmin.get().strip(), self.e_xmax.get().strip()
            try:
                for a in ativos:
                    df = dados[a.fid]
                    if xmin_s:
                        df = df[df[a.x] >= float(xmin_s)]
                    if xmax_s and xmax_s.lower() != 'fim':
                        df = df[df[a.x] <= float(xmax_s)]
                    dados[a.fid] = df
            except ValueError:
                pass

        fontes = {a.fid: (dados[a.fid], a.x) for a in ativos}
        df_ref, x_ref = fontes.get(arq_ref.fid, (None, None)) if col_ref else (None, None)

        core.CONFIG["n_decimais"] = parse_int(self.e_decimais, 3)
        self._atualizar_label_x(ativos)

        labels = {
            'titulo': self.e_titulo.get().strip(),
            'lx': envolver_math(self.lbl_x.get()),
            'ly': envolver_math(self.lbl_y.get()),
        }
        if col_ref: labels['lbl_ref'] = self.lbl_ref.get()

        # todas as curvas vao pela lista (curvas_extras); os parametros "fixos" do motor ficam vazios
        estilos = {'est1': '-', 'est2': '--', 'n_markers1': 0, 'n_markers2': 0,
                   'est_u1': '-', 'est_u2': '--', 'n_markers_u1': 0, 'n_markers_u2': 0,
                   'est_e1': '-', 'est_e2': '--', 'n_markers_e1': 0, 'n_markers_e2': 0}
        cores = {'c1': None, 'c2': None, 'c_ref': self.cor_ref.get()}
        pcts = {'p1': 0.7, 'p2': 0.8}
        offsets = {'ox1': 20, 'oy1': -15, 'ox2': 20, 'oy2': 15}
        estilo_legenda = 'caixa' if self.seg_legenda.get() == 'Caixa' else 'flutuante'

        ylim = parse_limites(self.e_ymin, self.e_ymax)
        ylim_ctrl = parse_limites(self.e_ymin_ctrl, self.e_ymax_ctrl) if tem_ctrl else None
        ylim_est = parse_limites(self.e_ymin_est, self.e_ymax_est) if tem_est else None

        return core.criar_plot_temporal(
            df_ref, None, x_ref, None, None, None, col_ref,
            labels, estilos, cores, pcts, offsets,
            ylim=ylim, ylim_ctrl=ylim_ctrl, ylim_est=ylim_est,
            grid_on=self.sw_grid.get(), estilo_legenda=estilo_legenda,
            label_y_ctrl=envolver_math(self.lbl_yctrl.get()) if tem_ctrl else None,
            label_y_est=envolver_math(self.lbl_yest.get()) if tem_est else None,
            num_cols=self.seg_cols.get(), highlights=[],
            orientacao_legenda=self.orientacao_legenda, pos_legendas=self.pos_legendas,
            curvas_extras=curvas, fontes=fontes,
            xscale='log' if self.log_x.get() else 'linear',
            yscales={'principal': 'log' if self.log_y.get() else 'linear',
                     'controle': 'log' if self.log_y_ctrl.get() else 'linear',
                     'estimacao': 'log' if self.log_y_est.get() else 'linear'},
            xlim=parse_limites(self.e_xlim_min, self.e_xlim_max),
            marcacoes=[d for d in (m.dados() for m in self.marcacoes) if d]
        )
