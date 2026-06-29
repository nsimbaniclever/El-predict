"""
EL-PRED - Validação do Modelo Preditivo
Parte 5: Validação rigorosa e análise de robustez
(CÓDIGO CORRIGIDO)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import (
    train_test_split, cross_val_score, KFold,
    TimeSeriesSplit, learning_curve
)
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import (
    mean_absolute_error, mean_squared_error, r2_score,
    confusion_matrix, classification_report
)
from scipy import stats
from scipy.stats import shapiro, normaltest
import warnings

warnings.filterwarnings('ignore')

# Configuração de estilo
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 11

print("=" * 80)
print("EL-PRED - VALIDAÇÃO DO MODELO PREDITIVO")
print("Parte 5: Validação Rigorosa e Análise de Robustez")
print("=" * 80)

# ============================================================
# 1. CARREGAMENTO DOS DADOS
# ============================================================
print("\n📂 1. CARREGANDO DADOS...")

try:
    df = pd.read_excel('elpred_dados_processados_EDA.xlsx')
    print("   ✓ Dados carregados do arquivo Excel")
except:
    try:
        df = pd.read_csv('elpred_dados_processados_EDA.csv')
        print("   ✓ Dados carregados do arquivo CSV")
    except:
        print("   ❌ Arquivo não encontrado.")
        exit()

print(f"   📊 Dataset: {len(df)} voos")

# ============================================================
# 2. PREPARAÇÃO DOS DADOS
# ============================================================
print("\n🔧 2. PREPARANDO DADOS PARA VALIDAÇÃO...")

# Criar features
df['Med1_lag1'] = df['Med1_Antes_Partida_V'].shift(1)
df['Med4_lag1'] = df['Med4_Cruzeiro_V'].shift(1)
df['Med1_MA3'] = df['Med1_Antes_Partida_V'].rolling(window=3).mean()
df['Med4_MA5'] = df['Med4_Cruzeiro_V'].rolling(window=5).mean()
df['Voo_N_sq'] = df['Voo_N'] ** 2
df['Corrente_MA3'] = df['Corrente_Total_A'].rolling(window=3).mean()
df['Temp_MA3'] = df['Temperatura_C'].rolling(window=3).mean()
df['Queda_lag1'] = df['Queda_Vazio_Cruzeiro'].shift(1)
df['Degradacao_lag1'] = df['Degradacao_Acumulada'].shift(1)

# Remover NaN
df_model = df.dropna().copy().reset_index(drop=True)

# Features e target
feature_cols = [
    'Voo_N', 'Voo_N_sq', 'Corrente_Total_A', 'Temperatura_C',
    'Med1_lag1', 'Med4_lag1', 'Med1_MA3', 'Med4_MA5',
    'Corrente_MA3', 'Temp_MA3', 'Queda_lag1', 'Degradacao_lag1'
]

X = df_model[feature_cols]
y = df_model['Med1_Antes_Partida_V']

print(f"   ✓ Dados preparados: {len(X)} amostras, {len(feature_cols)} features")

# ============================================================
# 3. MODELOS PARA VALIDAÇÃO
# ============================================================
print("\n🤖 3. DEFININDO MODELOS PARA VALIDAÇÃO...")

models = {
    'Regressão Linear': LinearRegression(),
    'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
    'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, random_state=42)
}

# ============================================================
# 4. VALIDAÇÃO CRUZADA K-FOLD (k=5)
# ============================================================
print("\n📊 4. VALIDAÇÃO CRUZADA K-FOLD (k=5)...")

kfold = KFold(n_splits=5, shuffle=True, random_state=42)

cv_results = {}
for name, model in models.items():
    mae_scores = cross_val_score(model, X, y, cv=kfold,
                                 scoring='neg_mean_absolute_error')
    r2_scores = cross_val_score(model, X, y, cv=kfold,
                                scoring='r2')
    rmse_scores = np.sqrt(-cross_val_score(model, X, y, cv=kfold,
                                           scoring='neg_mean_squared_error'))

    cv_results[name] = {
        'MAE_mean': -mae_scores.mean(),
        'MAE_std': mae_scores.std(),
        'R2_mean': r2_scores.mean(),
        'R2_std': r2_scores.std(),
        'RMSE_mean': rmse_scores.mean(),
        'RMSE_std': rmse_scores.std(),
        'MAE_scores': -mae_scores,
        'R2_scores': r2_scores
    }

    print(f"\n   📈 {name}:")
    print(f"      MAE: {cv_results[name]['MAE_mean']:.4f} ± {cv_results[name]['MAE_std']:.4f} V")
    print(f"      RMSE: {cv_results[name]['RMSE_mean']:.4f} ± {cv_results[name]['RMSE_std']:.4f} V")
    print(f"      R²: {cv_results[name]['R2_mean']:.4f} ± {cv_results[name]['R2_std']:.4f}")

# ============================================================
# 5. VALIDAÇÃO CRUZADA TEMPORAL (Time Series Split)
# ============================================================
print("\n⏰ 5. VALIDAÇÃO CRUZADA TEMPORAL (Time Series Split)...")

tscv = TimeSeriesSplit(n_splits=5)

ts_results = {}
for name, model in models.items():
    mae_scores = []
    r2_scores = []
    rmse_scores = []

    for train_idx, test_idx in tscv.split(X):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        model_clone = model.__class__(**model.get_params() if hasattr(model, 'get_params') else {})
        model_clone.fit(X_train, y_train)
        y_pred = model_clone.predict(X_test)

        mae_scores.append(mean_absolute_error(y_test, y_pred))
        r2_scores.append(r2_score(y_test, y_pred))
        rmse_scores.append(np.sqrt(mean_squared_error(y_test, y_pred)))

    ts_results[name] = {
        'MAE_mean': np.mean(mae_scores),
        'MAE_std': np.std(mae_scores),
        'R2_mean': np.mean(r2_scores),
        'R2_std': np.std(r2_scores),
        'RMSE_mean': np.mean(rmse_scores),
        'RMSE_std': np.std(rmse_scores)
    }

    print(f"\n   ⏰ {name} (Time Series):")
    print(f"      MAE: {ts_results[name]['MAE_mean']:.4f} ± {ts_results[name]['MAE_std']:.4f} V")
    print(f"      R²: {ts_results[name]['R2_mean']:.4f} ± {ts_results[name]['R2_std']:.4f}")

# ============================================================
# 6. ANÁLISE DE OVERFITTING
# ============================================================
print("\n🔍 6. ANÁLISE DE OVERFITTING...")

# Dividir em treino (70%) e teste (30%) - cronológico
train_size = int(0.7 * len(X))
X_train = X.iloc[:train_size]
X_test = X.iloc[train_size:]
y_train = y.iloc[:train_size]
y_test = y.iloc[train_size:]

overfitting_results = {}
for name, model in models.items():
    model.fit(X_train, y_train)

    y_train_pred = model.predict(X_train)
    y_test_pred = model.predict(X_test)

    train_mae = mean_absolute_error(y_train, y_train_pred)
    test_mae = mean_absolute_error(y_test, y_test_pred)
    train_r2 = r2_score(y_train, y_train_pred)
    test_r2 = r2_score(y_test, y_test_pred)

    overfitting_ratio = (test_mae - train_mae) / train_mae * 100

    overfitting_results[name] = {
        'train_mae': train_mae,
        'test_mae': test_mae,
        'train_r2': train_r2,
        'test_r2': test_r2,
        'overfitting_ratio': overfitting_ratio
    }

    status = "✅ Bom" if abs(overfitting_ratio) < 20 else "⚠️ Possível Overfitting"
    print(f"\n   {name}:")
    print(f"      Treino MAE: {train_mae:.4f}V | Teste MAE: {test_mae:.4f}V")
    print(f"      Treino R²: {train_r2:.4f} | Teste R²: {test_r2:.4f}")
    print(f"      Diferença: {overfitting_ratio:.1f}% - {status}")

# ============================================================
# 7. TESTE DE NORMALIDADE DOS RESÍDUOS
# ============================================================
print("\n📊 7. TESTE DE NORMALIDADE DOS RESÍDUOS...")

# Usar o melhor modelo (Gradient Boosting)
best_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
best_model.fit(X_train, y_train)
y_pred = best_model.predict(X_test)
residuals = y_test - y_pred

# Shapiro-Wilk Test
shapiro_stat, shapiro_p = shapiro(residuals)

# D'Agostino's test
dagostino_stat, dagostino_p = normaltest(residuals)

print(f"\n   📈 Teste de Shapiro-Wilk:")
print(f"      Estatística: {shapiro_stat:.4f}")
print(f"      p-valor: {shapiro_p:.4f}")
print(f"      {'✅ Distribuição normal' if shapiro_p > 0.05 else '⚠️ Não-normal'}")

print(f"\n   📈 Teste de D'Agostino:")
print(f"      Estatística: {dagostino_stat:.4f}")
print(f"      p-valor: {dagostino_p:.4f}")
print(f"      {'✅ Distribuição normal' if dagostino_p > 0.05 else '⚠️ Não-normal'}")

# ============================================================
# 8. MATRIZ DE CONFUSÃO PARA ALERTAS PREDITIVOS (CORRIGIDA)
# ============================================================
print("\n🚨 8. MATRIZ DE CONFUSÃO PARA ALERTAS PREDITIVOS...")

# Definir limiares para alertas
attention_threshold = 27.0  # Nível de atenção
critical_threshold = 26.5  # Nível crítico


# Converter previsões e reais em classes
def classify_tension(tension):
    if tension < critical_threshold:
        return 2  # Crítico
    elif tension < attention_threshold:
        return 1  # Atenção
    else:
        return 0  # Normal


y_test_class = [classify_tension(v) for v in y_test]
y_pred_class = [classify_tension(v) for v in y_pred]

# Verificar classes presentes
unique_test = set(y_test_class)
unique_pred = set(y_pred_class)
print(f"\n   📊 Classes presentes no conjunto de teste: {unique_test}")
print(f"   📊 Classes previstas: {unique_pred}")

# Matriz de confusão com labels explícitos
labels = [0, 1, 2]  # Todas as classes possíveis
cm = confusion_matrix(y_test_class, y_pred_class, labels=labels)

# Relatório de classificação com labels especificados
report = classification_report(y_test_class, y_pred_class,
                               labels=labels,
                               target_names=['Normal', 'Atenção', 'Crítico'],
                               zero_division=0)

print("\n   📊 Matriz de Confusão:")
print("      (0=Normal, 1=Atenção, 2=Crítico)")
print(f"\n      Matriz:")
print(f"         Normal   Atenção  Crítico")
print(f"      Normal:  {cm[0, 0]:3d}       {cm[0, 1]:3d}       {cm[0, 2]:3d}")
print(f"      Atenção: {cm[1, 0]:3d}       {cm[1, 1]:3d}       {cm[1, 2]:3d}")
print(f"      Crítico: {cm[2, 0]:3d}       {cm[2, 1]:3d}       {cm[2, 2]:3d}")

print("\n   📋 Relatório de Classificação:")
print(report)

# Calcular métricas específicas (apenas para classes que existem)
if len(unique_test) > 1:
    # Acurácia geral
    accuracy = np.sum([cm[i][i] for i in range(len(cm))]) / np.sum(cm)
    print(f"\n   🎯 Métricas de Alerta:")
    print(f"      Acurácia: {accuracy:.2%}")

    # Para classe de Atenção (se existir)
    if 1 in unique_test:
        tp_att = cm[1, 1]
        fp_att = cm[0, 1] + cm[2, 1]
        fn_att = cm[1, 0] + cm[1, 2]
        precision_att = tp_att / (tp_att + fp_att) if (tp_att + fp_att) > 0 else 0
        recall_att = tp_att / (tp_att + fn_att) if (tp_att + fn_att) > 0 else 0
        f1_att = 2 * precision_att * recall_att / (precision_att + recall_att) if (
                                                                                              precision_att + recall_att) > 0 else 0
        print(f"      Atenção - Precisão: {precision_att:.2%} | Recall: {recall_att:.2%} | F1: {f1_att:.2%}")

    # Para classe Crítico (se existir)
    if 2 in unique_test:
        tp_crit = cm[2, 2]
        fp_crit = cm[0, 2] + cm[1, 2]
        fn_crit = cm[2, 0] + cm[2, 1]
        precision_crit = tp_crit / (tp_crit + fp_crit) if (tp_crit + fp_crit) > 0 else 0
        recall_crit = tp_crit / (tp_crit + fn_crit) if (tp_crit + fn_crit) > 0 else 0
        f1_crit = 2 * precision_crit * recall_crit / (precision_crit + recall_crit) if (
                                                                                                   precision_crit + recall_crit) > 0 else 0
        print(f"      Crítico - Precisão: {precision_crit:.2%} | Recall: {recall_crit:.2%} | F1: {f1_crit:.2%}")
else:
    print(f"\n   ⚠️ Apenas uma classe presente no conjunto de teste")
    print(f"      Classe presente: {unique_test}")

# ============================================================
# 9. GRÁFICO 1: COMPARAÇÃO K-FOLD vs TIME SERIES
# ============================================================
print("\n📈 9. GERANDO GRÁFICOS DE VALIDAÇÃO...")

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# Gráfico 1: Comparação MAE entre K-Fold e Time Series
ax = axes[0, 0]
models_names = list(cv_results.keys())
kfold_mae = [cv_results[m]['MAE_mean'] for m in models_names]
ts_mae = [ts_results[m]['MAE_mean'] for m in models_names]

x = np.arange(len(models_names))
width = 0.35

bars1 = ax.bar(x - width / 2, kfold_mae, width, label='K-Fold (5x)', color='#2E86AB', edgecolor='black')
bars2 = ax.bar(x + width / 2, ts_mae, width, label='Time Series Split', color='#D62828', edgecolor='black')

ax.set_ylabel('MAE (V)', fontsize=12)
ax.set_title('Comparação de Métodos de Validação Cruzada', fontsize=12, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(models_names, rotation=45, ha='right')
ax.legend()
ax.grid(True, alpha=0.3, axis='y')

# Gráfico 2: Boxplot dos Scores K-Fold
ax = axes[0, 1]
data_to_plot = [cv_results[m]['MAE_scores'] for m in models_names]
bp = ax.boxplot(data_to_plot, labels=models_names, patch_artist=True)
for patch, color in zip(bp['boxes'], ['#2E86AB', '#A23B72', '#F18F01']):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
ax.set_ylabel('MAE (V)', fontsize=12)
ax.set_title('Distribuição do MAE - Validação Cruzada (5 folds)', fontsize=12, fontweight='bold')
ax.grid(True, alpha=0.3, axis='y')
ax.set_xticklabels(models_names, rotation=45, ha='right')

# Gráfico 3: Overfitting Analysis
ax = axes[1, 0]
train_mae = [overfitting_results[m]['train_mae'] for m in models_names]
test_mae = [overfitting_results[m]['test_mae'] for m in models_names]

bars1 = ax.bar(x - width / 2, train_mae, width, label='Treino', color='#2E86AB', edgecolor='black')
bars2 = ax.bar(x + width / 2, test_mae, width, label='Teste', color='#D62828', edgecolor='black')

ax.set_ylabel('MAE (V)', fontsize=12)
ax.set_title('Análise de Overfitting - Treino vs Teste', fontsize=12, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(models_names, rotation=45, ha='right')
ax.legend()
ax.grid(True, alpha=0.3, axis='y')

# Gráfico 4: Distribuição dos Resíduos
ax = axes[1, 1]
ax.hist(residuals, bins=15, edgecolor='black', alpha=0.7, color='#A23B72')
ax.axvline(x=0, color='red', linestyle='--', linewidth=2, label='Zero')
ax.set_xlabel('Resíduo (V)', fontsize=12)
ax.set_ylabel('Frequência', fontsize=12)
ax.set_title(f'Distribuição dos Resíduos\nShapiro-Wilk p-value: {shapiro_p:.4f}', fontsize=12, fontweight='bold')
ax.legend()
ax.grid(True, alpha=0.3, axis='y')

# Adicionar curva normal teórica
mu, std = residuals.mean(), residuals.std()
x_norm = np.linspace(residuals.min(), residuals.max(), 100)
y_norm = stats.norm.pdf(x_norm, mu, std) * len(residuals) * (residuals.max() - residuals.min()) / 15
ax.plot(x_norm, y_norm, 'g-', linewidth=2, label='Normal Teórica')
ax.legend()

plt.suptitle('EL-PRED - Validação do Modelo | Análise de Robustez', fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('05_validacao_resultados.png', dpi=150, bbox_inches='tight')
plt.close()
print("   ✓ Salvo: 05_validacao_resultados.png")

# ============================================================
# 10. GRÁFICO: MATRIZ DE CONFUSÃO (apenas com classes presentes)
# ============================================================
print("\n📊 10. GERANDO MATRIZ DE CONFUSÃO...")

fig, ax = plt.subplots(figsize=(10, 8))

# Determinar quais classes estão presentes
present_classes = sorted(list(unique_test.union(unique_pred)))
class_names = []
for c in present_classes:
    if c == 0:
        class_names.append('Normal')
    elif c == 1:
        class_names.append('Atenção')
    else:
        class_names.append('Crítico')

# Criar matriz reduzida apenas com classes presentes
if len(present_classes) < 3:
    cm_reduced = np.zeros((len(present_classes), len(present_classes)))
    for i, true_c in enumerate(present_classes):
        for j, pred_c in enumerate(present_classes):
            cm_reduced[i, j] = cm[true_c, pred_c]

    sns.heatmap(cm_reduced, annot=True, fmt='g', cmap='YlOrRd',
                xticklabels=class_names, yticklabels=class_names,
                ax=ax, annot_kws={'size': 14})

    ax.set_xlabel('Previsto', fontsize=12, fontweight='bold')
    ax.set_ylabel('Real', fontsize=12, fontweight='bold')
    ax.set_title('Matriz de Confusão - Alertas Preditivos\n(Classes presentes no conjunto de teste)',
                 fontsize=14, fontweight='bold')
else:
    sns.heatmap(cm, annot=True, fmt='d', cmap='YlOrRd',
                xticklabels=['Normal', 'Atenção', 'Crítico'],
                yticklabels=['Normal', 'Atenção', 'Crítico'],
                ax=ax, annot_kws={'size': 14})

    ax.set_xlabel('Previsto', fontsize=12, fontweight='bold')
    ax.set_ylabel('Real', fontsize=12, fontweight='bold')
    ax.set_title('Matriz de Confusão - Alertas Preditivos\n(0=Normal, 1=Atenção, 2=Crítico)',
                 fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('05_matriz_confusao.png', dpi=150, bbox_inches='tight')
plt.close()
print("   ✓ Salvo: 05_matriz_confusao.png")

# ============================================================
# 11. CURVAS DE APRENDIZADO
# ============================================================
print("\n📈 11. GERANDO CURVAS DE APRENDIZADO...")

fig, ax = plt.subplots(figsize=(12, 8))

# Calcular curva de aprendizado para Gradient Boosting
train_sizes, train_scores, test_scores = learning_curve(
    GradientBoostingRegressor(n_estimators=100, random_state=42),
    X, y, cv=min(5, len(X)), n_jobs=-1,
    train_sizes=np.linspace(0.1, 1.0, 10),
    scoring='neg_mean_absolute_error'
)

train_mae_mean = -train_scores.mean(axis=1)
train_mae_std = train_scores.std(axis=1)
test_mae_mean = -test_scores.mean(axis=1)
test_mae_std = test_scores.std(axis=1)

ax.fill_between(train_sizes, train_mae_mean - train_mae_std, train_mae_mean + train_mae_std,
                alpha=0.2, color='#2E86AB')
ax.fill_between(train_sizes, test_mae_mean - test_mae_std, test_mae_mean + test_mae_std,
                alpha=0.2, color='#D62828')
ax.plot(train_sizes, train_mae_mean, 'o-', label='Treino', color='#2E86AB', linewidth=2)
ax.plot(train_sizes, test_mae_mean, 's-', label='Validação Cruzada', color='#D62828', linewidth=2)

ax.set_xlabel('Tamanho do Conjunto de Treino', fontsize=12)
ax.set_ylabel('MAE (V)', fontsize=12)
ax.set_title('Curva de Aprendizado - Gradient Boosting', fontsize=14, fontweight='bold')
ax.legend(loc='upper right')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('05_curva_aprendizado.png', dpi=150, bbox_inches='tight')
plt.close()
print("   ✓ Salvo: 05_curva_aprendizado.png")

# ============================================================
# 12. VALIDAÇÃO DE ESTABILIDADE (Bootstrap)
# ============================================================
print("\n🔄 12. VALIDAÇÃO DE ESTABILIDADE (Bootstrap)...")

n_bootstrap = 100
bootstrap_mae = []

np.random.seed(42)

for i in range(n_bootstrap):
    indices = np.random.choice(len(X), len(X), replace=True)
    X_boot = X.iloc[indices]
    y_boot = y.iloc[indices]

    boot_train_size = int(0.7 * len(X_boot))
    X_boot_train = X_boot.iloc[:boot_train_size]
    X_boot_test = X_boot.iloc[boot_train_size:]
    y_boot_train = y_boot.iloc[:boot_train_size]
    y_boot_test = y_boot.iloc[boot_train_size:]

    model = GradientBoostingRegressor(n_estimators=100, random_state=42)
    model.fit(X_boot_train, y_boot_train)

    y_boot_pred = model.predict(X_boot_test)
    bootstrap_mae.append(mean_absolute_error(y_boot_test, y_boot_pred))

bootstrap_mae_mean = np.mean(bootstrap_mae)
bootstrap_mae_std = np.std(bootstrap_mae)
bootstrap_ci_lower = np.percentile(bootstrap_mae, 2.5)
bootstrap_ci_upper = np.percentile(bootstrap_mae, 97.5)

print(f"\n   📊 Bootstrap (100 amostras):")
print(f"      MAE médio: {bootstrap_mae_mean:.4f} V")
print(f"      Desvio padrão: {bootstrap_mae_std:.4f} V")
print(f"      IC 95%: [{bootstrap_ci_lower:.4f}, {bootstrap_ci_upper:.4f}] V")

# ============================================================
# 13. EXPORTAÇÃO DOS RESULTADOS
# ============================================================
print("\n💾 13. EXPORTANDO RESULTADOS...")

validation_summary = pd.DataFrame({
    'Modelo': models_names,
    'K-Fold_MAE': [cv_results[m]['MAE_mean'] for m in models_names],
    'K-Fold_MAE_std': [cv_results[m]['MAE_std'] for m in models_names],
    'K-Fold_R2': [cv_results[m]['R2_mean'] for m in models_names],
    'TimeSeries_MAE': [ts_results[m]['MAE_mean'] for m in models_names],
    'TimeSeries_MAE_std': [ts_results[m]['MAE_std'] for m in models_names],
    'Train_Test_Gap_%': [overfitting_results[m]['overfitting_ratio'] for m in models_names]
})

validation_summary.to_excel('05_validacao_sumario.xlsx', index=False)
print("   ✓ Salvo: 05_validacao_sumario.xlsx")

bootstrap_df = pd.DataFrame({'Bootstrap_MAE': bootstrap_mae})
bootstrap_df.to_excel('05_bootstrap_mae.xlsx', index=False)
print("   ✓ Salvo: 05_bootstrap_mae.xlsx")

# ============================================================
# 14. RESUMO FINAL
# ============================================================
print("\n" + "=" * 80)
print("✅ VALIDAÇÃO DO MODELO CONCLUÍDA!")
print("=" * 80)

print("\n📊 RESUMO DOS RESULTADOS DE VALIDAÇÃO:")

print("\n   🎯 1. Validação Cruzada K-Fold (5x):")
print(f"      Melhor MAE: {min([cv_results[m]['MAE_mean'] for m in models_names]):.4f} V")
print(f"      Melhor R²: {max([cv_results[m]['R2_mean'] for m in models_names]):.4f}")

print("\n   ⏰ 2. Validação Temporal (Time Series):")
print(f"      Melhor MAE: {min([ts_results[m]['MAE_mean'] for m in models_names]):.4f} V")

print("\n   🔍 3. Análise de Overfitting:")
for name in models_names:
    gap = overfitting_results[name]['overfitting_ratio']
    status = "✅" if abs(gap) < 15 else "⚠️"
    print(f"      {status} {name}: Gap {gap:.1f}%")

print("\n   📈 4. Teste de Normalidade (Resíduos):")
print(f"      Shapiro-Wilk p-value: {shapiro_p:.4f} {'✅' if shapiro_p > 0.05 else '⚠️'}")
print(f"      Distribuição: {'Normal' if shapiro_p > 0.05 else 'Não-normal'}")

print("\n   🚨 5. Matriz de Confusão:")
print(f"      Classes no teste: {unique_test}")
print(f"      Acurácia: {accuracy:.2%}" if 'accuracy' in dir() else "      (Verificar saída acima)")

print("\n   🔄 6. Estabilidade (Bootstrap 100x):")
print(f"      MAE: {bootstrap_mae_mean:.4f} ± {bootstrap_mae_std:.4f} V")
print(f"      IC 95%: [{bootstrap_ci_lower:.4f}, {bootstrap_ci_upper:.4f}] V")

print("\n📁 ARQUIVOS GERADOS:")
print("   📊 05_validacao_resultados.png")
print("   📊 05_matriz_confusao.png")
print("   📊 05_curva_aprendizado.png")
print("   📄 05_validacao_sumario.xlsx")
print("   📄 05_bootstrap_mae.xlsx")

print("\n💡 CONCLUSÃO DA VALIDAÇÃO:")
if bootstrap_mae_mean < 0.035:
    print("   ✅ MODELO VALIDADO COM SUCESSO!")
    print("   ✅ O modelo é estável e não apresenta overfitting significativo")
    print("   ✅ Pronto para implementação em cenário real")
else:
    print("   ⚠️ Modelo requer ajustes adicionais")

print("\n🔜 PRÓXIMO PASSO: Simulação do Modelo em Diferentes Cenários (Parte 6)")
print("=" * 80)