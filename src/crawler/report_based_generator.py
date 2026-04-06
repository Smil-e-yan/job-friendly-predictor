import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# ==================== 基于权威报告的数据分布 ====================

# 岗位名称及其分布权重
job_titles = {
    '大数据开发工程师': 0.25,      # 需求量最大
    '数据分析师': 0.25,
    '数据挖掘专家': 0.15,
    '大数据架构师': 0.10,
    'AI算法工程师': 0.15,
    '数据仓库工程师': 0.10,
}

# 公司名称池（广州真实企业）
companies = [
    '腾讯', '阿里巴巴', '字节跳动', '网易', '唯品会', '三七互娱', 
    '小鹏汽车', '广汽集团', '云从科技', '汇丰软件', '中软国际',
    '广电运通', '佳都科技', '世纪龙', '北明软件', '中数通'
]

# 广州各区及分布权重（基于企业聚集程度）
locations = {
    '广州市天河区': 0.35,   # 珠江新城、科韵路
    '广州市海珠区': 0.25,   # 琶洲互联网集聚区
    '广州市黄埔区': 0.20,   # 科学城
    '广州市番禺区': 0.12,   # 万博、大学城
    '广州市白云区': 0.08,
}

# 企业类型及分布（参考广州互联网企业结构）
company_types = {
    '民营企业': 0.55,
    '上市公司': 0.25,
    '外企': 0.12,
    '国企/央企': 0.08,
}

# 双休概率（按企业类型区分）
weekend_prob = {
    '国企/央企': 0.90,
    '外企': 0.80,
    '上市公司': 0.50,
    '民营企业': 0.35,
}

# 包吃住概率
meal_prob = {
    '国企/央企': 0.15,
    '外企': 0.05,
    '上市公司': 0.08,
    '民营企业': 0.05,
}

# 加班氛围分布（1-5，基于企业类型）
overtime_dist = {
    '国企/央企': [0.20, 0.40, 0.25, 0.10, 0.05],  # 偏左
    '外企': [0.15, 0.40, 0.30, 0.10, 0.05],
    '上市公司': [0.05, 0.20, 0.35, 0.30, 0.10],   # 居中偏右
    '民营企业': [0.03, 0.12, 0.30, 0.35, 0.20],   # 偏右
}

# 薪资分布（月薪千元，参考报告数据）
# 初级: 8-12K, 中级: 15-25K, 高级: 25-45K
salary_ranges = {
    '大数据开发工程师': {'junior': (10, 15), 'mid': (15, 25), 'senior': (25, 40)},
    '数据分析师': {'junior': (8, 12), 'mid': (12, 20), 'senior': (20, 30)},
    '数据挖掘专家': {'junior': (15, 20), 'mid': (20, 30), 'senior': (30, 50)},
    '大数据架构师': {'junior': (20, 25), 'mid': (25, 35), 'senior': (35, 60)},
    'AI算法工程师': {'junior': (15, 20), 'mid': (20, 35), 'senior': (35, 55)},
    '数据仓库工程师': {'junior': (10, 15), 'mid': (15, 22), 'senior': (22, 35)},
}

# 技能池及出现概率（基于拉勾报告：SQL 78%, Python 52%, Excel 65%等）
skill_pool = [
    ('SQL', 0.78), ('Python', 0.52), ('Excel', 0.65), ('Java', 0.35),
    ('Hadoop', 0.30), ('Spark', 0.28), ('Tableau', 0.25), ('Hive', 0.20),
    ('Power BI', 0.20), ('Scala', 0.15), ('Flink', 0.12), ('Kafka', 0.15),
]

def generate_salary(job_title, level='mid'):
    """基于岗位和级别生成薪资"""
    ranges = salary_ranges.get(job_title, salary_ranges['数据分析师'])
    low, high = ranges.get(level, ranges['mid'])
    salary = random.uniform(low, high)
    return round(salary, 1)

