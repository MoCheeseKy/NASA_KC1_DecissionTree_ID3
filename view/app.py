import os
import sys

# Menambahkan root directory ke sys.path agar import 'view.components' selalu berhasil
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
import pandas as pd
import altair as alt
import importlib
import view.components
importlib.reload(view.components)
from view.components import load_css, render_header, render_best_model_banner, section_title

st.set_page_config(
    page_title="NASA KC1 Analytics",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load UI Components & Styling
load_css()

# --- Data Loading ---
@st.cache_data
def load_results():
    csv_path = os.path.join(ROOT_DIR, "res", "experiment_results.csv")
    df = pd.read_csv(csv_path)
    
    # Bento UI Optimization: Singkatkan nama eksperimen agar tidak overlapping di chart
    df['Label'] = df['Experiment'].replace({
        'Baseline': 'Base',
        'Oversampling Only': 'OS Only'
    })
    # Regex untuk mengubah "Oversampling + Depth X" menjadi "OS + DX"
    df['Label'] = df['Label'].replace(r'^Oversampling \+ Depth (\d+)$', r'OS + D\1', regex=True)
    return df

df = load_results()

def get_best_model(df):
    phase2 = df[df["Phase"] == 2]
    if phase2.empty:
        return df.loc[df["F1_Score"].idxmax()]
    return phase2.sort_values(
        by=["Recall", "F1_Score", "Accuracy"], 
        ascending=[False, False, False]
    ).iloc[0]

best = get_best_model(df)

# --- Header ---
render_header(
    title="NASA KC1 Defect Prediction",
    subtitle="Developed by Group 1, this dashboard provides a comprehensive analysis of Decision Tree ID3 performance in predicting software defects, with experiments on Oversampling techniques and Max Depth optimization."
)

# --- Best Model Banner ---
render_best_model_banner(best)

# --- BENTO UI GRID ---

# Row 1: Metrics
section_title("analytics", "Top Model Metrics", size="1.5rem")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Accuracy", f"{best['Accuracy']*100:.2f}%")
col2.metric("Precision", f"{best['Precision']*100:.2f}%")
col3.metric("Recall", f"{best['Recall']*100:.2f}%")
col4.metric("F1 Score", f"{best['F1_Score']*100:.2f}%")

st.markdown("<br>", unsafe_allow_html=True)

section_title("query_stats", "Visual Analysis (Bento Board)", size="1.5rem")

# Row 2: F1 Score & Confusion Matrix (2 Columns)
bento_c1, bento_c2 = st.columns(2)

with bento_c1:
    with st.container(height=460, border=True):
        section_title("leaderboard", "F1 Score Ranking", size="1.1rem")
        color_scale_f1 = alt.condition(
            alt.datum.Label == best['Label'],
            alt.value('#6366f1'),
            alt.value('#cbd5e1')
        )
        bar_chart_f1 = alt.Chart(df).mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X('F1_Score:Q', title='F1 Score', scale=alt.Scale(domain=[0, df['F1_Score'].max() + 0.1])),
            y=alt.Y('Label:N', sort='-x', title=None, axis=alt.Axis(labelLimit=300)),
            color=color_scale_f1,
            tooltip=['Experiment', 'F1_Score', 'Recall', 'Precision', 'Accuracy']
        ).properties(height=350)
        st.altair_chart(bar_chart_f1, use_container_width=True)

