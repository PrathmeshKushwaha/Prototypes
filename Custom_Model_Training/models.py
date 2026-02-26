# models.py

import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    r2_score, mean_absolute_error, mean_squared_error,
    f1_score, classification_report, confusion_matrix,
    precision_recall_curve
)

from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.svm import SVC

try:
    from xgboost import XGBRegressor
    XGB_AVAILABLE = True
except:
    XGB_AVAILABLE = False


def get_models(task):
    if task == "classification":
        return {
            "LogisticRegression": LogisticRegression(max_iter=1000),
            "RandomForest": RandomForestClassifier(),
            "HistGradientBoosting": HistGradientBoostingClassifier(),
            "SVC": SVC(probability=True)
        }

    models = {
        "Ridge": Ridge(),
        "RandomForest": RandomForestRegressor(),
        "HistGradientBoosting": HistGradientBoostingRegressor()
    }

    if XGB_AVAILABLE:
        models["XGBoost"] = XGBRegressor()

    return models


def run_model_tournament(X, y, preprocessor, task, progress=None):
    if X is None:
        raise ValueError("No data available.")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    models = get_models(task)

    results = []
    best_score = -np.inf
    champion = None
    champion_name = None

    total = len(models)

    for i, (name, model) in enumerate(models.items()):
        if progress:
            progress((i / total), desc=f"Training {name}")

        try:
            pipe = Pipeline([
                ("prep", preprocessor),
                ("model", model)
            ])

            pipe.fit(X_train, y_train)
            preds = pipe.predict(X_test)

            if task == "classification":
                score = f1_score(y_test, preds, average="weighted")
            else:
                score = r2_score(y_test, preds)

            results.append({"Model": name, "Score": score})

            if score > best_score:
                best_score = score
                champion = pipe
                champion_name = name

        except Exception as e:
            results.append({"Model": name, "Score": f"Error: {str(e)}"})

    leaderboard = pd.DataFrame(results).sort_values(
        "Score", ascending=False, na_position="last"
    )

    return champion, champion_name, leaderboard, X_test, y_test


# ---------- Evaluation ----------

import plotly.graph_objects as go


def classification_evaluation(model, X_test, y_test):
    preds = model.predict(X_test)

    cm = confusion_matrix(y_test, preds)

    fig_cm = go.Figure(data=go.Heatmap(z=cm))
    fig_cm.update_layout(title="Confusion Matrix")

    report = classification_report(y_test, preds)

    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(X_test)[:, 1]
        precision, recall, _ = precision_recall_curve(y_test, probs)

        fig_pr = go.Figure()
        fig_pr.add_scatter(x=recall, y=precision, mode="lines")
        fig_pr.update_layout(title="Precision-Recall Curve")
    else:
        fig_pr = None

    return fig_cm, report, fig_pr


def regression_evaluation(model, X_test, y_test):
    preds = model.predict(X_test)

    mae = mean_absolute_error(y_test, preds)
    mse = mean_squared_error(y_test, preds)
    r2 = r2_score(y_test, preds)

    fig_pred = go.Figure()
    fig_pred.add_scatter(x=y_test, y=preds, mode="markers")
    fig_pred.update_layout(title="Actual vs Predicted")

    residuals = y_test - preds

    fig_res = go.Figure()
    fig_res.add_histogram(x=residuals)
    fig_res.update_layout(title="Residual Distribution")

    metrics = f"MAE: {mae:.3f}\nMSE: {mse:.3f}\nR2: {r2:.3f}"

    return fig_pred, fig_res, metrics


# ---------- Insights ----------

def generate_insights(task, leaderboard):
    if leaderboard is None or leaderboard.empty:
        return "No results available."

    best = leaderboard.iloc[0]

    if task == "classification":
        return (
            f"Best model: {best['Model']}.\n"
            "Weighted F1 measures balance between precision and recall.\n"
            "Higher score means fewer false approvals/rejections in business decisions."
        )

    return (
        f"Best model: {best['Model']}.\n"
        "MAE shows average prediction error.\n"
        "Lower MAE is critical in pricing, loans, and forecasting."
    )
