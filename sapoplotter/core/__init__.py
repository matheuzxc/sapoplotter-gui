"""Motor de plotagem (API publica). Nao depende de interface: pode ser usado direto em scripts.

    from sapoplotter import core
    df = core.carregar_dados("ensaio.csv")
    fig = core.criar_plot_temporal(...)

O estado global de estilo fica em `core.CONFIG` (larguras, fonte, casas decimais, separador decimal).
"""
from sapoplotter.core.animacao import AnimadorTemporal
from sapoplotter.core.anotacoes import (adicionar_label_flutuante, desenhar_marcacao, kwargs_marcador,
                                        marcar_estabilizacao, valor_estabilizacao)
from sapoplotter.core.config import CONFIG, CORES_PRESET, LEGENDAS_PRESET, configurar_estilo
from sapoplotter.core.dados import carregar_dados, normalizar_tempo
from sapoplotter.core.exportacao import exportar_figura
from sapoplotter.core.formatacao import (FormatadorEscalarSeparador, aplicar_separador_decimal, formatar_eixo,
                                         formatar_numero, rotular_menores_log, rotulo_log, trocar_separador)
from sapoplotter.core.metricas import calcular_metricas_por_degrau, criar_plot_metricas_posicao
from sapoplotter.core.pareto import criar_plot_pareto
from sapoplotter.core.temporal import criar_plot_temporal

__all__ = [
    "AnimadorTemporal", "adicionar_label_flutuante", "desenhar_marcacao", "kwargs_marcador",
    "marcar_estabilizacao", "valor_estabilizacao", "CONFIG", "CORES_PRESET", "LEGENDAS_PRESET",
    "configurar_estilo", "carregar_dados", "normalizar_tempo", "exportar_figura", "FormatadorEscalarSeparador",
    "aplicar_separador_decimal", "formatar_eixo", "formatar_numero", "rotular_menores_log", "rotulo_log",
    "trocar_separador", "calcular_metricas_por_degrau", "criar_plot_metricas_posicao", "criar_plot_pareto",
    "criar_plot_temporal",
]
