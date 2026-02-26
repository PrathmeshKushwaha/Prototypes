# train.py (updated with HistGradientBoostingClassifier)

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import classification_report

df = pd.read_csv("student_placement.csv")

# Drop unnecessary columns (ignore if not present)
df = df.drop(columns=["student_id", "salary_package_lpa"], errors="ignore")

# Encode target variable
df["placement_status"] = df["placement_status"].map({
    "Placed": 1,
    "Not Placed": 0
})

# Remove rows with missing target
df = df.dropna(subset=["placement_status"])

X = df.drop(columns=["placement_status"])
y = df["placement_status"]

numerical_features = X.select_dtypes(include=["int64", "float64"]).columns.tolist()

categorical_features = [
    col for col in ["gender", "branch", "college_tier", "volunteer_experience"]
    if col in X.columns
]

numerical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="mean")),
    ("scaler", StandardScaler())
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("num", numerical_pipeline, numerical_features),
    ("cat", categorical_pipeline, categorical_features)
])

pipeline = Pipeline([
    ("preprocessing", preprocessor),
    ("model", HistGradientBoostingClassifier(
        max_iter=200,
        learning_rate=0.1,
        random_state=42
    ))
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

pipeline.fit(X_train, y_train)

print("Model training completed.")

y_pred = pipeline.predict(X_test)

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

MODEL_PATH = "placement_pipeline.joblib"
joblib.dump(pipeline, MODEL_PATH)

print(f"\nUpdated pipeline saved to {MODEL_PATH}")