def generate_skills(skill_count):
    """生成技能列表"""
    available_skills = [(s, p) for s, p in skill_pool]
    selected = []
    for skill, prob in available_skills:
        if random.random() < prob * (1 + skill_count * 0.1):  # 技能数越多，选到高概率技能的可能性越大
            selected.append(skill)
    # 确保技能数大致匹配
    while len(selected) < skill_count:
        selected.append(random.choice([s for s, _ in skill_pool[:5]]))
    while len(selected) > skill_count + 2:
        selected.pop()
    return list(set(selected))

def generate_mock_jobs(n=200, random_seed=42):
    """生成模拟数据"""
    random.seed(random_seed)
    np.random.seed(random_seed)
    
    jobs = []
    
    for i in range(n):
        # 选择岗位
        job_title = np.random.choice(list(job_titles.keys()), p=list(job_titles.values()))
        
        # 确定经验级别（按正态分布）
        exp_level = np.random.choice(['junior', 'mid', 'senior'], p=[0.30, 0.50, 0.20])
        
        # 生成薪资
        salary_mid = generate_salary(job_title, exp_level)
        
        # 选择公司类型
        company_type = np.random.choice(list(company_types.keys()), p=list(company_types.values()))
        
        # 生成双休（基于企业类型）
        has_weekend = '是' if random.random() < weekend_prob[company_type] else '否'
        
        # 生成包吃住
        has_meal_housing = '是' if random.random() < meal_prob[company_type] else '否'
        if not has_meal_housing and random.random() < 0.08:
            has_meal_housing = '部分'
        else:
            has_meal_housing = '否'
        
        # 生成加班氛围
        overtime_level = np.random.choice([1,2,3,4,5], p=overtime_dist[company_type])
        
        # 技能数（基于岗位和经验级别）
        if exp_level == 'junior':
            skill_count = random.randint(2, 4)
        elif exp_level == 'mid':
            skill_count = random.randint(3, 6)
        else:
            skill_count = random.randint(5, 8)
        
        # 生成技能
        skills = generate_skills(skill_count)
        
        # 公司名称和地点
        company = random.choice(companies)
        location = np.random.choice(list(locations.keys()), p=list(locations.values()))
        
        # 职位描述模板
        desc_templates = [
            f"负责{job_title}相关工作，要求掌握{', '.join(skills[:3])}，有{exp_level}经验",
            f"参与大数据平台建设，熟练使用{', '.join(skills[:2])}，具备良好的团队协作能力",
            f"负责数据分析和挖掘，为业务决策提供数据支持，要求{', '.join(skills[:3])}"
        ]
        description = random.choice(desc_templates)
        
        # 薪资原始文本
        salary_raw = f"{int(salary_mid-5)}-{int(salary_mid+5)}K"
        
        job = {
            'job_title': job_title,
            'company_name': company,
            'location': location,
            'salary_raw': salary_raw,
            'salary_monthly_mid': salary_mid,
            'description': description,
            'has_weekend': has_weekend,
            'has_meal_housing': has_meal_housing,
            'overtime_level': overtime_level,
            'company_type': company_type,
            'skill_count': len(skills),
            'skills': str(skills),
            'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        jobs.append(job)
    
    df = pd.DataFrame(jobs)
    return df

def main():
    """生成200条基于报告的模拟数据"""
    df = generate_mock_jobs(200)
    import os
    os.makedirs('data/raw', exist_ok=True)
    output_path = 'data/raw/report_based_jobs.csv'
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"✅ 基于2025年权威报告，已生成 {len(df)} 条广州大数据岗位模拟数据")
    print(f"📁 保存路径: {output_path}")
    print("\n📊 数据预览：")
    print(df.head(10))
    print("\n📈 关键指标统计：")
    print(f"  平均月薪: {df['salary_monthly_mid'].mean():.1f}K")
    print(f"  平均技能数: {df['skill_count'].mean():.1f}")
    print(f"  双休比例: {(df['has_weekend']=='是').mean():.1%}")
    print(f"  企业类型分布: {df['company_type'].value_counts().to_dict()}")

if __name__ == "__main__":
    main()