with bento_c2:
    with st.container(height=460, border=True):
        section_title("grid_view", "Confusion Matrix (Best Model)", size="1.1rem")
        actual_pos = 65
        actual_neg = 356
        tp = round(best['Recall'] * actual_pos)
        fn = actual_pos - tp
        fp = round((tp / best['Precision']) - tp) if best['Precision'] > 0 else 0
        tn = actual_neg - fp
        
        cm_data = pd.DataFrame([
            {"Actual": "Defect", "Predicted": "Defect", "Value": tp},
            {"Actual": "Defect", "Predicted": "Clean", "Value": fn},
            {"Actual": "Clean", "Predicted": "Defect", "Value": fp},
            {"Actual": "Clean", "Predicted": "Clean", "Value": tn},
        ])
        
        base = alt.Chart(cm_data).encode(
            x=alt.X('Predicted:O', title='Predicted Label', axis=alt.Axis(labelAngle=0)),
            y=alt.Y('Actual:O', title='Actual Label', sort='descending')
        )
        
        rects = base.mark_rect(stroke='white', strokeWidth=2).encode(
            color=alt.Color('Value:Q', scale=alt.Scale(scheme='purples'), legend=None)
        )
        
        text = base.mark_text(baseline='middle', fontSize=24, fontWeight='bold').encode(
            text='Value:Q',
            color=alt.condition(alt.datum.Value > 100, alt.value('white'), alt.value('black'))
        )
        
        cm_chart = (rects + text).properties(height=350)
        st.altair_chart(cm_chart, use_container_width=True)

# Row 3: Accuracy vs Recall vs F1 (Full width Bento Box)
with st.container(border=True):
    section_title("balance", "Accuracy vs Recall vs F1", size="1.1rem")
    df_melted = df.melt(id_vars=['Label', 'Experiment'], value_vars=['Accuracy', 'Recall', 'F1_Score'], var_name='Metric', value_name='Score')
    
    grouped_bar = alt.Chart(df_melted).mark_bar().encode(
        x=alt.X('Label:N', title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y('Score:Q', title='Score', scale=alt.Scale(domain=[0, 1])),
        xOffset='Metric:N',
        color=alt.Color('Metric:N', scale=alt.Scale(range=['#3b82f6', '#10b981', '#6366f1']), legend=alt.Legend(orient='top', title=None)),
        tooltip=['Experiment', 'Metric', 'Score']
    ).properties(height=350)
    
    st.altair_chart(grouped_bar, use_container_width=True)

# Row 4: Class Distribution (Full width Bento Box)
with st.container(border=True):
    section_title("pie_chart", "Class Distribution (Train Set)", size="1.1rem")
    dist_data = pd.DataFrame([
        {"Phase": "1. Before OS", "Class": "Clean (False)", "Count": 1427},
        {"Phase": "1. Before OS", "Class": "Defect (True)", "Count": 261},
        {"Phase": "2. After OS", "Class": "Clean (False)", "Count": 1427},
        {"Phase": "2. After OS", "Class": "Defect (True)", "Count": 1427},
    ])
    
    dist_chart = alt.Chart(dist_data).mark_bar().encode(
        x=alt.X('Phase:N', title=None, axis=alt.Axis(labelAngle=0, labelFontSize=12)),
        y=alt.Y('Count:Q', title='Number of Samples'),
        xOffset='Class:N',
        color=alt.Color('Class:N', scale=alt.Scale(domain=['Clean (False)', 'Defect (True)'], range=['#3b82f6', '#ef4444']), legend=alt.Legend(orient='top', title=None)),
        tooltip=['Phase', 'Class', 'Count']
    ).properties(height=350)
    
    st.altair_chart(dist_chart, use_container_width=True)


# Row 4: Table (Full width Bento Box)
with st.container(border=True):
    section_title("table_view", "Complete Results Table", size="1.1rem")
    st.dataframe(
        df.drop(columns=['Label']),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Phase": st.column_config.NumberColumn("Phase", format="%d"),
            "Experiment": st.column_config.TextColumn("Experiment Name", width="medium"),
            "Oversampling": st.column_config.TextColumn("Oversampling"),
            "MaxDepth": st.column_config.TextColumn("Max Depth"),
            "Actual_Depth": st.column_config.NumberColumn("Actual Depth", format="%d"),
            "Accuracy": st.column_config.ProgressColumn("Accuracy", format="%.4f", min_value=0, max_value=1),
            "Precision": st.column_config.NumberColumn("Precision", format="%.4f"),
            "Recall": st.column_config.NumberColumn("Recall", format="%.4f"),
            "F1_Score": st.column_config.ProgressColumn("F1 Score", format="%.4f", min_value=0, max_value=1),
        }
    )

st.markdown("<br><br>", unsafe_allow_html=True)