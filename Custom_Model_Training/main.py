import gradio as gr
import pandas as pd
import numpy as np
import plotly.express as px

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler, LabelEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.ensemble import (
    RandomForestClassifier,
    RandomForestRegressor,
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor
)

from sklearn.metrics import (
    f1_score,
    r2_score,
    confusion_matrix,
    classification_report,
    mean_absolute_error,
    mean_squared_error
)

import warnings
warnings.filterwarnings("ignore")


# =====================================================
# HELPERS
# =====================================================

def validate_features_exist(X):
    """Ensure dataset has usable predictors."""
    if X is None or X.shape[1] == 0:
        raise gr.Error(
            "No feature columns available. "
            "You selected the only column as target or dataset has no predictors."
        )


def detect_task(y):
    """Detect regression vs classification."""
    if pd.api.types.is_numeric_dtype(y) and y.nunique() > 10:
        return "regression"
    return "classification"


def build_preprocessor(X):
    """Robust preprocessing pipeline."""

    num_cols = X.select_dtypes(include=np.number).columns.tolist()
    cat_cols = X.select_dtypes(exclude=np.number).columns.tolist()

    numeric_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("num", numeric_pipe, num_cols),
        ("cat", categorical_pipe, cat_cols)
    ])

    return preprocessor, num_cols, cat_cols


# =====================================================
# STEP 1 — DATA LOADING
# =====================================================

def load_data(file):
    """Load CSV + reset states + refresh dropdown."""
    if file is None:
        raise gr.Error("Upload a CSV file.")

    try:
        df = pd.read_csv(file.name, sep=None, engine="python")

        if df is None or df.empty:
            raise gr.Error("Dataset is empty.")

        health = pd.DataFrame({
            "column": df.columns,
            "dtype": df.dtypes.astype(str),
            "null_count": df.isnull().sum().values
        })

        dropdown_update = gr.update(
            choices=list(df.columns),
            value=list(df.columns)[0]
        )

        return (
            df,
            df.head(),
            health,
            dropdown_update,
            None,
            None,
            None,
            None,
            None
        )

    except Exception as e:
        raise gr.Error(f"File load failed: {str(e)}")


# =====================================================
# STEP 2 — VISUALIZATION
# =====================================================

def generate_visual(df, target, viz_type):

    # ---- strong state checks ----
    if df is None:
        raise gr.Error("Please upload data in Tab 1 first.")

    if not isinstance(df, pd.DataFrame):
        raise gr.Error("Dataset not loaded properly.")

    if df.shape[0] == 0:
        raise gr.Error("Dataset is empty.")

    if not target:
        raise gr.Error("Please select a target column.")

    if target not in df.columns:
        raise gr.Error("Invalid target column.")

    # ---- heatmap ----
    if viz_type == "Correlation Heatmap":

        # try converting numeric-like strings
        df_numeric = df.apply(lambda col: pd.to_numeric(col, errors="ignore"))
        num_df = df_numeric.select_dtypes(include=[np.number])

        if num_df.shape[1] < 2:
            raise gr.Error("Need at least 2 numeric columns for correlation heatmap.")

        return px.imshow(num_df.corr(), text_auto=True)

    # ---- target distribution ----
    if viz_type == "Target Distribution":
        if df[target].dtype == "object" or df[target].nunique() < 20:
            return px.histogram(df, x=target)
        return px.histogram(df, x=target, nbins=30)

    # ---- feature importance ----
    if viz_type == "Feature Importance":

        X = df.drop(columns=[target])
        y = df[target]

        validate_features_exist(X)

        try:
            task = detect_task(y)
            pre, num_cols, cat_cols = build_preprocessor(X)

            model = (
                RandomForestClassifier(n_estimators=100)
                if task == "classification"
                else RandomForestRegressor(n_estimators=100)
            )

            pipe = Pipeline([("pre", pre), ("model", model)])
            pipe.fit(X, y)

            feature_names = []

            if num_cols:
                feature_names += num_cols

            if cat_cols:
                enc = pipe.named_steps["pre"]\
                    .named_transformers_["cat"]\
                    .named_steps["encoder"]
                feature_names += list(enc.get_feature_names_out(cat_cols))

            if len(feature_names) == 0:
                raise gr.Error("No usable features after preprocessing.")

            importances = pipe.named_steps["model"].feature_importances_

            imp_df = pd.DataFrame({
                "feature": feature_names,
                "importance": importances
            }).sort_values("importance", ascending=False).head(20)

            return px.bar(imp_df, x="importance", y="feature", orientation="h")

        except Exception as e:
            raise gr.Error(f"Feature importance failed: {str(e)}")


# =====================================================
# STEP 3 — MODEL TOURNAMENT
# =====================================================

