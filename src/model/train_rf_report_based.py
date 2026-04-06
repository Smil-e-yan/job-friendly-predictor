import pandas as pd
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error
import joblib

df = pd.read_csv('data/processed/cleaned_report_based.csv')
labels = pd.read_csv('data/user_labels/user_labels_report.csv')
df = df.reset_index().rename(columns={'index': 'job_id'})
df = df.merge(labels, on='job_id', how='inner')
print(f"标注数据总量: {len(df)} 条")

feature_cols = ['skill_count', 'salary_monthly_mid', 'company_type_enc', 
                'commute_score', 'has_weekend_enc', 'has_meal_housing_enc', 'overtime_level',
                'is_high_salary', 'is_high_skill']
X = df[feature_cols]
y = df['friendliness_score']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

print(f"训练集 R²: {r2_score(y_train, model.predict(X_train)):.4f}")
print(f"测试集 R²: {r2_score(y_test, model.predict(X_test)):.4f}")
print(f"测试集 MAE: {mean_absolute_error(y_test, model.predict(X_test)):.2f}")

importance = pd.DataFrame({'feature': feature_cols, 'importance': model.feature_importances_})
print("\n特征重要性:")
print(importance.sort_values('importance', ascending=False))

os.makedirs('models', exist_ok=True)
joblib.dump(model, 'models/job_predictor_rf.pkl')
print("随机森林模型已保存")
