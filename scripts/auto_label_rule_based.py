import pandas as pd
import numpy as np
import os

# 加载清洗后的数据
df = pd.read_csv('data/processed/cleaned_report_based.csv')
print(f"加载数据：{len(df)} 条")

# 起始分 5.0
score = pd.Series([5.0] * len(df), index=df.index)

# 1. 薪资调整（单位：千元/月）
salary = df['salary_monthly_mid'].fillna(15)
score.loc[salary < 10] -= 1
score.loc[(salary >= 20) & (salary < 30)] += 1
score.loc[salary >= 30] += 2

# 2. 双休
weekend = df['has_weekend'].fillna('否')
score.loc[weekend == '是'] += 1
score.loc[weekend == '否'] -= 1

# 3. 包吃住
meal = df['has_meal_housing'].fillna('否')
score.loc[meal == '是'] += 1

# 4. 加班氛围（>3 扣1分）
overtime = df['overtime_level'].fillna(3)
score.loc[overtime > 3] -= 1

# 5. 通勤时间（>30分钟扣1分）
commute = df['commute_minutes'].fillna(60)
score.loc[commute > 30] -= 1

# 裁剪到 0~10
score = np.clip(score, 0, 10).round(1)

# 构建标签文件
labels = pd.DataFrame({
    'job_id': df.index,
    'friendliness_score': score
})

# 备份原标注文件（如果存在）
output_path = 'data/user_labels/user_labels_report.csv'
backup_path = 'data/user_labels/user_labels_report_backup.csv'
if os.path.exists(output_path):
    print(f"备份原有标注文件到 {backup_path}")
    os.rename(output_path, backup_path)

labels.to_csv(output_path, index=False)
print(f"自动打分完成，已保存到 {output_path}")
print("\n得分统计：")
print(labels['friendliness_score'].describe())
print("\n得分分布：")
print(labels['friendliness_score'].value_counts().sort_index())
