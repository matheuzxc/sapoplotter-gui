"""Lista de curvas de um grafico ([+ Curva]) e o editor de cada curva."""
from tkinter import messagebox

import customtkinter as ctk

from sapoplotter import core
from sapoplotter.gui.constantes import ORDEM_CORES_CURVAS
from sapoplotter.gui.tema import COR_ACCENT, COR_ACCENT_HOVER, COR_BG, COR_BG_CARD2, COR_BORDA, COR_DANGER, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import parse_float, parse_int, texto_seguro_latex
from sapoplotter.gui.widgets.basicos import SeletorCor, SeletorLabel, entrada_pequena
from sapoplotter.gui.widgets.estilo_linha import SeletorEstiloLinha


class LinhaCurva(ctk.CTkFrame):
    """Uma curva: arquivo + coluna, linha+marcador, cor, espessura, nº/tamanho de marcadores e label.

    `prov` e quem conhece os arquivos carregados: prov.opcoes_arquivos() -> [(id, nome)] e
    prov.colunas_y(id) -> colunas Y daquele arquivo.
    """

    def __init__(self, master, prov, fid, ao_remover, cor_padrao, estilo_padrao="-"):
        super().__init__(master, fg_color=COR_BG_CARD2, corner_radius=10)
        self.prov = prov
        self.fid = fid
        self._label_auto = ""
        self.grid_columnconfigure(0, weight=1)

        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.grid(row=0, column=0, padx=8, pady=(8, 4), sticky="ew")
        topo.grid_columnconfigure(1, weight=1)
        self.cb_arq = ctk.CTkComboBox(topo, values=["—"], width=96, fg_color=COR_BG, button_color=COR_BORDA,
                                       button_hover_color=COR_ACCENT, command=self._arquivo_mudou)
        self.cb_arq.grid(row=0, column=0, padx=(0, 6))
        self.cb_col = ctk.CTkComboBox(topo, values=["—"], fg_color=COR_BG, button_color=COR_BORDA,
                                       button_hover_color=COR_ACCENT, command=self._coluna_mudou)
        self.cb_col.grid(row=0, column=1, sticky="ew")
        ctk.CTkButton(topo, text="✕", width=28, fg_color="transparent", hover_color=COR_DANGER,
                      text_color=COR_TEXT_MUTED, command=lambda: ao_remover(self)).grid(row=0, column=2, padx=(6, 0))

        self.estilo = SeletorEstiloLinha(self, estilo_padrao)
        self.estilo.grid(row=1, column=0, padx=8, pady=(0, 4), sticky="ew")

        ajustes = ctk.CTkFrame(self, fg_color="transparent")
        ajustes.grid(row=2, column=0, padx=8, pady=(0, 4), sticky="ew")
        self.cor = SeletorCor(ajustes, "", cor_padrao)
        self.cor.grid(row=0, column=0)
        self.lw = entrada_pequena(ajustes, "Esp", "1.2", 1)
        self.marcadores = entrada_pequena(ajustes, "Nº", "10", 3)
        self.ms = entrada_pequena(ajustes, "Tam", "4", 5)

        # linha tracejada no valor de regime + valor exato no eixo Y (media dos ultimos X% da curva)
        estab = ctk.CTkFrame(self, fg_color="transparent")
        estab.grid(row=3, column=0, padx=8, pady=(0, 4), sticky="ew")
        self.sw_estab = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(estab, text="Marcar estabilizacao", variable=self.sw_estab, checkbox_width=18,
                        checkbox_height=18, fg_color=COR_ACCENT, hover_color=COR_ACCENT_HOVER,
                        text_color=COR_TEXT, font=ctk.CTkFont(size=11)).grid(row=0, column=0, sticky="w")
        self.e_estab_pct = entrada_pequena(estab, "ultimos %", "5", 1)

        self.label = SeletorLabel(self, "")
        self.label.grid(row=4, column=0, padx=8, pady=(0, 8), sticky="ew")

        self.atualizar_colunas()

    def _nome_por_id(self):
        return dict(self.prov.opcoes_arquivos())

    def atualizar_colunas(self):
        """Repopula arquivos e colunas (arquivo carregado/removido/eixo X trocado); preserva a escolha se ainda valida."""
        nomes = self._nome_por_id()
        self.cb_arq.configure(values=list(nomes.values()) or ["—"])
        self.cb_arq.set(nomes.get(self.fid, "—"))
        cols = self.prov.colunas_y(self.fid)
        self.cb_col.configure(values=cols or ["—"])
        if self.cb_col.get() not in cols:
            self.selecionar_coluna(cols[0] if cols else "—")

    def _arquivo_mudou(self, nome):
        fid = next((i for i, n in self._nome_por_id().items() if n == nome), None)
        if fid is not None and fid != self.fid:
            self.fid = fid
            self.atualizar_colunas()

    def selecionar_coluna(self, col):
        self.cb_col.set(col)
        self._coluna_mudou(col)

    def _coluna_mudou(self, col):
        # label acompanha a coluna enquanto o usuario nao tiver editado manualmente
        if col and col != "—" and self.label.get() in ("", self._label_auto):
            self._label_auto = texto_seguro_latex(col)
            self.label.set(self._label_auto)

    def dados(self):
        col = self.cb_col.get()
        if not col or col == "—":
            return None
        return {'fonte': self.fid, 'col': col, 'cor': self.cor.get(), 'estilo': self.estilo.get(),
                'vazado': self.estilo.vazado(),
                'n_marcadores': parse_int(self.marcadores, 0), 'ms': parse_float(self.ms, 4.0),
                'lw': parse_float(self.lw, 1.2), 'label': self.label.get(),
                'estab': self.sw_estab.get(), 'estab_pct': parse_float(self.e_estab_pct, 5.0)}


