import streamlit as st
import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

st.set_page_config(page_title="岗位友好度分析系统 - 随机森林", layout="wide")
st.title("📈 广州大数据岗位友好度分析系统（基于随机森林）")
st.markdown("模型测试集 **R² = 0.9386**，平均绝对误差 **0.21** 分")

# 加载数据
df = pd.read_csv('data/processed/cleaned_report_based.csv')
model = joblib.load('models/job_predictor_rf.pkl')

# 预测友好度
feature_cols = ['skill_count', 'salary_monthly_mid', 'company_type_enc', 
                'commute_score', 'has_weekend_enc', 'has_meal_housing_enc', 'overtime_level',
                'is_high_salary', 'is_high_skill']
X = df[feature_cols]
df['predicted_score'] = model.predict(X)

st.sidebar.header("导航")
page = st.sidebar.radio("选择页面", ["数据概览", "模型分析", "岗位推荐", "单岗位预测"])

if page == "数据概览":
    st.header("📊 数据概览")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("总岗位数", len(df))
    col2.metric("平均月薪", f"{df['salary_monthly_mid'].mean():.1f}K")
    col3.metric("平均技能数", f"{df['skill_count'].mean():.1f}")
    col4.metric("双休比例", f"{(df['has_weekend']=='是').mean():.1%}")
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    df['company_type'].value_counts().plot(kind='bar', ax=axes[0,0])
    axes[0,0].set_title('企业类型分布')
    df['overtime_level'].value_counts().sort_index().plot(kind='bar', ax=axes[0,1])
    axes[0,1].set_title('加班氛围分布')
    df['salary_monthly_mid'].hist(bins=20, ax=axes[1,0])
    axes[1,0].set_title('月薪分布 (K)')
    df['predicted_score'].hist(bins=20, ax=axes[1,1])
    axes[1,1].set_title('预测友好度分布')
    plt.tight_layout()
    st.pyplot(fig)

elif page == "模型分析":
    st.header("🧠 随机森林特征重要性")
    importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=True)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(importance['feature'], importance['importance'])
    ax.set_xlabel("重要性")
    ax.set_title("特征对友好度的影响权重")
    st.pyplot(fig)
    
    st.subheader("关键洞察")
    st.info("""
    - **双休 (59.7%)** 是最重要的因素，有双休的岗位友好度显著更高。
    - **薪资 (20.1%)** 和 **加班氛围 (13.7%)** 也是关键影响因素。
    - 通勤得分、技能数、公司类型等影响相对较小。
    """)

elif page == "岗位推荐":
    st.header("🏆 友好度评分最高的岗位 Top 15")
    top = df.nlargest(15, 'predicted_score')[['job_title', 'company_name', 'salary_raw', 'has_weekend', 'overtime_level', 'commute_minutes', 'predicted_score']]
    top['predicted_score'] = top['predicted_score'].round(1)
    st.dataframe(top, use_container_width=True)
    
    st.header("⚠️ 友好度评分最低的岗位 Top 15")
    bottom = df.nsmallest(15, 'predicted_score')[['job_title', 'company_name', 'salary_raw', 'has_weekend', 'overtime_level', 'commute_minutes', 'predicted_score']]
    bottom['predicted_score'] = bottom['predicted_score'].round(1)
    st.dataframe(bottom, use_container_width=True)

elif page == "单岗位预测":
    st.header("🔮 自定义岗位友好度预测")
    st.markdown("输入以下特征，模型将预测该岗位的友好度得分（0-10分）")
    
    col1, col2 = st.columns(2)
    with col1:
        salary = st.number_input("月薪 (千元)", min_value=5.0, max_value=80.0, value=20.0)
        skill_cnt = st.slider("技能数量", 0, 10, 3)
        company_type = st.selectbox("公司类型", ["民营企业", "上市公司", "外企", "国企/央企"])
        type_map = {"民营企业": 1, "上市公司": 3, "外企": 2, "国企/央企": 4}
        company_enc = type_map[company_type]
    with col2:
        weekend = st.selectbox("双休", ["是", "否"])
        weekend_enc = 1 if weekend == "是" else 0
        meal = st.selectbox("包吃住", ["否", "部分", "是"])
        meal_map = {"否": 0, "部分": 1, "是": 2}
        meal_enc = meal_map[meal]
        overtime = st.slider("加班氛围 (1-5)", 1, 5, 3)
        commute_score = st.slider("通勤得分 (0-10)", 0.0, 10.0, 7.0)
    
    # 派生特征
    is_high_salary = 1 if salary > 20 else 0
    is_high_skill = 1 if skill_cnt >= 3 else 0
    
    input_data = pd.DataFrame([[
        skill_cnt, salary, company_enc, commute_score, weekend_enc, meal_enc, overtime,
        is_high_salary, is_high_skill
    ]], columns=feature_cols)
    
    prediction = model.predict(input_data)[0]
    st.metric("预测友好度得分", f"{prediction:.2f} / 10")
    
    # 建议
    if prediction >= 8:
        st.success("🌟 非常友好的岗位！强烈推荐")
    elif prediction >= 6:
        st.info("👍 比较友好，可以考虑")
    elif prediction >= 4:
        st.warning("⚖️ 一般友好，需要权衡其他因素")
    else:
        st.error("⚠️ 不太友好，建议继续寻找")
