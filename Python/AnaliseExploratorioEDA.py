"""
EL-PRED - Análise Exploratória de Dados (EDA)
Dataset: Dados sintéticos de 50 voos - Barramento 28V CC
Versão: Gráficos individuais

Este script gera gráficos separados para cada análise:
1. Evolução da tensão ao longo dos voos
2. Tensão durante partida
3. Corrente ao longo dos voos
4. Temperatura vs Tensão
5. Corrente vs Tensão
6. Distribuição das medições (Boxplot)
7. Histogramas individuais
8. Tendência com média móvel
9. Análise de degradação por período
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Configuração de estilo
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 11
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.unicode_minus'] = False

# ============================================================
# 1. CARREGAMENTO DO DATASET
# ============================================================
print("="*80)
print("EL-PRED - ANÁLISE EXPLORATÓRIA DE DADOS (EDA)")
print("="*80)
print("\n1. CARREGANDO O DATASET...")

# Carregar os dados
try:
    df = pd.read_excel('elpred_dados_sinteticos.xlsx', sheet_name='Sheet1')
    print("✓ Dataset carregado do arquivo Excel!")
except Exception as e:
    print(f"⚠️ Erro ao carregar Excel: {e}")
    try:
        df = pd.read_csv('elpred_dados_sinteticos.csv')
        print("✓ Dataset carregado do arquivo CSV!")
    except:
        print("❌ Não foi possível carregar os dados.")
        exit()

# Converter coluna Data para datetime se possível
if 'Data' in df.columns:
    try:
        df['Data'] = pd.to_datetime(df['Data'])
        print("✓ Coluna 'Data' convertida para datetime")
    except:
        print("⚠️ Mantendo 'Data' como string")

# Garantir coluna de número de voo
if 'Voo_N' not in df.columns and 'Voo' in df.columns:
    df['Voo_N'] = df['Voo']
elif 'Voo_N' not in df.columns:
    df['Voo_N'] = range(1, len(df) + 1)

print(f"📊 Dataset: {len(df)} voos carregados")
print("="*80)

# ============================================================
# GRÁFICO 1: EVOLUÇÃO DAS TENSÕES (Todas as medições)
# ============================================================
print("\n📊 Gerando Gráfico 1: Evolução das Tensões...")

fig, ax = plt.subplots(figsize=(14, 8))

# Plotar cada tipo de medição
ax.plot(df['Voo_N'], df['Med1_Antes_Partida_V'], 'o-', label='Med1 - Antes da Partida (Vazio)',
        linewidth=2, markersize=8, alpha=0.8, color='#2E86AB')
ax.plot(df['Voo_N'], df['Med2_Barramento_Ligado_V'], 's-', label='Med2 - Barramento Ligado',
        linewidth=2, markersize=8, alpha=0.8, color='#A23B72')
ax.plot(df['Voo_N'], df['Med4_Cruzeiro_V'], '^-', label='Med4 - Em Cruzeiro',
        linewidth=2, markersize=8, alpha=0.8, color='#F18F01')
ax.plot(df['Voo_N'], df['Med5_Pos_Pouso_V'], 'd-', label='Med5 - Pós-Pouso',
        linewidth=2, markersize=8, alpha=0.8, color='#C73E1D')

# Adicionar linha de tendência para tensão de vazio
z = np.polyfit(df['Voo_N'], df['Med1_Antes_Partida_V'], 1)
p = np.poly1d(z)
ax.plot(df['Voo_N'], p(df['Voo_N']), 'r--', linewidth=2.5,
        label=f'Tendência Tensão Vazio: {z[0]:.5f} V/voos')

# Configurações
ax.set_xlabel('Número do Voo', fontsize=12, fontweight='bold')
ax.set_ylabel('Tensão (V)', fontsize=12, fontweight='bold')
ax.set_title('Evolução da Tensão nos Diferentes Momentos do Voo', fontsize=14, fontweight='bold')
ax.legend(loc='best', fontsize=10)
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_xlim(0, len(df) + 1)
ax.set_ylim(24, 29)

# Adicionar anotações
ax.annotate(f'Início: {df["Med1_Antes_Partida_V"].iloc[0]:.2f}V',
            xy=(1, df['Med1_Antes_Partida_V'].iloc[0]),
            xytext=(5, df['Med1_Antes_Partida_V'].iloc[0] + 0.1),
            fontsize=9, color='#2E86AB')
ax.annotate(f'Final: {df["Med1_Antes_Partida_V"].iloc[-1]:.2f}V',
            xy=(len(df), df['Med1_Antes_Partida_V'].iloc[-1]),
            xytext=(len(df)-10, df['Med1_Antes_Partida_V'].iloc[-1] - 0.1),
            fontsize=9, color='#2E86AB')

plt.tight_layout()
plt.savefig('01_evolucao_tensoes.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 01_evolucao_tensoes.png")

# ============================================================
# GRÁFICO 2: TENSÃO DURANTE PARTIDA (Ponto crítico)
# ============================================================
print("📊 Gerando Gráfico 2: Tensão Durante Partida...")

fig, ax = plt.subplots(figsize=(14, 8))

ax.plot(df['Voo_N'], df['Med3_Durante_Partida_V'], '*-', color='#E63946',
        linewidth=2, markersize=10, alpha=0.8, label='Tensão durante partida')

# Linhas de limite
ax.axhline(y=24.5, color='#FFB703', linestyle='--', linewidth=2,
           label='Nível de Atenção (24.5V)')
ax.axhline(y=24.0, color='#D62828', linestyle='--', linewidth=2,
           label='Nível Crítico (24.0V)')

# Destacar pontos abaixo do crítico
critical_points = df[df['Med3_Durante_Partida_V'] < 24.0]
if len(critical_points) > 0:
    ax.scatter(critical_points['Voo_N'], critical_points['Med3_Durante_Partida_V'],
               color='red', s=150, zorder=5, label=f'{len(critical_points)} voos críticos')

# Tendência
z = np.polyfit(df['Voo_N'], df['Med3_Durante_Partida_V'], 1)
p = np.poly1d(z)
ax.plot(df['Voo_N'], p(df['Voo_N']), 'purple', linestyle=':', linewidth=2,
        label=f'Tendência: {z[0]:.5f} V/voos')

ax.set_xlabel('Número do Voo', fontsize=12, fontweight='bold')
ax.set_ylabel('Tensão Mínima na Partida (V)', fontsize=12, fontweight='bold')
ax.set_title('Comportamento da Tensão Durante a Partida do Motor', fontsize=14, fontweight='bold')
ax.legend(loc='best', fontsize=10)
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_xlim(0, len(df) + 1)

plt.tight_layout()
plt.savefig('02_tensao_partida.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 02_tensao_partida.png")

# ============================================================
# GRÁFICO 3: CORRENTE TOTAL AO LONGO DOS VOOS
# ============================================================
print("📊 Gerando Gráfico 3: Corrente Total...")

fig, ax = plt.subplots(figsize=(14, 8))

# Barras coloridas baseadas no valor da corrente
colors = ['#2E86AB' if x < 30 else '#F18F01' if x < 40 else '#D62828' for x in df['Corrente_Total_A']]
bars = ax.bar(df['Voo_N'], df['Corrente_Total_A'], color=colors, alpha=0.7, edgecolor='black', linewidth=0.5)

# Linhas de referência
ax.axhline(y=40, color='#D62828', linestyle='--', linewidth=2, label='Alta Carga (>40A)')
ax.axhline(y=30, color='#F18F01', linestyle='--', linewidth=2, label='Carga Moderada (30-40A)')
ax.axhline(y=20, color='#2E86AB', linestyle='--', linewidth=2, label='Carga Baixa (<20A)')

# Média
avg_current = df['Corrente_Total_A'].mean()
ax.axhline(y=avg_current, color='green', linestyle='-', linewidth=2,
           label=f'Média: {avg_current:.1f}A')

ax.set_xlabel('Número do Voo', fontsize=12, fontweight='bold')
ax.set_ylabel('Corrente Total (A)', fontsize=12, fontweight='bold')
ax.set_title('Variação da Corrente Total em Cada Voo', fontsize=14, fontweight='bold')
ax.legend(loc='best', fontsize=10)
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_xlim(0, len(df) + 1)

# Adicionar legenda das cores
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor='#2E86AB', alpha=0.7, label='Baixa carga (<30A)'),
                   Patch(facecolor='#F18F01', alpha=0.7, label='Carga moderada (30-40A)'),
                   Patch(facecolor='#D62828', alpha=0.7, label='Alta carga (>40A)')]
ax.legend(handles=legend_elements, loc='upper right', fontsize=10)

plt.tight_layout()
plt.savefig('03_corrente_total.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 03_corrente_total.png")

# ============================================================
# GRÁFICO 4: RELAÇÃO TEMPERATURA vs TENSÃO
# ============================================================
print("📊 Gerando Gráfico 4: Temperatura vs Tensão...")

fig, ax = plt.subplots(figsize=(14, 8))

scatter = ax.scatter(df['Temperatura_C'], df['Med4_Cruzeiro_V'],
                    c=df['Voo_N'], cmap='viridis', s=150, alpha=0.7, edgecolors='black', linewidth=1)

# Linha de regressão
slope, intercept, r_value, p_value, std_err = stats.linregress(df['Temperatura_C'], df['Med4_Cruzeiro_V'])
x_line = np.array([df['Temperatura_C'].min(), df['Temperatura_C'].max()])
y_line = intercept + slope * x_line
ax.plot(x_line, y_line, 'r-', linewidth=2.5,
        label=f'Regressão: slope = {slope:.4f} V/°C, R² = {r_value**2:.3f}')

ax.set_xlabel('Temperatura Ambiente (°C)', fontsize=12, fontweight='bold')
ax.set_ylabel('Tensão em Cruzeiro (V)', fontsize=12, fontweight='bold')
ax.set_title('Efeito da Temperatura na Tensão do Barramento', fontsize=14, fontweight='bold')

# Adicionar colorbar
cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label('Número do Voo', fontsize=10)

ax.legend(loc='best', fontsize=10)
ax.grid(True, alpha=0.3, linestyle='--')

# Adicionar anotação com correlação
ax.annotate(f'Correlação: {r_value:.3f}\np-valor: {p_value:.4f}',
            xy=(0.05, 0.95), xycoords='axes fraction', fontsize=10,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))

plt.tight_layout()
plt.savefig('04_temperatura_vs_tensao.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 04_temperatura_vs_tensao.png")

# ============================================================
# GRÁFICO 5: RELAÇÃO CORRENTE vs TENSÃO (Queda Ôhmica)
# ============================================================
print("📊 Gerando Gráfico 5: Corrente vs Tensão...")

fig, ax = plt.subplots(figsize=(14, 8))

scatter = ax.scatter(df['Corrente_Total_A'], df['Med4_Cruzeiro_V'],
                    c=df['Voo_N'], cmap='plasma', s=150, alpha=0.7, edgecolors='black', linewidth=1)

# Linha de regressão
slope, intercept, r_value, p_value, std_err = stats.linregress(df['Corrente_Total_A'], df['Med4_Cruzeiro_V'])
x_line = np.array([df['Corrente_Total_A'].min(), df['Corrente_Total_A'].max()])
y_line = intercept + slope * x_line
ax.plot(x_line, y_line, 'r-', linewidth=2.5,
        label=f'Queda ôhmica: {slope:.4f} V/A, R² = {r_value**2:.3f}')

ax.set_xlabel('Corrente Total (A)', fontsize=12, fontweight='bold')
ax.set_ylabel('Tensão em Cruzeiro (V)', fontsize=12, fontweight='bold')
ax.set_title('Relação Corrente vs Tensão - Efeito da Queda Ôhmica', fontsize=14, fontweight='bold')

cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label('Número do Voo', fontsize=10)

ax.legend(loc='best', fontsize=10)
ax.grid(True, alpha=0.3, linestyle='--')

ax.annotate(f'Correlação: {r_value:.3f}\nQuanto maior a corrente,\nmenor a tensão',
            xy=(0.05, 0.05), xycoords='axes fraction', fontsize=10,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))

plt.tight_layout()
plt.savefig('05_corrente_vs_tensao.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 05_corrente_vs_tensao.png")

# ============================================================
# GRÁFICO 6: BOXPLOT DAS MEDIÇÕES
# ============================================================
print("📊 Gerando Gráfico 6: Boxplot das Medições...")

fig, ax = plt.subplots(figsize=(14, 8))

box_data = [df['Med1_Antes_Partida_V'], df['Med2_Barramento_Ligado_V'],
            df['Med3_Durante_Partida_V'], df['Med4_Cruzeiro_V'], df['Med5_Pos_Pouso_V']]
box_labels = ['Med1\nAntes Partida', 'Med2\nBarramento Ligado',
              'Med3\nDurante Partida', 'Med4\nCruzeiro', 'Med5\nPós-Pouso']

bp = ax.boxplot(box_data, labels=box_labels, patch_artist=True, widths=0.6)

# Colorir as caixas
colors_box = ['#2E86AB', '#A23B72', '#E63946', '#F18F01', '#C73E1D']
for patch, color in zip(bp['boxes'], colors_box):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)

# Adicionar média como pontos vermelhos
for i, data in enumerate(box_data, 1):
    mean_val = np.mean(data)
    ax.plot(i, mean_val, 'r*', markersize=12, label='Média' if i == 1 else "")

ax.set_ylabel('Tensão (V)', fontsize=12, fontweight='bold')
ax.set_title('Distribuição das Medições de Tensão por Momento do Voo', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3, linestyle='--', axis='y')

# Adicionar anotações com estatísticas
for i, data in enumerate(box_data, 1):
    stats_text = f'Mediana: {np.median(data):.2f}V\nMédia: {np.mean(data):.2f}V'
    ax.annotate(stats_text, xy=(i, np.median(data)), xytext=(i+0.1, np.median(data)-0.2),
                fontsize=8, bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.7))

plt.tight_layout()
plt.savefig('06_boxplot_tensoes.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 06_boxplot_tensoes.png")

# ============================================================
# GRÁFICO 7: HISTOGRAMA DA TENSÃO DE VAZIO
# ============================================================
print("📊 Gerando Gráfico 7: Histograma Tensão Vazio...")

fig, ax = plt.subplots(figsize=(14, 8))

n, bins, patches = ax.hist(df['Med1_Antes_Partida_V'], bins=15, edgecolor='black',
                           alpha=0.7, color='#2E86AB')

# Adicionar linhas de média e mediana
mean_val = df['Med1_Antes_Partida_V'].mean()
median_val = df['Med1_Antes_Partida_V'].median()
ax.axvline(mean_val, color='red', linestyle='--', linewidth=2.5, label=f'Média: {mean_val:.3f}V')
ax.axvline(median_val, color='green', linestyle='--', linewidth=2.5, label=f'Mediana: {median_val:.3f}V')

# Adicionar distribuição normal teórica
mu, std = mean_val, df['Med1_Antes_Partida_V'].std()
x = np.linspace(df['Med1_Antes_Partida_V'].min(), df['Med1_Antes_Partida_V'].max(), 100)
y = stats.norm.pdf(x, mu, std) * len(df) * (bins[1] - bins[0])
ax.plot(x, y, 'purple', linewidth=2.5, label='Distribuição Normal Teórica')

ax.set_xlabel('Tensão (V)', fontsize=12, fontweight='bold')
ax.set_ylabel('Frequência', fontsize=12, fontweight='bold')
ax.set_title('Distribuição da Tensão de Vazio (Med1)', fontsize=14, fontweight='bold')
ax.legend(loc='best', fontsize=10)
ax.grid(True, alpha=0.3, linestyle='--', axis='y')

# Adicionar estatísticas
stats_text = f'Desvio Padrão: {std:.3f}V\nAssimetria: {df["Med1_Antes_Partida_V"].skew():.3f}\nCurtose: {df["Med1_Antes_Partida_V"].kurtosis():.3f}'
ax.annotate(stats_text, xy=(0.05, 0.95), xycoords='axes fraction', fontsize=10,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))

plt.tight_layout()
plt.savefig('07_histograma_tensao_vazio.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 07_histograma_tensao_vazio.png")

# ============================================================
# GRÁFICO 8: TENDÊNCIA COM MÉDIA MÓVEL
# ============================================================
print("📊 Gerando Gráfico 8: Tendência com Média Móvel...")

fig, ax = plt.subplots(figsize=(14, 8))

window = 5
df['Med1_MA'] = df['Med1_Antes_Partida_V'].rolling(window=window).mean()
df['Med4_MA'] = df['Med4_Cruzeiro_V'].rolling(window=window).mean()

# Dados brutos (transparentes)
ax.plot(df['Voo_N'], df['Med1_Antes_Partida_V'], 'o', alpha=0.3,
        label='Dados brutos - Vazio', markersize=6, color='#2E86AB')
ax.plot(df['Voo_N'], df['Med4_Cruzeiro_V'], 's', alpha=0.3,
        label='Dados brutos - Cruzeiro', markersize=6, color='#F18F01')

# Médias móveis (destacadas)
ax.plot(df['Voo_N'], df['Med1_MA'], 'b-', linewidth=3,
        label=f'Média móvel (window={window}) - Tensão Vazio', color='#1D3557')
ax.plot(df['Voo_N'], df['Med4_MA'], 'orange', linewidth=3,
        label=f'Média móvel (window={window}) - Tensão Cruzeiro')

# Linhas de tendência
z1 = np.polyfit(df['Voo_N'][window-1:], df['Med1_MA'][window-1:].dropna(), 1)
p1 = np.poly1d(z1)
ax.plot(df['Voo_N'][window-1:], p1(df['Voo_N'][window-1:]), 'b--', linewidth=2,
        label=f'Tendência Vazio: {z1[0]:.5f} V/voos')

ax.set_xlabel('Número do Voo', fontsize=12, fontweight='bold')
ax.set_ylabel('Tensão (V)', fontsize=12, fontweight='bold')
ax.set_title(f'Tendência Suavizada - Média Móvel de {window} Voos', fontsize=14, fontweight='bold')
ax.legend(loc='best', fontsize=10)
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_xlim(0, len(df) + 1)

plt.tight_layout()
plt.savefig('08_tendencia_media_movel.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 08_tendencia_media_movel.png")

# ============================================================
# GRÁFICO 9: MATRIZ DE CORRELAÇÃO (Heatmap)
# ============================================================
print("📊 Gerando Gráfico 9: Matriz de Correlação...")

fig, ax = plt.subplots(figsize=(12, 10))

# Selecionar colunas para correlação
cols_corr = ['Med1_Antes_Partida_V', 'Med2_Barramento_Ligado_V', 'Med3_Durante_Partida_V',
             'Med4_Cruzeiro_V', 'Med5_Pos_Pouso_V', 'Corrente_Total_A', 'Temperatura_C']
corr_matrix = df[cols_corr].corr()

# Criar heatmap
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0,
            square=True, linewidths=2, cbar_kws={'shrink': 0.8, 'label': 'Correlação'},
            fmt='.3f', annot_kws={'size': 10}, ax=ax)

ax.set_title('Matriz de Correlação entre Variáveis do Sistema Elétrico',
             fontsize=14, fontweight='bold', pad=20)

plt.tight_layout()
plt.savefig('09_matriz_correlacao.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 09_matriz_correlacao.png")

# ============================================================
# GRÁFICO 10: ANÁLISE DE DEGRADAÇÃO POR PERÍODO
# ============================================================
print("📊 Gerando Gráfico 10: Análise de Degradação por Período...")

fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))

# Dividir em 5 períodos
n_periods = 5
period_size = len(df) // n_periods
periods = []
for i in range(n_periods):
    start = i * period_size
    end = (i + 1) * period_size if i < n_periods - 1 else len(df)
    periods.append(df.iloc[start:end])

period_names = ['Período 1\n(Início)', 'Período 2', 'Período 3', 'Período 4', 'Período 5\n(Final)']

# Gráfico: Média da tensão vazio por período
means_vazio = [p['Med1_Antes_Partida_V'].mean() for p in periods]
stds_vazio = [p['Med1_Antes_Partida_V'].std() for p in periods]
ax1.bar(period_names, means_vazio, yerr=stds_vazio, capsize=5, color='#2E86AB', alpha=0.7)
ax1.set_ylabel('Tensão Média (V)', fontsize=11)
ax1.set_title('Tensão de Vazio por Período', fontsize=12, fontweight='bold')
ax1.grid(True, alpha=0.3, axis='y')

# Gráfico: Média da tensão cruzeiro por período
means_cruzeiro = [p['Med4_Cruzeiro_V'].mean() for p in periods]
stds_cruzeiro = [p['Med4_Cruzeiro_V'].std() for p in periods]
ax2.bar(period_names, means_cruzeiro, yerr=stds_cruzeiro, capsize=5, color='#F18F01', alpha=0.7)
ax2.set_ylabel('Tensão Média (V)', fontsize=11)
ax2.set_title('Tensão em Cruzeiro por Período', fontsize=12, fontweight='bold')
ax2.grid(True, alpha=0.3, axis='y')

# Gráfico: Queda total acumulada
queda_acumulada = [df['Med1_Antes_Partida_V'].iloc[0] - p['Med1_Antes_Partida_V'].mean() for p in periods]
ax3.plot(period_names, queda_acumulada, 'o-', linewidth=2, markersize=10, color='#D62828')
ax3.fill_between(range(len(period_names)), 0, queda_acumulada, alpha=0.3, color='#D62828')
ax3.set_ylabel('Queda Acumulada (V)', fontsize=11)
ax3.set_title('Degradação Acumulada da Tensão de Vazio', fontsize=12, fontweight='bold')
ax3.grid(True, alpha=0.3)

# Gráfico: Corrente média por período
means_current = [p['Corrente_Total_A'].mean() for p in periods]
ax4.bar(period_names, means_current, color='#A23B72', alpha=0.7)
ax4.axhline(y=df['Corrente_Total_A'].mean(), color='green', linestyle='--', label=f'Média Geral: {df["Corrente_Total_A"].mean():.1f}A')
ax4.set_ylabel('Corrente Média (A)', fontsize=11)
ax4.set_title('Corrente Média por Período', fontsize=12, fontweight='bold')
ax4.legend()
ax4.grid(True, alpha=0.3, axis='y')

plt.suptitle('Análise de Degradação por Período - EL-PRED', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('10_degradacao_por_periodo.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 10_degradacao_por_periodo.png")

# ============================================================
# GRÁFICO 11: PONTOS CRÍTICOS E ALERTAS
# ============================================================
print("📊 Gerando Gráfico 11: Pontos Críticos e Alertas...")

fig, ax = plt.subplots(figsize=(14, 8))

# Plotar tensão de cruzeiro
ax.plot(df['Voo_N'], df['Med4_Cruzeiro_V'], 'o-', label='Tensão em Cruzeiro',
        linewidth=2, markersize=8, alpha=0.7, color='#F18F01')

# Linhas de limite
ax.axhline(y=27.0, color='#FFB703', linestyle='--', linewidth=2, label='Nível de Atenção (27.0V)')
ax.axhline(y=26.5, color='#D62828', linestyle='--', linewidth=2, label='Nível Crítico (26.5V)')

# Destacar pontos de atenção e críticos
atencao = df[df['Med4_Cruzeiro_V'] < 27.0]
critico = df[df['Med4_Cruzeiro_V'] < 26.5]

if len(atencao) > 0:
    ax.scatter(atencao['Voo_N'], atencao['Med4_Cruzeiro_V'],
               color='orange', s=200, zorder=5, marker='^',
               label=f'{len(atencao)} voos em atenção')
if len(critico) > 0:
    ax.scatter(critico['Voo_N'], critico['Med4_Cruzeiro_V'],
               color='red', s=250, zorder=5, marker='v',
               label=f'{len(critico)} voos críticos')

# Tendência
z = np.polyfit(df['Voo_N'], df['Med4_Cruzeiro_V'], 1)
p = np.poly1d(z)
ax.plot(df['Voo_N'], p(df['Voo_N']), 'purple', linestyle=':', linewidth=2.5,
        label=f'Tendência: {z[0]:.5f} V/voos')

# Marcar primeiro voo crítico
if len(critico) > 0:
    first_critical = critico.iloc[0]
    ax.annotate(f'Primeiro voo crítico!\nVoo {first_critical["Voo_N"]}',
                xy=(first_critical['Voo_N'], first_critical['Med4_Cruzeiro_V']),
                xytext=(first_critical['Voo_N'] + 5, first_critical['Med4_Cruzeiro_V'] - 0.3),
                fontsize=10, fontweight='bold', color='red',
                arrowprops=dict(arrowstyle='->', color='red', lw=2))

ax.set_xlabel('Número do Voo', fontsize=12, fontweight='bold')
ax.set_ylabel('Tensão em Cruzeiro (V)', fontsize=12, fontweight='bold')
ax.set_title('Identificação de Pontos Críticos e Alertas Preditivos', fontsize=14, fontweight='bold')
ax.legend(loc='best', fontsize=10)
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_xlim(0, len(df) + 1)

plt.tight_layout()
plt.savefig('11_pontos_criticos_alertas.png', dpi=150, bbox_inches='tight')
plt.close()
print("✓ Salvo: 11_pontos_criticos_alertas.png")

print("\n" + "="*80)
print("✅ ANÁLISE CONCLUÍDA!")
print("="*80)
print("\n📁 GRÁFICOS GERADOS (11 arquivos):")
print("  1. 01_evolucao_tensoes.png")
print("  2. 02_tensao_partida.png")
print("  3. 03_corrente_total.png")
print("  4. 04_temperatura_vs_tensao.png")
print("  5. 05_corrente_vs_tensao.png")
print("  6. 06_boxplot_tensoes.png")
print("  7. 07_histograma_tensao_vazio.png")
print("  8. 08_tendencia_media_movel.png")
print("  9. 09_matriz_correlacao.png")
print(" 10. 10_degradacao_por_periodo.png")
print(" 11. 11_pontos_criticos_alertas.png")
print("\n📊 Cada gráfico foi salvo individualmente para melhor visualização.")
print("   Os gráficos podem ser abertos separadamente para análise detalhada.")
print("\n🔜 Próximo passo: Implementar modelo preditivo com estes dados")