class ListaCurvas(ctk.CTkFrame):
    """Curvas de um grafico: cabecalho '[+ Curva]' e a lista abaixo; cada curva escolhe seu arquivo."""

    def __init__(self, master, prov):
        super().__init__(master, fg_color="transparent")
        self.prov = prov
        self.linhas = []
        self._n_criadas = 0
        self.grid_columnconfigure(0, weight=1)

        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.grid(row=0, column=0, sticky="ew")
        cab.grid_columnconfigure(0, weight=1)
        self.lbl = ctk.CTkLabel(cab, text="Nenhuma curva", text_color=COR_TEXT_MUTED, anchor="w")
        self.lbl.grid(row=0, column=0, sticky="w")
        ctk.CTkButton(cab, text="+  Curva", width=84, height=26, fg_color=COR_BG_CARD2,
                      hover_color=COR_ACCENT_HOVER, text_color=COR_ACCENT, font=ctk.CTkFont(weight="bold"),
                      command=self.adicionar).grid(row=0, column=1)

        # height=1: um CTkFrame vazio teria 200px de altura padrao (o "retangulo vazio");
        # o container so entra no layout quando ha ao menos uma curva (ver _atualizar_rotulo)
        self.container = ctk.CTkFrame(self, fg_color="transparent", height=1)
        self.container.grid_columnconfigure(0, weight=1)

    def adicionar(self, fid=None):
        opcoes = self.prov.opcoes_arquivos()
        if not opcoes:
            messagebox.showinfo("Adicionar curva", "Carregue ao menos um arquivo (card Dados) antes de adicionar curvas.")
            return
        ids = [i for i, _ in opcoes]
        if fid not in ids:
            # padrao: mesmo arquivo da ultima curva desta lista (ou o primeiro arquivo carregado)
            fid = self.linhas[-1].fid if self.linhas and self.linhas[-1].fid in ids else ids[0]
        cor = core.CORES_PRESET[ORDEM_CORES_CURVAS[self._n_criadas % len(ORDEM_CORES_CURVAS)]][1]
        estilo = "-" if fid == ids[0] else "--"
        self._n_criadas += 1
        linha = LinhaCurva(self.container, self.prov, fid, self.remover, cor, estilo)
        # sugere a proxima coluna ainda nao usada deste arquivo nesta lista (o usuario troca no combo se quiser)
        usadas = {l.cb_col.get() for l in self.linhas if l.fid == fid}
        livre = next((c for c in self.prov.colunas_y(fid) if c not in usadas), None)
        if livre:
            linha.selecionar_coluna(livre)
        linha.pack(fill="x", pady=(4, 0))
        self.linhas.append(linha)
        self._atualizar_rotulo()

    def remover(self, linha):
        if linha in self.linhas:
            self.linhas.remove(linha)
        linha.destroy()
        self._atualizar_rotulo()

    def remover_arquivo(self, fid):
        for linha in [l for l in self.linhas if l.fid == fid]:
            self.remover(linha)

    def usa_arquivo(self, fid):
        return any(l.fid == fid for l in self.linhas)

    def _atualizar_rotulo(self):
        n = len(self.linhas)
        self.lbl.configure(text=f"{n} curva(s)" if n else "Nenhuma curva")
        if n:
            self.container.grid(row=1, column=0, sticky="ew")
        else:
            self.container.grid_forget()

    def atualizar_colunas(self):
        for linha in self.linhas:
            linha.atualizar_colunas()

    def get(self):
        return [d for d in (l.dados() for l in self.linhas) if d]
