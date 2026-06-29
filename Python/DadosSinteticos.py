"""
EL-PRED - Simulador de Dados Sintéticos de Queda de Tensão e Corrente
Projeto: Análise Preditiva em Sistemas Elétricos de Aeronaves
Versão: 1.0 (Somente dados - sem gráficos)
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# ============================================
# CONFIGURAÇÕES DO SIMULADOR
# ============================================

NUM_VOOS = 50  # Número de voos a simular (mínimo 20, recomendado 50)
DATA_INICIO = datetime(2024, 3, 1)  # Data do primeiro voo
TAXA_DEGRADACAO = -0.008  # Queda de tensão por voo (Volts/voo)
RUIDO_MEDICAO = 0.05  # Ruído aleatório (erro humano/instrumento)

# Tensão base para cada momento (conforme Quadro 2 do HTML)
PERFIL_TENSAO = {
    'M1_antes_partida': 28.1,      # Tensão a vazio (bateria descansada)
    'M2_barramento_ligado': 27.8,   # Barramento ligado sem cargas grandes
    'M3_durante_partida': 25.2,     # Queda momentânea durante partida
    'M4_cruzeiro': 27.9,            # Tensão estável em regime
    'M5_pos_pouso': 27.5            # Tensão final após pouso
}

# Faixas para corrente e temperatura
CORRENTE_TOTAL = {'min': 15, 'max': 45, 'media': 28}
TEMPERATURA = {'min': 15, 'max': 35, 'media': 25}

# Efeitos físicos
EFEITO_CORRENTE_NA_TENSAO = -0.008  # Volts por Ampère
EFEITO_TEMPERATURA_NA_TENSAO = -0.002  # Volts por °C acima de 25°C


# ============================================
# FUNÇÃO DE SIMULAÇÃO
# ============================================

def gerar_tensao(momento, voo_num, corrente, temperatura):
    """
    Gera tensão realista considerando degradação, carga, temperatura e ruído
    """
    # Tensão base com degradação progressiva
    tensao_base = PERFIL_TENSAO[momento] + (TAXA_DEGRADACAO * voo_num)
    
    # Ajuste pela corrente (maior corrente = maior queda)
    corrente_desvio = corrente - CORRENTE_TOTAL['media']
    tensao_base += corrente_desvio * EFEITO_CORRENTE_NA_TENSAO
    
    # Ajuste pela temperatura (mais quente = maior queda)
    temp_desvio = temperatura - 25
    tensao_base += temp_desvio * EFEITO_TEMPERATURA_NA_TENSAO
    
    # Ruído aleatório (erro de medição)
    tensao_base += np.random.normal(0, RUIDO_MEDICAO)
    
    return round(tensao_base, 3)


def gerar_dados_voos(num_voos):
    """
    Gera DataFrame completo com todos os voos
    """
    dados = []
    
    for voo in range(1, num_voos + 1):
        # Data do voo
        data = DATA_INICIO + timedelta(days=voo-1)
        
        # Gerar corrente e temperatura
        corrente_total = round(np.random.uniform(CORRENTE_TOTAL['min'], CORRENTE_TOTAL['max']), 1)
        temperatura = round(np.random.uniform(TEMPERATURA['min'], TEMPERATURA['max']), 1)
        
        # Gerar observações realistas
        observacoes = ""
        if corrente_total > 40:
            observacoes = "Alta carga ativada (faróis/bombas)"
        elif temperatura > 32:
            observacoes = "Temperatura elevada"
        elif np.random.random() < 0.05:  # 5% de chance
            observacoes = "Medição com ruído anormal"
        
        # Gerar as 5 medições de tensão
        m1 = gerar_tensao('M1_antes_partida', voo, corrente_total, temperatura)
        m2 = gerar_tensao('M2_barramento_ligado', voo, corrente_total, temperatura)
        m3 = gerar_tensao('M3_durante_partida', voo, corrente_total, temperatura)
        m4 = gerar_tensao('M4_cruzeiro', voo, corrente_total, temperatura)
        m5 = gerar_tensao('M5_pos_pouso', voo, corrente_total, temperatura)
        
        # Armazenar
        dados.append({
            'Data': data.strftime('%Y-%m-%d'),
            'Voo_N': voo,
            'Med1_Antes_Partida_V': m1,
            'Med2_Barramento_Ligado_V': m2,
            'Med3_Durante_Partida_V': m3,
            'Med4_Cruzeiro_V': m4,
            'Med5_Pos_Pouso_V': m5,
            'Corrente_Total_A': corrente_total,
            'Temperatura_C': temperatura,
            'Observacoes': observacoes
        })
    
    return pd.DataFrame(dados)


# ============================================
# EXECUÇÃO PRINCIPAL
# ============================================

print("=" * 70)
print("EL-PRED - Gerador de Dados Sintéticos")
print(f"Simulando {NUM_VOOS} voos conforme protocolo do projeto")
print("=" * 70)

# Gerar dados
df = gerar_dados_voos(NUM_VOOS)

# Mostrar primeiros registros
print("\n✅ PRIMEIROS 5 VOOS:")
print(df.head().to_string(index=False))

print("\n✅ ÚLTIMOS 5 VOOS:")
print(df.tail().to_string(index=False))

# Salvar arquivos
df.to_csv('elpred_dados_sinteticos.csv', index=False, encoding='utf-8-sig')
df.to_excel('elpred_dados_sinteticos.xlsx', index=False, engine='openpyxl')

print(f"\n💾 Arquivos salvos:")
print(f"   • elpred_dados_sinteticos.csv")
print(f"   • elpred_dados_sinteticos.xlsx")

# Estatísticas rápidas
print("\n📊 RESUMO ESTATÍSTICO:")
print(f"   Tensão inicial (vazio): {df['Med1_Antes_Partida_V'].iloc[0]:.3f} V")
print(f"   Tensão final (vazio): {df['Med1_Antes_Partida_V'].iloc[-1]:.3f} V")
print(f"   Queda total detectada: {(df['Med1_Antes_Partida_V'].iloc[0] - df['Med1_Antes_Partida_V'].iloc[-1]):.3f} V")
print(f"   Tensão média cruzeiro: {df['Med4_Cruzeiro_V'].mean():.3f} ± {df['Med4_Cruzeiro_V'].std():.3f} V")
print(f"   Corrente média: {df['Corrente_Total_A'].mean():.1f} ± {df['Corrente_Total_A'].std():.1f} A")
print(f"   Temperatura média: {df['Temperatura_C'].mean():.1f} ± {df['Temperatura_C'].std():.1f} °C")

print("\n✨ CONCLUÍDO! Dados prontos para análise preditiva.")
print("=" * 70)