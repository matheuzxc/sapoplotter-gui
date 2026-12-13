"""Fluxo de terminal: calculadora de metricas por degrau."""
from sapoplotter.cli.entrada import inp
from sapoplotter.core.metricas import calcular_metricas_por_degrau


def sapocalculadora_metricas():
    print("\n=== SAPOPLOTTER: CALCULADORA DE METRICAS POR DEGRAU ===")
    print("Dica: Voce pode arrastar os arquivos direto para o terminal!")
    entrada_usuario = input("Digite o caminho dos arquivos separados por virgula:\n> ")
    
    arquivos_para_analisar = [arq for arq in entrada_usuario.split(',') if arq.strip()]
    
    if arquivos_para_analisar:
        print("\nProcessando arquivos...")
        df_metricas = calcular_metricas_por_degrau(arquivos_para_analisar)
        
        if df_metricas is not None:
            print("\nResultados obtidos por patamar:")
            print(df_metricas.to_string(index=False))
            
            nome_saida = inp("\nNome do arquivo para salvar (sem extensao) [Enter para metricas_por_degrau]", "metricas_por_degrau")
            if nome_saida:
                nome_arq = f"{nome_saida}.csv"
                df_metricas.to_csv(nome_arq, index=False)
                print(f"\nSucesso! As metricas fatiadas foram exportadas para: {nome_arq}")
    else:
        print("Nenhum arquivo informado. Voltando ao menu...")
