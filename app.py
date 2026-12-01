# -*- coding: utf-8 -*-
"""
Created on Thu Nov 26 14:27:37 2026

@author: amagak
"""

# 1. Configure the application
import streamlit as st
import pandas as pd
import io
import seaborn as sns
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Survey Data Cleaning Tool",
    page_icon="📊",
    layout="wide"
)

# 2. Application heading
st.title("📊 Survey Data Cleaning Tool")
st.write(
    "Upload your survey dataset to inspect, "
    "analyse and clean your data."
)

# 3. Upload survey dataset
uploaded_file = st.file_uploader(
    "Upload your survey dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:

    # 4. Read the uploaded file
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        # Keep an unchanged copy of the original data
        original_df = df.copy()

        st.success("Dataset uploaded successfully!")

        # 5. Display dataset information
        st.header("1. Dataset Overview")

        col1, col2, col3, col4= st.columns(4)

        with col1:
            st.metric("Total Respondents", len(df))

        with col2:
            st.metric("Total Variables", len(df.columns))

        with col3:
            st.metric("Duplicate Records", int(df.duplicated().sum()))
        with col4:
            st.metric("Average Age", df["Age"].mean())
        
            

        # 6. Preview the dataset
        st.header("2. Data Preview")
        st.dataframe(df.head(20), use_container_width=True)

        # 7. Missing values analysis
        st.header("3. Missing Values Analysis")

        missing = pd.DataFrame({
            "Variable": df.columns,
            "Missing Values": df.isnull().sum().values,
            "Missing (%)": (
                df.isnull().mean().values * 100
            ).round(2)
        })

        st.dataframe(missing, use_container_width=True)

        st.metric(
            "Total Missing Cells",
            int(df.isnull().sum().sum())
        )

        # 8. Duplicate records analysis
        st.header("4. Duplicate Records")

        duplicates = df[df.duplicated(keep=False)]

        st.write(
            f"Number of duplicate rows after the first occurrence: "
            f"{int(df.duplicated().sum())}"
        )

        if not duplicates.empty:
            st.dataframe(duplicates, use_container_width=True)
        else:
            st.success("No duplicate records found.")

        # 9. Data cleaning options
        st.header("5. Clean Your Dataset")

        cleaned_df = df.copy()

        remove_duplicates = st.checkbox(
            "Remove exact duplicate rows"
        )

        if remove_duplicates:
            cleaned_df = cleaned_df.drop_duplicates()

        missing_option = st.selectbox(
            "How would you like to handle missing values?",
            [
                "Keep missing values",
                "Remove rows containing missing values"
            ]
        )

        if missing_option == "Remove rows containing missing values":
            cleaned_df = cleaned_df.dropna()

        # 10. Display cleaned dataset
        st.header("6. Cleaned Dataset")

        st.write(
            f"Original records: {len(original_df)}"
        )

        st.write(
            f"Records after cleaning: {len(cleaned_df)}"
        )

        st.dataframe(cleaned_df, use_container_width=True)

        # 11. Download cleaned dataset
        st.header("7. Download Cleaned Data")

        excel_buffer = io.BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:
            cleaned_df.to_excel(
                writer,
                index=False,
                sheet_name="Cleaned Data"
            )

        st.download_button(
            label="Download Cleaned Excel File",
            data=excel_buffer.getvalue(),
            file_name="cleaned_survey_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        csv_data = cleaned_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Cleaned CSV File",
            data=csv_data,
            file_name="cleaned_survey_data.csv",
            mime="text/csv"
        )

    except Exception as e:
        st.error(f"An error occurred while processing the file: {e}")

else:
    st.info("Please upload an Excel or CSV dataset to get started.")