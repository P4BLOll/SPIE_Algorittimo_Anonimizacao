import pandas as pd
import random
from datetime import timedelta
import numpy as np

# Importações exclusivas para deixar o Excel com formatação profissional
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def carregar_dados_originais(filepath):
    """
    Carrega a planilha pulando as 3 primeiras linhas de cabeçalho descritivo
    do arquivo fornecido.
    """
    df = pd.read_excel(filepath, header=3)
    df.dropna(subset=['Início da Menstruação'], inplace=True)
    return df

def anonimizar_dados(df):
    """
    Aplica LGPD para Dados de Saúde:
    - Date Shifting: Perturba as datas originais para impedir reidentificação temporal.
    - Supressão: Remove a coluna 'Observações' por risco de vazamento de identidade.
    """
    df_anon = df.copy()
    
    # Sorteia um número de dias entre -30 e +30 para o Date Shifting
    shift_days = random.randint(-30, 30)
    colunas_data = ['Início da Menstruação', 'Fim da Menstruação', 'Ovulação (previsão)', 'Início Janela Fértil', 'Fim Janela Fértil']
    
    for col in colunas_data:
        # Soma o deslocamento mantendo as diferenças proporcionais exatas
        df_anon[col] = pd.to_datetime(df_anon[col]) + timedelta(days=shift_days)
    
    # Supressão de Texto Livre
    if 'Observações' in df_anon.columns:
        df_anon = df_anon.drop(columns=['Observações'])
        
    df_anon['TIPO_DADO'] = 'Real_Anonimizado'
    return df_anon

def gerar_dados_sinteticos(df_base, qtd_registros):
    """
    Gera novos ciclos menstruais sintéticos extraindo a média e o desvio padrão 
    das durações dos ciclos reais (Data Augmentation).
    """
    # Extrai os sintomas únicos para sortear nos fakes
    sintomas_brutos = df_base['Sintomas Predominantes'].dropna().tolist()
    sintomas_flat = [item.strip() for sublist in sintomas_brutos for item in str(sublist).split(',')]
    sintomas_unicos = list(set(sintomas_flat))
    
    # Calcula Médias e Desvios Padrões da Base
    mean_dur_menst = df_base['Duração da Menstruação (dias)'].mean()
    std_dur_menst = df_base['Duração da Menstruação (dias)'].std()
    
    mean_dur_ciclo = df_base['Duração do Ciclo (dias)'].mean()
    std_dur_ciclo = df_base['Duração do Ciclo (dias)'].std()
    
    dados_sinteticos = []
    
    # Inicia a geração em uma data aleatória recente
    data_atual = pd.to_datetime('2026-01-01') + timedelta(days=random.randint(0, 60))
    
    for i in range(1, qtd_registros + 1):
        # Gera durações baseadas na curva Normal
        duracao_menst = max(3, int(round(np.random.normal(mean_dur_menst, std_dur_menst))))
        duracao_ciclo = max(21, int(round(np.random.normal(mean_dur_ciclo, std_dur_ciclo))))
        
        inicio_menst = data_atual
        fim_menst = inicio_menst + timedelta(days=duracao_menst - 1)
        ovulacao = inicio_menst + timedelta(days=duracao_ciclo - 14)
        inicio_janela = ovulacao - timedelta(days=5)
        fim_janela = ovulacao + timedelta(days=1)
        
        # Seleciona de 1 a 4 sintomas aleatórios coerentes com a base
        sintomas_escolhidos = random.sample(sintomas_unicos, k=min(len(sintomas_unicos), random.randint(1, 4)))
        
        dados_sinteticos.append({
            'Ciclo Nº': f"SINT-{i}",
            'Início da Menstruação': inicio_menst,
            'Fim da Menstruação': fim_menst,
            'Duração da Menstruação (dias)': duracao_menst,
            'Duração do Ciclo (dias)': duracao_ciclo,
            'Ovulação (previsão)': ovulacao,
            'Início Janela Fértil': inicio_janela,
            'Fim Janela Fértil': fim_janela,
            'Sintomas Predominantes': ', '.join(sintomas_escolhidos),
            'TIPO_DADO': 'Sintetico_Gerado'
        })
        
        data_atual = data_atual + timedelta(days=duracao_ciclo)
        
    return pd.DataFrame(dados_sinteticos)

def exportar_excel_formatado(df, nome_arquivo):
    """
    Exporta o DataFrame para Excel aplicando formatação visual completa
    (cabeçalhos, largura de colunas, bordas e alinhamento).
    """
    with pd.ExcelWriter(nome_arquivo, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Ciclos_Anonimizados')
        worksheet = writer.sheets['Ciclos_Anonimizados']
        
        # Define os estilos
        estilo_cabecalho = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
        fonte_cabecalho = Font(color="FFFFFF", bold=True)
        alinhamento_central = Alignment(horizontal="center", vertical="center")
        borda_fina = Border(
            left=Side(style='thin'), right=Side(style='thin'), 
            top=Side(style='thin'), bottom=Side(style='thin')
        )
        
        # 1. Aplica estilo no cabeçalho
        for col_num, _ in enumerate(df.columns.values):
            celula = worksheet.cell(row=1, column=col_num + 1)
            celula.fill = estilo_cabecalho
            celula.font = fonte_cabecalho
            celula.alignment = alinhamento_central
            celula.border = borda_fina
        
        # 2. Ajusta largura das colunas, bordas e formato dos dados
        for col_num, col_name in enumerate(df.columns.values):
            letra_coluna = get_column_letter(col_num + 1)
            
            # Calcula o tamanho ideal da coluna
            tamanho_maximo = max(df[col_name].astype(str).map(len).max(), len(col_name))
            worksheet.column_dimensions[letra_coluna].width = tamanho_maximo + 3
            
            for row_num in range(2, len(df) + 2):
                celula = worksheet.cell(row=row_num, column=col_num + 1)
                celula.border = borda_fina
                
                # Textos à esquerda, números/datas centralizados
                if df[col_name].dtype == 'object':
                    celula.alignment = Alignment(horizontal="left", vertical="center")
                else:
                    celula.alignment = alinhamento_central
                    
                # Formata datas para o formato limpo DD/MM/YYYY
                if pd.api.types.is_datetime64_any_dtype(df[col_name]):
                    celula.number_format = 'DD/MM/YYYY'
                    
        # 3. Congela a primeira linha (Cabeçalho fixo)
        worksheet.freeze_panes = 'A2'

def main():
    arquivo_origem = 'ciclo_menstrual_dados_simulados.xlsx'
    nome_arquivo_saida = 'analise_ciclos_anonimizada_sintetica_2.xlsx'
    
    print("1. Carregando e anonimizando dados...")
    try:
        df_real = carregar_dados_originais(arquivo_origem)
    except FileNotFoundError:
        print(f"Erro: O arquivo '{arquivo_origem}' não foi encontrado na pasta.")
        return
        
    df_real_anon = anonimizar_dados(df_real)
    
    print("2. Gerando Data Augmentation (50 ciclos sintéticos)...")
    df_sintetico = gerar_dados_sinteticos(df_real, qtd_registros=50)
    
    print("3. Unificando base de análise cronologicamente...")
    df_final = pd.concat([df_real_anon, df_sintetico], ignore_index=True)
    df_final = df_final.sort_values(by='Início da Menstruação').reset_index(drop=True)
    
    print("4. Aplicando formatação visual e exportando para Excel...")
    exportar_excel_formatado(df_final, nome_arquivo_saida)
    
    print(f"\n[Sucesso] Planilha formatada gerada: {nome_arquivo_saida}")

if __name__ == "__main__":
    main()