# processing.py

import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder, LabelEncoder
from sklearn.impute import SimpleImputer


def load_dataframe(file):
    if file is None:
        raise ValueError("No file uploaded.")

    df = pd.read_csv(file.name)
    return df


def data_health_report(df):
    if df is None:
        return None

    health = pd.DataFrame({
        "column": df.columns,
        "dtype": df.dtypes.astype(str),
        "nulls": df.isnull().sum(),
        "unique_values": df.nunique()
    })
    return health


def detect_task_type(y):
    """
    Regression: numeric with high cardinality
    Classification: categorical OR numeric low cardinality
    """
    if y.dtype == "object" or y.nunique() < 20:
        return "classification"
    return "regression"


def build_preprocessor(X):
    numeric_cols = X.select_dtypes(include=np.number).columns.tolist()
    categorical_cols = X.select_dtypes(exclude=np.number).columns.tolist()

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("num", numeric_pipeline, numeric_cols),
        ("cat", categorical_pipeline, categorical_cols)
    ])

    return preprocessor, numeric_cols, categorical_cols


def prepare_data(df, target_col):
    if df is None:
        raise ValueError("Upload dataset first.")

    if not target_col:
        raise ValueError("Select target column.")

    X = df.drop(columns=[target_col])
    y = df[target_col]

    task = detect_task_type(y)

    label_encoder = None
    if task == "classification" and y.dtype == "object":
        label_encoder = LabelEncoder()
        y = label_encoder.fit_transform(y)

    preprocessor, num_cols, cat_cols = build_preprocessor(X)

    return X, y, task, preprocessor, label_encoder
