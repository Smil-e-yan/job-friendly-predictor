import streamlit as st
import pandas as pd
import os

DATA_PATH = 'data/processed/cleaned_report_based.csv'
LABELS_PATH = 'data/user_labels/user_labels_report.csv'

st.set_page_config(page_title="岗位友好度标注工具", layout="wide")
st.title("📊 岗位友好度标注（基于报告数据）")

# 初始化 session_state
if 'current_idx' not in st.session_state:
    st.session_state.current_idx = 0

# 加载数据
df = pd.read_csv(DATA_PATH)
total_jobs = len(df)

# 加载已有标签
if os.path.exists(LABELS_PATH):
    labels_df = pd.read_csv(LABELS_PATH)
    labeled_ids = set(labels_df['job_id'])
else:
    labels_df = pd.DataFrame(columns=['job_id', 'friendliness_score'])
    labeled_ids = set()

labeled_count = len(labeled_ids)
remaining = total_jobs - labeled_count

# 显示进度条和计数
st.markdown(f"""
<div style="background-color:#f0f2f6; padding:15px; border-radius:10px; margin-bottom:20px">
    <h3 style="margin:0">📈 标注进度</h3>
    <p style="font-size:18px; margin:5px 0">
        已标注: <strong style="color:green">{labeled_count}</strong> / {total_jobs} 条 
        (剩余 <strong style="color:orange">{remaining}</strong> 条)
    </p>
</div>
""", unsafe_allow_html=True)

# 显示进度条
st.progress(labeled_count / total_jobs if total_jobs > 0 else 0)

if remaining == 0:
    st.success("🎉 所有岗位标注完成！可以开始训练模型了。")
    st.balloons()
    st.stop()

# 获取未标注的岗位
unlabeled = df[~df.index.isin(labeled_ids)].reset_index(drop=True)
if st.session_state.current_idx >= len(unlabeled):
    st.session_state.current_idx = 0

job = unlabeled.iloc[st.session_state.current_idx]
# 使用 DataFrame 的原始索引作为 job_id（保证与清洗数据一致）
job_id = int(job.name) if 'name' in dir(job) else unlabeled.index[st.session_state.current_idx]

# 显示当前岗位
st.subheader(f"正在标注第 {st.session_state.current_idx + 1} / {len(unlabeled)} 条未标注岗位")

col1, col2 = st.columns(2)
with col1:
    st.write(f"**职位名称**: {job['job_title']}")
    st.write(f"**公司**: {job['company_name']}")
    st.write(f"**地点**: {job['location']}")
    st.write(f"**薪资**: {job['salary_raw']} (中位数 {job['salary_monthly_mid']:.1f}K)")
    st.write(f"**技能数**: {job['skill_count']}")
    st.write(f"**公司类型**: {job['company_type']}")
with col2:
    st.write(f"**双休**: {job['has_weekend']}")
    st.write(f"**包吃住**: {job['has_meal_housing']}")
    st.write(f"**加班氛围**: {job['overtime_level']}/5 (1=不加班,5=严重)")
    st.write(f"**通勤时间**: {job['commute_minutes']:.0f} 分钟")
    st.write(f"**通勤得分**: {job['commute_score']:.1f}/10")

score = st.slider("友好度评分 (0-10)", 0.0, 10.0, 7.0, 0.5, key=f"slider_{job_id}")

if st.button("✅ 保存并继续", type="primary"):
    # 保存标签
    new_label = pd.DataFrame([[job_id, score]], columns=['job_id', 'friendliness_score'])
    updated_labels = pd.concat([labels_df, new_label], ignore_index=True)
    os.makedirs('data/user_labels', exist_ok=True)
    updated_labels.to_csv(LABELS_PATH, index=False)
    
    # 更新 session_state
    st.session_state.current_idx += 1
    st.rerun()
