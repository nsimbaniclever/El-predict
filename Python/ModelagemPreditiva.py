"""
EL-PRED - Modelagem Preditiva
Parte 4: Implementação e comparação de modelos preditivos

Objetivo: Prever a tensão do barramento 28V CC em voos futuros
baseado em dados históricos (50 voos simulados).

Modelos implementados:
- Regressão Linear (baseline)
- Random Forest Regressor
- Gradient Boosting Regressor
- XGBoost Regressor
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
import warnings

warnings.filterwarnings('ignore')

# Configuração de estilo
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 11

print("=" * 80)
print("EL-PRED - MODELAGEM PREDITIVA")
print("Previsão de Tensão do Barramento 28V CC")
print("=" * 80)

# ============================================================
# 1. CARREGAMENTO DOS DADOS
# ============================================================
print("\n📂 1. CARREGANDO DADOS...")

# Tentar carregar do Excel processado
try:
    df = pd.read_excel('elpred_dados_processados_EDA.xlsx')
    print("   ✓ Dados carregados do arquivo Excel")
except:
    try:
        df = pd.read_csv('elpred_dados_processados_EDA.csv')
        print("   ✓ Dados carregados do arquivo CSV")
    except:
        print("   ❌ Arquivo não encontrado. Verifique o nome do arquivo.")
        exit()

print(f"   📊 Dataset: {len(df)} voos")
print(f"   📋 Colunas disponíveis: {list(df.columns)}")

# ============================================================
# 2. PREPARAÇÃO DOS DADOS PARA MODELAGEM
# ============================================================
print("\n🔧 2. PREPARAÇÃO DOS DADOS...")

# Garantir que Voo_N seja numérico
if 'Voo_N' in df.columns:
    df['Voo_N'] = pd.to_numeric(df['Voo_N'], errors='coerce')

# Criar features (variáveis preditoras)
# Usaremos dados anteriores para prever o futuro

# Feature 1: Tensão de vazio do voo anterior (lag 1)
df['Med1_lag1'] = df['Med1_Antes_Partida_V'].shift(1)

# Feature 2: Tensão de cruzeiro do voo anterior
df['Med4_lag1'] = df['Med4_Cruzeiro_V'].shift(1)

# Feature 3: Média móvel dos últimos 3 voos (tensão vazio)
df['Med1_MA3'] = df['Med1_Antes_Partida_V'].rolling(window=3).mean()

# Feature 4: Média móvel dos últimos 5 voos (tensão cruzeiro)
df['Med4_MA5'] = df['Med4_Cruzeiro_V'].rolling(window=5).mean()

# Feature 5: Tendência linear (número do voo ao quadrado para capturar não-linearidade)
df['Voo_N_sq'] = df['Voo_N'] ** 2

# Feature 6: Corrente média dos últimos 3 voos
df['Corrente_MA3'] = df['Corrente_Total_A'].rolling(window=3).mean()

# Feature 7: Temperatura média dos últimos 3 voos
df['Temp_MA3'] = df['Temperatura_C'].rolling(window=3).mean()

# Feature 8: Queda de tensão do voo anterior
df['Queda_lag1'] = df['Queda_Vazio_Cruzeiro'].shift(1)

# Feature 9: Degradação acumulada até o voo anterior
df['Degradacao_lag1'] = df['Degradacao_Acumulada'].shift(1)

# Remover linhas com NaN (primeiros voos sem histórico)
df_model = df.dropna().copy()
df_model = df_model.reset_index(drop=True)

print(f"   ✓ Dados preparados: {len(df_model)} voos disponíveis para modelagem")
print(f"   📋 Features criadas: {[col for col in df_model.columns if 'lag' in col or 'MA' in col or 'sq' in col]}")

# ============================================================
# 3. DEFINIÇÃO DAS VARIÁVEIS
# ============================================================
print("\n🎯 3. DEFININDO VARIÁVEIS...")

# Alvo (target): O que queremos prever
# Opção 1: Prever a tensão de vazio do próximo voo
target_col = 'Med1_Antes_Partida_V'
target_name = 'Tensão de Vazio'

# Features (preditoras)
feature_cols = [
    'Voo_N',  # Número do voo (tendência temporal)
    'Voo_N_sq',  # Tendência não-linear
    'Corrente_Total_A',  # Corrente atual
    'Temperatura_C',  # Temperatura atual
    'Med1_lag1',  # Tensão vazio do voo anterior
    'Med4_lag1',  # Tensão cruzeiro do voo anterior
    'Med1_MA3',  # Média móvel tensão vazio
    'Med4_MA5',  # Média móvel tensão cruzeiro
    'Corrente_MA3',  # Média móvel corrente
    'Temp_MA3',  # Média móvel temperatura
    'Queda_lag1',  # Queda do voo anterior
    'Degradacao_lag1'  # Degradação acumulada
]

X = df_model[feature_cols]
y = df_model[target_col]

print(f"   🎯 Target: {target_name}")
print(f"   📊 Features: {len(feature_cols)} variáveis")
print(f"   📈 Tamanho da amostra: {len(X)} voos")

# ============================================================
# 4. DIVISÃO TREINO/TESTE
# ============================================================
print("\n✂️ 4. DIVIDINDO DADOS (TREINO/TESTE)...")

# Divisão cronológica (respeitando ordem temporal - mais realista)
train_size = int(0.7 * len(X))  # 70% para treino
test_size = len(X) - train_size  # 30% para teste

X_train = X.iloc[:train_size]
X_test = X.iloc[train_size:]
y_train = y.iloc[:train_size]
y_test = y.iloc[train_size:]

print(f"   📚 Treino: {len(X_train)} voos (voos 1 a {train_size + 4})")  # +4 por causa dos lags
print(f"   🧪 Teste: {len(X_test)} voos (voos {train_size + 5} a {len(X) + 4})")

# Padronização (opcional, útil para alguns modelos)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ============================================================
# 5. MODELOS PREDITIVOS
# ============================================================
print("\n🤖 5. TREINANDO MODELOS...")

results = {}
predictions = {}

# 5.1 Regressão Linear (Baseline)
print("\n   📈 5.1 Regressão Linear...")
lr = LinearRegression()
lr.fit(X_train, y_train)
y_pred_lr = lr.predict(X_test)
results['Regressão Linear'] = {
    'mae': mean_absolute_error(y_test, y_pred_lr),
    'rmse': np.sqrt(mean_squared_error(y_test, y_pred_lr)),
    'r2': r2_score(y_test, y_pred_lr)
}
predictions['Regressão Linear'] = y_pred_lr
print(f"       MAE: {results['Regressão Linear']['mae']:.4f} V")
print(f"       RMSE: {results['Regressão Linear']['rmse']:.4f} V")
print(f"       R²: {results['Regressão Linear']['r2']:.4f}")

# 5.2 Random Forest Regressor
print("\n   🌲 5.2 Random Forest Regressor...")
rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
y_pred_rf = rf.predict(X_test)
results['Random Forest'] = {
    'mae': mean_absolute_error(y_test, y_pred_rf),
    'rmse': np.sqrt(mean_squared_error(y_test, y_pred_rf)),
    'r2': r2_score(y_test, y_pred_rf)
}
predictions['Random Forest'] = y_pred_rf
print(f"       MAE: {results['Random Forest']['mae']:.4f} V")
print(f"       RMSE: {results['Random Forest']['rmse']:.4f} V")
print(f"       R²: {results['Random Forest']['r2']:.4f}")

# 5.3 Gradient Boosting Regressor
print("\n   🚀 5.3 Gradient Boosting Regressor...")
gb = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
gb.fit(X_train, y_train)
y_pred_gb = gb.predict(X_test)
results['Gradient Boosting'] = {
    'mae': mean_absolute_error(y_test, y_pred_gb),
    'rmse': np.sqrt(mean_squared_error(y_test, y_pred_gb)),
    'r2': r2_score(y_test, y_pred_gb)
}
predictions['Gradient Boosting'] = y_pred_gb
print(f"       MAE: {results['Gradient Boosting']['mae']:.4f} V")
print(f"       RMSE: {results['Gradient Boosting']['rmse']:.4f} V")
print(f"       R²: {results['Gradient Boosting']['r2']:.4f}")

# 5.4 XGBoost Regressor (requer instalação: pip install xgboost)
print("\n   ⚡ 5.4 XGBoost Regressor...")
try:
    from xgboost import XGBRegressor

    xgb = XGBRegressor(n_estimators=100, learning_rate=0.1, random_state=42, verbosity=0)
    xgb.fit(X_train, y_train)
    y_pred_xgb = xgb.predict(X_test)
    results['XGBoost'] = {
        'mae': mean_absolute_error(y_test, y_pred_xgb),
        'rmse': np.sqrt(mean_squared_error(y_test, y_pred_xgb)),
        'r2': r2_score(y_test, y_pred_xgb)
    }
    predictions['XGBoost'] = y_pred_xgb
    print(f"       MAE: {results['XGBoost']['mae']:.4f} V")
    print(f"       RMSE: {results['XGBoost']['rmse']:.4f} V")
    print(f"       R²: {results['XGBoost']['r2']:.4f}")
except ImportError:
    print("       ⚠️ XGBoost não instalado. Pule este modelo.")
    results['XGBoost'] = {'mae': None, 'rmse': None, 'r2': None, 'error': 'Não instalado'}

# ============================================================
# 6. COMPARAÇÃO DOS MODELOS
# ============================================================
print("\n📊 6. COMPARAÇÃO DOS MODELOS...")

# Criar dataframe de comparação
comparison_df = pd.DataFrame(results).T
comparison_df = comparison_df[comparison_df['mae'].notna()]
comparison_df = comparison_df.sort_values('mae')

print("\n   📋 Ranking de modelos (menor MAE = melhor):")
print(comparison_df.to_string())

# Melhor modelo
best_model_name = comparison_df.index[0]
print(f"\n   🏆 MELHOR MODELO: {best_model_name}")
print(f"      MAE: {comparison_df.loc[best_model_name, 'mae']:.4f} V")
print(f"      RMSE: {comparison_df.loc[best_model_name, 'rmse']:.4f} V")
print(f"      R²: {comparison_df.loc[best_model_name, 'r2']:.4f}")

# ============================================================
# 7. GRÁFICO: PREVISÕES vs REAL
# ============================================================
print("\n📈 7. GERANDO GRÁFICOS...")

# Obter o melhor modelo treinado
if best_model_name == 'Regressão Linear':
    best_model = lr
    best_pred = y_pred_lr
elif best_model_name == 'Random Forest':
    best_model = rf
    best_pred = y_pred_rf
elif best_model_name == 'Gradient Boosting':
    best_model = gb
    best_pred = y_pred_gb
else:
    best_model = xgb
    best_pred = y_pred_xgb

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# Gráfico 1: Previsão vs Real (melhor modelo)
ax = axes[0, 0]
ax.scatter(y_test, best_pred, alpha=0.7, s=100, c='#2E86AB', edgecolors='black')
ax.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
ax.set_xlabel('Valor Real (V)', fontsize=12)
ax.set_ylabel('Valor Previsto (V)', fontsize=12)
ax.set_title(
    f'{best_model_name} - Previsão vs Real\nMAE: {comparison_df.loc[best_model_name, "mae"]:.4f}V | R²: {comparison_df.loc[best_model_name, "r2"]:.4f}',
    fontsize=12)
ax.grid(True, alpha=0.3)

# Gráfico 2: Comparação de MAE entre modelos
ax = axes[0, 1]
models = comparison_df.index
mae_values = comparison_df['mae'].values
colors_bar = ['#2E86AB' if m != best_model_name else '#D62828' for m in models]
bars = ax.bar(models, mae_values, color=colors_bar, edgecolor='black')
ax.set_ylabel('MAE (V)', fontsize=12)
ax.set_title('Comparação de Erro Absoluto Médio (MAE)', fontsize=12)
ax.set_xticklabels(models, rotation=45, ha='right')
for bar, val in zip(bars, mae_values):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.001, f'{val:.4f}', ha='center', va='bottom',
            fontsize=9)
ax.grid(True, alpha=0.3, axis='y')

# Gráfico 3: Evolução temporal - Real vs Previsões
ax = axes[1, 0]
test_indices = df_model.index[train_size:len(X)]
ax.plot(test_indices, y_test, 'o-', label='Valor Real', linewidth=2, markersize=8, color='#2E86AB')
ax.plot(test_indices, best_pred, 's-', label=f'Previsto ({best_model_name})', linewidth=2, markersize=8,
        color='#D62828')
ax.set_xlabel('Número do Voo', fontsize=12)
ax.set_ylabel('Tensão de Vazio (V)', fontsize=12)
ax.set_title('Evolução Temporal - Real vs Previsões', fontsize=12)
ax.legend()
ax.grid(True, alpha=0.3)

# Gráfico 4: Erros de previsão (resíduos)
ax = axes[1, 1]
residuals = y_test - best_pred
ax.scatter(best_pred, residuals, alpha=0.7, s=100, c='#A23B72', edgecolors='black')
ax.axhline(y=0, color='r', linestyle='--', lw=2)
ax.set_xlabel('Valor Previsto (V)', fontsize=12)
ax.set_ylabel('Resíduo (V) - Real - Previsto', fontsize=12)
ax.set_title('Análise de Resíduos', fontsize=12)
ax.grid(True, alpha=0.3)

# Adicionar estatísticas dos resíduos
res_mean = residuals.mean()
res_std = residuals.std()
ax.annotate(f'Média dos resíduos: {res_mean:.4f}V\nDesvio padrão: {res_std:.4f}V',
            xy=(0.05, 0.95), xycoords='axes fraction', fontsize=10,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))

plt.suptitle('EL-PRED - Modelagem Preditiva - Análise dos Resultados', fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('04_modelagem_preditiva_resultados.png', dpi=150, bbox_inches='tight')
plt.close()
print("   ✓ Salvo: 04_modelagem_preditiva_resultados.png")

# ============================================================
# 8. IMPORTÂNCIA DAS FEATURES (Random Forest)
# ============================================================
print("\n🔍 8. ANÁLISE DE IMPORTÂNCIA DAS FEATURES...")

fig, ax = plt.subplots(figsize=(12, 8))

# Usar Random Forest para importância das features
rf_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': rf.feature_importances_
}).sort_values('importance', ascending=True)

colors_imp = plt.cm.RdYlGn_r(rf_importance['importance'] / rf_importance['importance'].max())
ax.barh(rf_importance['feature'], rf_importance['importance'], color=colors_imp, edgecolor='black')
ax.set_xlabel('Importância', fontsize=12)
ax.set_title('Importância das Features - Random Forest', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3, axis='x')

plt.tight_layout()
plt.savefig('04_feature_importance.png', dpi=150, bbox_inches='tight')
plt.close()
print("   ✓ Salvo: 04_feature_importance.png")
print("\n   📊 Top 3 features mais importantes:")
for i, row in rf_importance.tail(3).iterrows():
    print(f"      - {row['feature']}: {row['importance']:.4f}")

# ============================================================
# 9. PREVISÃO PARA PRÓXIMOS VOOS
# ============================================================
print("\n🔮 9. PREVISÃO PARA PRÓXIMOS VOOS...")

# Prever os próximos 20 voos
n_future = 20
last_voo = df['Voo_N'].max()
last_row = df.iloc[-1].copy()

future_predictions = []
future_features = []

current_row = last_row.copy()

for i in range(1, n_future + 1):
    future_voo = last_voo + i

    # Criar features para o voo futuro
    future_feat = {
        'Voo_N': future_voo,
        'Voo_N_sq': future_voo ** 2,
        'Corrente_Total_A': np.random.normal(30, 9),  # Simular variação
        'Temperatura_C': np.random.normal(25, 5),  # Simular variação
        'Med1_lag1': current_row['Med1_Antes_Partida_V'],
        'Med4_lag1': current_row['Med4_Cruzeiro_V'],
        'Med1_MA3': current_row.get('Med1_MA3', current_row['Med1_Antes_Partida_V']),
        'Med4_MA5': current_row.get('Med4_MA5', current_row['Med4_Cruzeiro_V']),
        'Corrente_MA3': current_row.get('Corrente_MA3', current_row['Corrente_Total_A']),
        'Temp_MA3': current_row.get('Temp_MA3', current_row['Temperatura_C']),
        'Queda_lag1': current_row.get('Queda_Vazio_Cruzeiro', 0.2),
        'Degradacao_lag1': current_row.get('Degradacao_Acumulada', 0)
    }

    # Converter para DataFrame
    future_df = pd.DataFrame([future_feat])

    # Prever usando o melhor modelo
    if best_model_name == 'Regressão Linear':
        pred = best_model.predict(future_df)[0]
    else:
        # Para modelos baseados em árvore, usar os dados sem escalar
        pred = best_model.predict(future_df)[0]

    # Armazenar
    future_predictions.append({
        'Voo': future_voo,
        'Tensão_Prevista': pred,
        'Corrente': future_feat['Corrente_Total_A'],
        'Temperatura': future_feat['Temperatura_C']
    })

    # Atualizar current_row para o próximo voo (simular degradação)
    current_row = current_row.copy()
    current_row['Med1_Antes_Partida_V'] = pred
    current_row['Degradacao_Acumulada'] = last_row['Degradacao_Acumulada'] + (last_row['Med1_Antes_Partida_V'] - pred)

future_df = pd.DataFrame(future_predictions)

print(f"\n   📊 Previsões para os próximos {n_future} voos:")
print(future_df.head(10).to_string())

# Identificar quando atinge níveis críticos
critical_threshold = 27.0  # Nível de atenção
danger_threshold = 26.5  # Nível crítico

critical_voo = None
danger_voo = None

for _, row in future_df.iterrows():
    if critical_voo is None and row['Tensão_Prevista'] < critical_threshold:
        critical_voo = row['Voo']
    if danger_voo is None and row['Tensão_Prevista'] < danger_threshold:
        danger_voo = row['Voo']

print(f"\n   ⚠️ PREVISÃO DE ALERTAS:")
if critical_voo:
    print(f"      🟡 Nível de atenção (27.0V) será atingido no voo {critical_voo}")
else:
    print(f"      🟢 Nenhum voo atingirá nível de atenção nos próximos {n_future} voos")

if danger_voo:
    print(f"      🔴 Nível crítico (26.5V) será atingido no voo {danger_voo}")
else:
    print(f"      🟢 Nenhum voo atingirá nível crítico nos próximos {n_future} voos")

# ============================================================
# 10. GRÁFICO: PREVISÃO FUTURA
# ============================================================
print("\n📈 10. GERANDO GRÁFICO DE PREVISÃO FUTURA...")

fig, ax = plt.subplots(figsize=(14, 8))

# Dados históricos
historical_indices = df['Voo_N'].values
historical_values = df['Med1_Antes_Partida_V'].values
ax.plot(historical_indices, historical_values, 'o-', label='Dados Históricos (Real)',
        linewidth=2, markersize=6, color='#2E86AB')

# Previsões futuras
future_indices = future_df['Voo'].values
future_values = future_df['Tensão_Prevista'].values
ax.plot(future_indices, future_values, 's-', label=f'Previsões - {best_model_name}',
        linewidth=2, markersize=8, color='#D62828')

# Linhas de limite
ax.axhline(y=critical_threshold, color='#FFB703', linestyle='--', linewidth=2,
           label=f'Nível de Atenção ({critical_threshold}V)')
ax.axhline(y=danger_threshold, color='#D62828', linestyle='--', linewidth=2,
           label=f'Nível Crítico ({danger_threshold}V)')

# Sombra para a região de previsão
ax.axvspan(historical_indices[-1], future_indices[-1], alpha=0.1, color='gray', label='Região de Previsão')

# Marcar pontos críticos previstos
if critical_voo:
    critical_pred = future_df[future_df['Voo'] == critical_voo]['Tensão_Prevista'].values[0]
    ax.scatter(critical_voo, critical_pred, color='orange', s=200, zorder=5, marker='^',
               edgecolors='black', label=f'Previsto: Atenção (voo {critical_voo})')
if danger_voo:
    danger_pred = future_df[future_df['Voo'] == danger_voo]['Tensão_Prevista'].values[0]
    ax.scatter(danger_voo, danger_pred, color='red', s=250, zorder=5, marker='v',
               edgecolors='black', label=f'Previsto: Crítico (voo {danger_voo})')

ax.set_xlabel('Número do Voo', fontsize=12, fontweight='bold')
ax.set_ylabel('Tensão de Vazio (V)', fontsize=12, fontweight='bold')
ax.set_title(
    f'EL-PRED - Previsão de Tensão para os Próximos {n_future} Voos\nModelo: {best_model_name} | MAE: {comparison_df.loc[best_model_name, "mae"]:.4f}V',
    fontsize=14, fontweight='bold')
ax.legend(loc='best', fontsize=10)
ax.grid(True, alpha=0.3, linestyle='--')
ax.set_xlim(0, future_indices[-1] + 2)

plt.tight_layout()
plt.savefig('04_previsao_futura.png', dpi=150, bbox_inches='tight')
plt.close()
print("   ✓ Salvo: 04_previsao_futura.png")

# ============================================================
# 11. EXPORTAÇÃO DOS RESULTADOS
# ============================================================
print("\n💾 11. EXPORTANDO RESULTADOS...")

# Salvar previsões futuras
future_df.to_excel('04_previsoes_futuras.xlsx', index=False)
print("   ✓ Salvo: 04_previsoes_futuras.xlsx")

# Salvar comparação de modelos
comparison_df.to_excel('04_comparacao_modelos.xlsx')
print("   ✓ Salvo: 04_comparacao_modelos.xlsx")

# Salvar importância das features
rf_importance.to_excel('04_feature_importance.xlsx', index=False)
print("   ✓ Salvo: 04_feature_importance.xlsx")

# ============================================================
# 12. RESUMO FINAL
# ============================================================
print("\n" + "=" * 80)
print("✅ MODELAGEM PREDITIVA CONCLUÍDA!")
print("=" * 80)

print("\n📊 RESUMO DOS RESULTADOS:")
print(f"   🏆 Melhor modelo: {best_model_name}")
print(f"   📈 MAE (Erro médio absoluto): {comparison_df.loc[best_model_name, 'mae']:.4f} V")
print(f"   📉 RMSE: {comparison_df.loc[best_model_name, 'rmse']:.4f} V")
print(f"   🎯 R² (Coeficiente de determinação): {comparison_df.loc[best_model_name, 'r2']:.4f}")

print("\n🔮 PREVISÕES FUTURAS:")
print(
    f"   🟡 Nível de atenção (27.0V): {'Voo ' + str(critical_voo) if critical_voo else 'Não atingido nos próximos ' + str(n_future) + ' voos'}")
print(
    f"   🔴 Nível crítico (26.5V): {'Voo ' + str(danger_voo) if danger_voo else 'Não atingido nos próximos ' + str(n_future) + ' voos'}")

print("\n📁 ARQUIVOS GERADOS:")
print("   📊 04_modelagem_preditiva_resultados.png - Gráficos comparativos")
print("   📊 04_feature_importance.png - Importância das variáveis")
print("   📊 04_previsao_futura.png - Previsão para próximos voos")
print("   📄 04_previsoes_futuras.xlsx - Tabela de previsões")
print("   📄 04_comparacao_modelos.xlsx - Comparação de modelos")
print("   📄 04_feature_importance.xlsx - Importância das features")

print("\n💡 INTERPRETAÇÃO DOS RESULTADOS:")
print(f"   • O erro médio do modelo é de {comparison_df.loc[best_model_name, 'mae']:.4f}V")
if comparison_df.loc[best_model_name, 'r2'] > 0.85:
    print("   • O modelo explica mais de 85% da variabilidade dos dados (Excelente!)")
elif comparison_df.loc[best_model_name, 'r2'] > 0.70:
    print("   • O modelo explica mais de 70% da variabilidade dos dados (Bom)")
else:
    print("   • O modelo tem margem para melhoria com mais dados ou features adicionais")

print("\n🔜 PRÓXIMO PASSO: Validação do Modelo (Parte 5)")
print("=" * 80)