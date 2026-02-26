# visuals.py

import numpy as np
import plotly.express as px
import pandas as pd


def correlation_heatmap(df):
    numeric_df = df.select_dtypes(include=np.number)
    if numeric_df.empty:
        raise ValueError("No numeric columns available.")

    corr = numeric_df.corr()
    return px.imshow(corr, title="Correlation Heatmap")


def target_distribution(df, target):
    if df[target].dtype == "object" or df[target].nunique() < 20:
        return px.bar(df[target].value_counts(), title="Target Distribution")
    return px.histogram(df, x=target, title="Target Distribution")


def box_plots(df):
    numeric_cols = df.select_dtypes(include=np.number).columns
    if len(numeric_cols) == 0:
        raise ValueError("No numeric columns available.")
    return px.box(df[numeric_cols], title="Box Plots")


def scatter_matrix(df):
    numeric_df = df.select_dtypes(include=np.number)
    cols = numeric_df.columns[:5]
    if len(cols) < 2:
        raise ValueError("Not enough numeric features.")
    return px.scatter_matrix(df, dimensions=cols)
