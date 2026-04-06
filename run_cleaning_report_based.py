import pandas as pd
import numpy as np
import os
import random

# 读取数据
df = pd.read_csv('data/raw/report_based_jobs.csv')
print(f"原始数据: {len(df)} 条")

# 1. 添加通勤时间（基于薪资随机生成，后续可替换为真实API）
# 薪资越高通勤时间可能稍长，但整体控制在20-90分钟
np.random.seed(42)
df['commute_minutes'] = df['salary_monthly_mid'].apply(
    lambda x: int(np.clip(np.random.normal(x * 1.5, 15), 20, 90))
)
df['commute_score'] = df['commute_minutes'].apply(
    lambda x: max(0, 10 - (x - 30) / 6)
)

# 2. 编码分类变量
weekend_map = {'是': 1, '否': 0}
meal_map = {'是': 2, '部分': 1, '否': 0}
type_map = {'国企/央企': 4, '上市公司': 3, '外企': 2, '民营企业': 1, '其他': 0}

df['has_weekend_enc'] = df['has_weekend'].map(weekend_map).fillna(0)
df['has_meal_housing_enc'] = df['has_meal_housing'].map(meal_map).fillna(0)
df['company_type_enc'] = df['company_type'].map(type_map).fillna(0)

# 3. 派生特征
df['is_high_salary'] = (df['salary_monthly_mid'] > 20).astype(int)
df['is_high_skill'] = (df['skill_count'] >= 3).astype(int)

# 4. 保存清洗后的数据
os.makedirs('data/processed', exist_ok=True)
output_path = 'data/processed/cleaned_report_based.csv'
df.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f"✅ 清洗完成，保存至 {output_path}")
print(f"\n可用特征: skill_count, salary_monthly_mid, company_type_enc, commute_score, "
      f"has_weekend_enc, has_meal_housing_enc, overtime_level, is_high_salary, is_high_skill")
print(f"通勤时间范围: {df['commute_minutes'].min()}~{df['commute_minutes'].max()} 分钟")
