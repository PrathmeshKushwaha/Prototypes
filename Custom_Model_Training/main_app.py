# main_app.py

import gradio as gr
import pandas as pd

from processing import load_dataframe, data_health_report, prepare_data
from models import (
    run_model_tournament,
    classification_evaluation,
    regression_evaluation,
    generate_insights
)
from visuals import (
    correlation_heatmap,
    target_distribution,
    box_plots,
    scatter_matrix
)


# ---------- Load Data ----------

def load_data(file):
    try:
        df = load_dataframe(file)
        health = data_health_report(df)

        return (
            df,
            health,
            gr.update(choices=list(df.columns), value=list(df.columns)[0])
        )
    except Exception as e:
        raise gr.Error(str(e))


# ---------- Visuals ----------

def generate_visual(df, target, vis_type):
    if df is None:
        raise gr.Error("Upload data first.")

    if not target:
        raise gr.Error("Select target column.")

    if vis_type == "Correlation Heatmap":
        return correlation_heatmap(df)

    if vis_type == "Target Distribution":
        return target_distribution(df, target)

    if vis_type == "Box Plots":
        return box_plots(df)

    if vis_type == "Scatter Matrix":
        return scatter_matrix(df)


# ---------- Training ----------

def run_training(df, target, progress=gr.Progress()):
    if df is None:
        raise gr.Error("Upload dataset first.")

    X, y, task, preprocessor, _ = prepare_data(df, target)

    champion, name, leaderboard, X_test, y_test = run_model_tournament(
        X, y, preprocessor, task, progress
    )

    insights = generate_insights(task, leaderboard)

    return champion, X_test, y_test, task, leaderboard, name, insights


# ---------- Evaluation ----------

def evaluate_model(model, X_test, y_test, task):
    if model is None:
        raise gr.Error("Train model first.")

    if task == "classification":
        fig_cm, report, fig_pr = classification_evaluation(model, X_test, y_test)

        # Ensure plots always go to plot components
        if fig_pr is None:
            fig_pr = None  # empty second plot if model has no probabilities

        return fig_cm, fig_pr, report

    else:
        fig_pred, fig_res, metrics = regression_evaluation(model, X_test, y_test)
        return fig_pred, fig_res, metrics



# ---------- UI ----------

with gr.Blocks() as app:

    df_state = gr.State()
    model_state = gr.State()
    X_test_state = gr.State()
    y_test_state = gr.State()
    task_state = gr.State()

    gr.Markdown("# Automated ML Pipeline")

    with gr.Tabs():

        # ---------- Tab 1 ----------
        with gr.Tab("Data & Preprocessing"):
            file_input = gr.File(file_types=[".csv"])
            load_btn = gr.Button("Load Data")

            target_dropdown = gr.Dropdown(label="Target Column")
            health_table = gr.Dataframe()

            load_btn.click(
                load_data,
                inputs=file_input,
                outputs=[df_state, health_table, target_dropdown]
            )

        # ---------- Tab 2 ----------
        with gr.Tab("Visual Analysis"):
            vis_dropdown = gr.Dropdown(
                ["Correlation Heatmap", "Target Distribution", "Box Plots", "Scatter Matrix"]
            )
            vis_btn = gr.Button("Generate Plot")
            vis_output = gr.Plot()

            vis_btn.click(
                generate_visual,
                inputs=[df_state, target_dropdown, vis_dropdown],
                outputs=vis_output
            )

        # ---------- Tab 3 ----------
        with gr.Tab("Champion Model Race"):
            train_btn = gr.Button("Run Tournament")
            leaderboard = gr.Dataframe()
            champion_name = gr.Textbox(label="Champion Model")
            insights_box = gr.Textbox(label="Insights")

            train_btn.click(
                run_training,
                inputs=[df_state, target_dropdown],
                outputs=[
                    model_state,
                    X_test_state,
                    y_test_state,
                    task_state,
                    leaderboard,
                    champion_name,
                    insights_box
                ]
            )

        # ---------- Tab 4 ----------
        with gr.Tab("Evaluation"):
            eval_btn = gr.Button("Evaluate Champion")
            plot1 = gr.Plot()
            plot2 = gr.Plot()
            text_out = gr.Textbox()

            eval_btn.click(
                evaluate_model,
                inputs=[model_state, X_test_state, y_test_state, task_state],
                outputs=[plot1, plot2, text_out]
            )


app.launch()
