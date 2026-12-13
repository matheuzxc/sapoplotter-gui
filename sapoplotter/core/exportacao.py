"""Exportacao de figuras (PDF + SVG)."""



def exportar_figura(fig, nome_base):
    """Salva a figura como PDF e SVG. Retorna True se salvou."""
    if not nome_base: return False
    fig.tight_layout()
    fig.savefig(f"{nome_base}.pdf")
    fig.savefig(f"{nome_base}.svg")
    return True