def run_tournament(df, target, progress=gr.Progress()):

    if df is None:
        raise gr.Error("Upload dataset first.")

    if not target:
        raise gr.Error("Select a target column.")

    if target not in df.columns:
        raise gr.Error("Invalid target column.")

    try:
        X = df.drop(columns=[target])
        y = df[target]

        validate_features_exist(X)

        task = detect_task(y)

        label_encoder = None
        if task == "classification":
            label_encoder = LabelEncoder()
            y = label_encoder.fit_transform(y.astype(str))

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        pre, _, _ = build_preprocessor(X)

        if task == "classification":
            models = {
                "Logistic Regression": LogisticRegression(max_iter=500),
                "Random Forest": RandomForestClassifier(),
                "HistGradientBoosting": HistGradientBoostingClassifier()
            }
        else:
            models = {
                "Ridge": Ridge(),
                "Random Forest": RandomForestRegressor(),
                "HistGradientBoosting": HistGradientBoostingRegressor()
            }

        results = []
        best_score = -np.inf
        champion_name = None
        champion_pipe = None
        total = len(models)

        for i, (name, model) in enumerate(models.items()):
            progress(i / total, desc=f"Training {name}")

            try:
                pipe = Pipeline([("pre", pre), ("model", model)])
                pipe.fit(X_train, y_train)
                preds = pipe.predict(X_test)

                score = (
                    f1_score(y_test, preds, average="weighted")
                    if task == "classification"
                    else r2_score(y_test, preds)
                )

                results.append([name, score])

                if score > best_score:
                    best_score = score
                    champion_name = name
                    champion_pipe = pipe

            except Exception as model_error:
                results.append([name, f"Failed: {str(model_error)[:40]}"])

        progress(1, desc="Finished")

        leaderboard = pd.DataFrame(results, columns=["Model", "Score"])

        return (
            leaderboard,
            champion_name,
            champion_pipe,
            task,
            X_test,
            y_test,
            label_encoder
        )

    except Exception as e:
        raise gr.Error(f"Training failed: {str(e)}")


# =====================================================
# STEP 4 — EVALUATION
# =====================================================

def evaluate_model(pipe, task, X_test, y_test, label_encoder):

    if pipe is None:
        raise gr.Error("Run the Champion Model Race first.")

    if X_test is None or y_test is None:
        raise gr.Error("Test data not available. Run tournament again.")

    preds = pipe.predict(X_test)

    if task == "classification":
        cm = confusion_matrix(y_test, preds)
        labels = label_encoder.classes_ if label_encoder else None

        fig = px.imshow(
            cm,
            text_auto=True,
            labels=dict(x="Predicted", y="Actual"),
            x=labels,
            y=labels
        )

        report = classification_report(y_test, preds)
        return fig, report

    else:
        mae = mean_absolute_error(y_test, preds)
        mse = mean_squared_error(y_test, preds)
        r2 = r2_score(y_test, preds)

        fig = px.scatter(
            x=y_test,
            y=preds,
            labels={"x": "Actual", "y": "Predicted"},
            title="Predicted vs Actual"
        )

        metrics = f"MAE: {mae:.4f}\nMSE: {mse:.4f}\nR2: {r2:.4f}"
        return fig, metrics


# =====================================================
# BUSINESS GLOSSARY
# =====================================================

GLOSSARY = """
## Practical Business Interpretation

**Confusion Matrix** — shows correct vs incorrect predictions.

**Precision** — how often predicted positives are correct.

**Recall** — how many real positives are captured.

**F1 Score** — balance of precision and recall.

**MAE** — average prediction error.

**MSE** — penalizes large errors more.

**R²** — how much variance model explains.
"""


# =====================================================
# UI
# =====================================================

with gr.Blocks(title="Robust AutoML Champion System") as app:

    df_state = gr.State()
    champion_state = gr.State()
    task_state = gr.State()
    Xtest_state = gr.State()
    ytest_state = gr.State()
    labelenc_state = gr.State()

    gr.Markdown("# End-to-End Automated ML Pipeline")

    with gr.Tabs():

        # ---------------- DATA ----------------
        with gr.Tab("1. Data & Preprocessing"):
            file_input = gr.File(file_types=[".csv"])
            load_btn = gr.Button("Load Data")

            preview = gr.Dataframe(label="Preview")
            health = gr.Dataframe(label="Data Health")
            target_dropdown = gr.Dropdown(label="Target Column")

            load_btn.click(
                load_data,
                inputs=file_input,
                outputs=[
                    df_state,
                    preview,
                    health,
                    target_dropdown,
                    champion_state,
                    task_state,
                    Xtest_state,
                    ytest_state,
                    labelenc_state
                ]
            )

        # ---------------- VISUAL ----------------
        with gr.Tab("2. Visual Analysis"):
            viz_choice = gr.Dropdown([
                "Correlation Heatmap",
                "Target Distribution",
                "Feature Importance"
            ])
            viz_btn = gr.Button("Generate")
            plot_output = gr.Plot()

            viz_btn.click(
                generate_visual,
                inputs=[df_state, target_dropdown, viz_choice],
                outputs=plot_output
            )

        # ---------------- TOURNAMENT ----------------
        with gr.Tab("3. Champion Model Race"):
            run_btn = gr.Button("Run Tournament")
            leaderboard = gr.Dataframe(label="Leaderboard")
            champion_name = gr.Textbox(label="Champion Model")

            run_btn.click(
                run_tournament,
                inputs=[df_state, target_dropdown],
                outputs=[
                    leaderboard,
                    champion_name,
                    champion_state,
                    task_state,
                    Xtest_state,
                    ytest_state,
                    labelenc_state
                ]
            )

        # ---------------- EVALUATION ----------------
        with gr.Tab("4. Evaluation & Glossary"):
            eval_btn = gr.Button("Evaluate Champion")
            result_plot = gr.Plot()
            result_text = gr.Textbox(lines=12)

            eval_btn.click(
                evaluate_model,
                inputs=[
                    champion_state,
                    task_state,
                    Xtest_state,
                    ytest_state,
                    labelenc_state
                ],
                outputs=[result_plot, result_text]
            )

            gr.Markdown(GLOSSARY)


app.launch()
