"""Widgets basicos: seletor de cor, campo de label (LaTeX), cartao e entrada pequena."""
import customtkinter as ctk

from sapoplotter import core
from sapoplotter.gui.tema import COR_ACCENT, COR_BG, COR_BG_CARD, COR_BG_CARD2, COR_BORDA, COR_TEXT, COR_TEXT_MUTED
from sapoplotter.gui.utils import cor_contraste


class SeletorCor(ctk.CTkFrame):
    """Seletor de cor: abre os mesmos presets de CORES_PRESET (core/config.py) ou cor customizada."""

    def __init__(self, master, label="", valor_inicial="#3ddc84", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.valor = valor_inicial
        self.grid_columnconfigure(1, weight=1)
        linha = 0
        if label:
            ctk.CTkLabel(self, text=label, text_color=COR_TEXT_MUTED, anchor="w").grid(
                row=0, column=0, columnspan=2, sticky="w", pady=(0, 2))
            linha = 1
        self.swatch = ctk.CTkButton(self, text="", width=28, height=28, corner_radius=6,
                                     fg_color=self.valor, hover_color=self.valor,
                                     border_width=1, border_color=COR_BORDA,
                                     command=self._abrir_popup)
        self.swatch.grid(row=linha, column=0, padx=(0, 8))
        self.entry = ctk.CTkEntry(self, placeholder_text="#RRGGBB", width=90)
        self.entry.insert(0, self.valor)
        self.entry.bind("<Return>", lambda e: self._da_entry())
        self.entry.bind("<FocusOut>", lambda e: self._da_entry())
        self.entry.grid(row=linha, column=1, sticky="ew")

    def _da_entry(self):
        v = self.entry.get().strip()
        if v:
            self.valor = v
            try:
                self.swatch.configure(fg_color=v, hover_color=v)
            except Exception:
                pass

    def _abrir_popup(self):
        popup = ctk.CTkToplevel(self)
        popup.title("Escolher cor")
        popup.geometry("300x420")
        popup.configure(fg_color=COR_BG)
        popup.transient(self.winfo_toplevel())
        popup.after(50, lambda: (popup.lift(), popup.focus_force(), popup.grab_set()))

        ctk.CTkLabel(popup, text="Cores Predefinidas", font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=COR_ACCENT).pack(pady=(14, 6))
        grade = ctk.CTkScrollableFrame(popup, fg_color="transparent")
        grade.pack(fill="both", expand=True, padx=10, pady=4)
        cols = 3
        for i, (_k, (nome, hexv)) in enumerate(core.CORES_PRESET.items()):
            r, c = divmod(i, cols)
            btn = ctk.CTkButton(grade, text=nome, fg_color=hexv, hover_color=hexv,
                                 text_color=cor_contraste(hexv), width=84, height=42, corner_radius=8,
                                 font=ctk.CTkFont(size=10),
                                 command=lambda h=hexv: self._selecionar(h, popup))
            btn.grid(row=r, column=c, padx=4, pady=4)

        rodape = ctk.CTkFrame(popup, fg_color="transparent")
        rodape.pack(fill="x", padx=10, pady=(6, 14))
        ctk.CTkButton(rodape, text="Cor personalizada...", fg_color=COR_BG_CARD2, hover_color=COR_BORDA,
                      command=lambda: self._custom(popup)).pack(fill="x")

    def _selecionar(self, hexv, popup):
        self.valor = hexv
        self.entry.delete(0, "end")
        self.entry.insert(0, hexv)
        self.swatch.configure(fg_color=hexv, hover_color=hexv)
        popup.destroy()

    def _custom(self, popup):
        from tkinter import colorchooser
        _rgb, hexv = colorchooser.askcolor(color=self.valor, parent=popup)
        if hexv:
            self._selecionar(hexv, popup)

    def get(self):
        return self.entry.get().strip() or self.valor

    def set(self, v):
        self.valor = v
        self.entry.delete(0, "end")
        self.entry.insert(0, v)
        try:
            self.swatch.configure(fg_color=v, hover_color=v)
        except Exception:
            pass


class SeletorLabel(ctk.CTkFrame):
    """Campo de legenda/label: reutiliza os mesmos presets de LEGENDAS_PRESET (core/config.py)."""

    def __init__(self, master, label="", valor_inicial="", **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)
        linha = 0
        if label:
            ctk.CTkLabel(self, text=label, text_color=COR_TEXT_MUTED, anchor="w").grid(
                row=0, column=0, columnspan=2, sticky="w", pady=(0, 2))
            linha = 1
        self.entry = ctk.CTkEntry(self, placeholder_text="LaTeX ou texto livre")
        if valor_inicial:
            self.entry.insert(0, valor_inicial)
        self.entry.grid(row=linha, column=0, sticky="ew")
        ctk.CTkButton(self, text="⌄", width=28, fg_color=COR_BG_CARD2, hover_color=COR_BORDA,
                      command=self._abrir_popup).grid(row=linha, column=1, padx=(6, 0))

    def _abrir_popup(self):
        popup = ctk.CTkToplevel(self)
        popup.title("Legendas predefinidas")
        popup.geometry("280x380")
        popup.configure(fg_color=COR_BG)
        popup.transient(self.winfo_toplevel())
        popup.after(50, lambda: (popup.lift(), popup.focus_force(), popup.grab_set()))

        ctk.CTkLabel(popup, text="Legendas Predefinidas", font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=COR_ACCENT).pack(pady=(14, 6))
        lista = ctk.CTkScrollableFrame(popup, fg_color="transparent")
        lista.pack(fill="both", expand=True, padx=10, pady=4)
        for _k, v in core.LEGENDAS_PRESET.items():
            ctk.CTkButton(lista, text=v, anchor="w", fg_color=COR_BG_CARD2, hover_color=COR_ACCENT,
                          text_color=COR_TEXT,
                          command=lambda val=v: self._selecionar(val, popup)).pack(fill="x", pady=2)

    def _selecionar(self, v, popup):
        self.entry.delete(0, "end")
        self.entry.insert(0, v)
        popup.destroy()

    def get(self):
        return self.entry.get().strip()

    def set(self, v):
        self.entry.delete(0, "end")
        self.entry.insert(0, v)


class Cartao(ctk.CTkFrame):
    """Bloco/secao visual padrao ('card') usado para agrupar campos do formulario."""

    def __init__(self, master, titulo=None, **kwargs):
        super().__init__(master, fg_color=COR_BG_CARD, corner_radius=14,
                          border_width=1, border_color=COR_BORDA, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self._linha = 0
        if titulo:
            ctk.CTkLabel(self, text=titulo, font=ctk.CTkFont(size=13, weight="bold"),
                         text_color=COR_ACCENT, anchor="w").grid(row=0, column=0, sticky="w", padx=16, pady=(14, 6))
            self._linha = 1

    def corpo(self):
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.grid(row=self._linha, column=0, sticky="ew", padx=16, pady=(0, 14))
        f.grid_columnconfigure(0, weight=1)
        return f


def entrada_pequena(master, rotulo, valor, coluna):
    """Par 'rotulo [entrada]' compacto, usado na linha de ajustes numericos de cada curva."""
    ctk.CTkLabel(master, text=rotulo, text_color=COR_TEXT_MUTED, font=ctk.CTkFont(size=11)).grid(
        row=0, column=coluna, padx=(6, 2))
    e = ctk.CTkEntry(master, width=40, fg_color=COR_BG)
    e.insert(0, valor)
    e.grid(row=0, column=coluna + 1)
    return e
