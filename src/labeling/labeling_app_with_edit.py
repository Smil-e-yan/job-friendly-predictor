import streamlit as st
import pandas as pd
import os

DATA_PATH = 'data/processed/cleaned_report_based.csv'
LABELS_PATH = 'data/user_labels/user_labels_report.csv'

st.set_page_config(page_title="岗位友好度标注工具（可修改）", layout="wide")
st.title("📊 岗位友好度标注 - 支持修改已标注数据")

# 加载数据
df = pd.read_csv(DATA_PATH)
total = len(df)

# 加载已有标签
if os.path.exists(LABELS_PATH):
    labels_df = pd.read_csv(LABELS_PATH)
    # 确保 job_id 为整数
    labels_df['job_id'] = labels_df['job_id'].astype(int)
    labeled_ids = set(labels_df['job_id'])
else:
    labels_df = pd.DataFrame(columns=['job_id', 'friendliness_score'])
    labeled_ids = set()

# 侧边栏模式选择
mode = st.sidebar.radio("选择模式", ["继续标注新岗位", "修改已标注的岗位"])

if mode == "继续标注新岗位":
    st.sidebar.info(f"已标注 {len(labeled_ids)} / {total} 条")
    unlabeled = df[~df.index.isin(labeled_ids)].reset_index(drop=True)
    if len(unlabeled) == 0:
        st.success("所有岗位已标注完成！")
        st.stop()
    
    idx = st.session_state.get('new_idx', 0)
    if idx >= len(unlabeled):
        idx = 0
    job = unlabeled.iloc[idx]
    job_id = unlabeled.index[idx]  # 原始索引
    
    st.subheader(f"新标注 {idx+1}/{len(unlabeled)}")
    # 显示岗位信息（略，与之前相同）
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**职位**: {job['job_title']}")
        st.write(f"**公司**: {job['company_name']}")
        st.write(f"**地点**: {job['location']}")
        st.write(f"**薪资**: {job['salary_raw']} ({job['salary_monthly_mid']:.1f}K)")
    with col2:
        st.write(f"**双休**: {job['has_weekend']}")
        st.write(f"**包吃住**: {job['has_meal_housing']}")
        st.write(f"**加班**: {job['overtime_level']}/5")
        st.write(f"**通勤得分**: {job['commute_score']:.1f}")
    
    score = st.slider("友好度评分", 0.0, 10.0, 7.0, 0.5)
    if st.button("保存"):
        new_row = pd.DataFrame([[job_id, score]], columns=['job_id', 'friendliness_score'])
        updated = pd.concat([labels_df, new_row], ignore_index=True)
        updated.to_csv(LABELS_PATH, index=False)
        st.session_state.new_idx = idx + 1
        st.rerun()

else:  # 修改已标注的岗位
    st.sidebar.info("选择要修改的岗位")
    # 已标注的岗位列表
    labeled_df = df[df.index.isin(labeled_ids)].copy()
    labeled_df['display'] = labeled_df['job_title'] + " @ " + labeled_df['company_name']
    selected_display = st.sidebar.selectbox("选择岗位", labeled_df['display'].tolist())
    selected_row = labeled_df[labeled_df['display'] == selected_display].iloc[0]
    job_id = selected_row.name
    
    # 当前分数
    current_score = labels_df[labels_df['job_id'] == job_id]['friendliness_score'].values[0]
    
    st.subheader(f"修改标注：{selected_row['job_title']}")
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**公司**: {selected_row['company_name']}")
        st.write(f"**地点**: {selected_row['location']}")
        st.write(f"**薪资**: {selected_row['salary_raw']} ({selected_row['salary_monthly_mid']:.1f}K)")
    with col2:
        st.write(f"**双休**: {selected_row['has_weekend']}")
        st.write(f"**包吃住**: {selected_row['has_meal_housing']}")
        st.write(f"**加班**: {selected_row['overtime_level']}/5")
        st.write(f"**通勤得分**: {selected_row['commute_score']:.1f}")
    
    new_score = st.slider("修改友好度评分", 0.0, 10.0, current_score, 0.5)
    if st.button("更新评分"):
        # 更新 labels_df 中对应 job_id 的分数
        labels_df.loc[labels_df['job_id'] == job_id, 'friendliness_score'] = new_score
        labels_df.to_csv(LABELS_PATH, index=False)
        st.success(f"已更新岗位 {selected_row['job_title']} 的评分为 {new_score}")
        st.rerun()
