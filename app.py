import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="EduPro Enrollment Dashboard", layout="wide")
st.title("EduPro: Learner Demographics & Enrollment Behavior")

@st.cache_data
def load_data():
    return pd.read_csv("edupro_clean.csv")

df = load_data()

# Sidebar Filters
st.sidebar.header("Filter Learners & Courses")
age_filter = st.sidebar.multiselect("Age Group", options=df["AgeGroup"].dropna().unique(), default=df["AgeGroup"].dropna().unique())
gender_filter = st.sidebar.multiselect("Gender", options=df["Gender"].dropna().unique(), default=df["Gender"].dropna().unique())
cat_filter = st.sidebar.multiselect("Course Category", options=df["CourseCategory"].dropna().unique(), default=df["CourseCategory"].dropna().unique())
level_filter = st.sidebar.multiselect("Course Level", options=df["CourseLevel"].dropna().unique(), default=df["CourseLevel"].dropna().unique())

filtered_df = df[
    df["AgeGroup"].isin(age_filter) &
    df["Gender"].isin(gender_filter) &
    df["CourseCategory"].isin(cat_filter) &
    df["CourseLevel"].isin(level_filter)
]

# Top KPI Cards
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Enrollments", f"{len(filtered_df):,}")
col2.metric("Unique Learners", f"{filtered_df['UserID'].nunique():,}")
avg_courses = len(filtered_df) / filtered_df['UserID'].nunique() if filtered_df['UserID'].nunique() > 0 else 0
col3.metric("Avg Courses / Learner", f"{avg_courses:.2f}")
top_cat = filtered_df["CourseCategory"].mode()[0] if not filtered_df.empty else "N/A"
col4.metric("Top Category", top_cat)

st.divider()

# Row 1: Age & Gender
c1, c2 = st.columns(2)
with c1:
    st.subheader("Enrollments by Age Group")
    age_counts = filtered_df["AgeGroup"].value_counts().reset_index()
    age_counts.columns = ["AgeGroup", "Enrollments"]
    st.plotly_chart(px.bar(age_counts, x="AgeGroup", y="Enrollments", color="AgeGroup"), use_container_width=True)

with c2:
    st.subheader("Gender Participation")
    gender_counts = filtered_df["Gender"].value_counts().reset_index()
    gender_counts.columns = ["Gender", "Enrollments"]
    st.plotly_chart(px.pie(gender_counts, names="Gender", values="Enrollments", hole=0.4), use_container_width=True)

# Row 2: Category & Heatmap
c3, c4 = st.columns(2)
with c3:
    st.subheader("Course Category Popularity")
    cat_counts = filtered_df["CourseCategory"].value_counts().reset_index()
    cat_counts.columns = ["CourseCategory", "Enrollments"]
    st.plotly_chart(px.bar(cat_counts, y="CourseCategory", x="Enrollments", orientation="h"), use_container_width=True)

with c4:
    st.subheader("Age Group vs. Course Category Heatmap")
    heatmap_data = pd.crosstab(filtered_df["AgeGroup"], filtered_df["CourseCategory"])
    st.plotly_chart(px.imshow(heatmap_data, text_auto=True, aspect="auto"), use_container_width=True)
    