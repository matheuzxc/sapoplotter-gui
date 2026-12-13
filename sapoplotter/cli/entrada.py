"""Entrada interativa do terminal (com 'voltar' entre os passos)."""
from sapoplotter.core.config import CORES_PRESET, LEGENDAS_PRESET


class GoBackException(Exception): pass


def inp(msg, padrao=""):
    r = input(f"{msg} [{padrao}]: " if padrao else f"{msg}: ").strip()
    if r in ["<", "c+o"]: raise GoBackException()
    return r or padrao


def sel_cor(msg, padrao):
    print("\n[Cores Disponiveis]")
    for k, v in CORES_PRESET.items(): print(f"  [{k}] {v[0]} ({v[1]})")
    r = input(f"{msg} [{padrao}]: ").strip()
    if r in ["<", "c+o"]: raise GoBackException()
    return CORES_PRESET.get(r, (None, r or padrao))[1]


def sel_leg(msg, padrao="", math=False):
    print("\n[Legendas Disponiveis]")
    for k, v in LEGENDAS_PRESET.items(): print(f"  [{k}] {v}")
    padrao_str = f" [{padrao}]" if padrao else ""
    r = input(f"{msg}{padrao_str}: ").strip()
    if r in ["<", "c+o"]: raise GoBackException()
    if r in LEGENDAS_PRESET: return f"${LEGENDAS_PRESET[r]}$" if math else LEGENDAS_PRESET[r]
    return r or padrao
