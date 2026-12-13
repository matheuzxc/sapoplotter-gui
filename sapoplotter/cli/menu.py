"""Menu principal da interface de terminal."""
from sapoplotter.cli.calculadora import sapocalculadora_metricas
from sapoplotter.cli.metricas import sapoplotter_metricas_por_posicao
from sapoplotter.cli.pareto import sapoplotter_pareto
from sapoplotter.cli.temporal import sapoplotter_duplo


def main():
    print("=== BEM-VINDO AO SAPOPLOTTER ===")
    print("[1] Gerar Grafico Multiplo Padrao (Series Temporais)")
    print("[2] Gerar Diagrama de Pareto (Trade-off de Metricas)")
    print("[3] Gerar Grafico de Metricas por Posicao (Altura)")
    print("[4] Calcular Metricas por Degrau (Exportar CSV)")
    escolha = input("\nEscolha a opcao [1]: ").strip()

    if escolha == '2':
        sapoplotter_pareto()
    elif escolha == '3':
        sapoplotter_metricas_por_posicao()
    elif escolha == '4':
        sapocalculadora_metricas()
    else:
        sapoplotter_duplo()
