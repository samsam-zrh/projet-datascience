import html
import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from rs_project.config import (
    CLASSIFICATION_IMPORTANCE_PATH,
    CLASSIFICATION_METRICS_PATH,
    CLUSTER_PROFILE_PATH,
    CUSTOMER_FEATURES_PATH,
    DAILY_CONSUMPTION_PATH,
    FORECAST_METRICS_BY_TYPE_PATH,
    FORECAST_METRICS_PATH,
    FORECAST_PREDICTIONS_PATH,
    GENERATION_DAILY_PATH,
    GENERATION_METRICS_PATH,
    PCA_PROJECTION_PATH,
    PROFILE_TEMPLATES_PATH,
    SILHOUETTE_SCORES_PATH,
    SUMMARY_METRICS_PATH,
)
from rs_project.generation import generate_synthetic_daily_curves

st.set_page_config(page_title="RES2-6-9 AI Dashboard", layout="wide")

BG = "#020617"
PANEL = "#0b1120"
PANEL_SOFT = "#111827"
BORDER = "#1f2937"
TEXT = "#e5eefc"
TEXT_MUTED = "#8ea2c0"
ACCENT = "#15c39a"
ACCENT_2 = "#ff8a3d"
ACCENT_3 = "#61a5ff"
GRID = "rgba(148, 163, 184, 0.18)"

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(21,195,154,0.14), transparent 28%),
            radial-gradient(circle at top right, rgba(255,138,61,0.12), transparent 26%),
            radial-gradient(circle at bottom left, rgba(97,165,255,0.10), transparent 24%),
            #020617;
        color: #e5eefc;
    }
    .block-container {
        max-width: 1320px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    [data-testid="stSidebar"] {
        background:
            linear-gradient(180deg, rgba(8,15,29,0.98) 0%, rgba(2,6,23,1) 100%);
        border-right: 1px solid rgba(148,163,184,0.10);
    }
    [data-testid="stSidebar"] * {
        color: #e5eefc !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        background: transparent;
    }
    h1, h2, h3, h4, h5, h6, p, li, label, span, div {
        color: #e5eefc;
    }
    .hero-shell {
        padding: 1.7rem 1.8rem;
        border-radius: 28px;
        background:
            linear-gradient(135deg, rgba(10,15,28,0.98) 0%, rgba(9,23,33,0.96) 55%, rgba(15,78,76,0.92) 100%);
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 20px 55px rgba(0,0,0,0.35);
        margin-bottom: 1.15rem;
    }
    .hero-kicker {
        text-transform: uppercase;
        letter-spacing: 0.18em;
        font-size: 0.78rem;
        color: #7dd3fc;
        margin-bottom: 0.75rem;
    }
    .hero-title {
        font-size: 2.45rem;
        line-height: 1.02;
        font-weight: 700;
        max-width: 14ch;
        margin-bottom: 0.75rem;
        color: #f8fafc;
    }
    .hero-text {
        color: rgba(229,238,252,0.82);
        font-size: 1rem;
        line-height: 1.5;
        max-width: 60ch;
        margin: 0;
    }
    .metric-tile {
        min-height: 128px;
        padding: 1rem 1.05rem;
        border-radius: 22px;
        background: linear-gradient(180deg, rgba(15,23,42,0.96), rgba(11,17,32,0.96));
        border: 1px solid rgba(148,163,184,0.16);
        box-shadow: 0 14px 32px rgba(0,0,0,0.25);
    }
    .metric-kicker {
        color: #8ea2c0;
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.45rem;
    }
    .metric-value {
        font-size: 2.05rem;
        font-weight: 700;
        color: #f8fafc;
        line-height: 1;
        margin-bottom: 0.45rem;
    }
    .metric-caption {
        color: #8ea2c0;
        font-size: 0.92rem;
        line-height: 1.4;
    }
    .panel-box {
        border-radius: 24px;
        background: linear-gradient(180deg, rgba(11,17,32,0.95), rgba(6,11,23,0.98));
        border: 1px solid rgba(148,163,184,0.14);
        padding: 1rem 1.1rem 1.05rem 1.1rem;
        box-shadow: 0 14px 32px rgba(0,0,0,0.22);
        margin-bottom: 0.9rem;
    }
    .panel-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #f8fafc;
        margin-bottom: 0.25rem;
    }
    .panel-subtitle {
        font-size: 0.92rem;
        color: #8ea2c0;
        margin-bottom: 0.8rem;
        line-height: 1.45;
    }
    .insight-strip {
        border-left: 4px solid #15c39a;
        background: rgba(21,195,154,0.08);
        padding: 0.9rem 1rem;
        border-radius: 16px;
        color: #d8fff5;
        margin-bottom: 0.9rem;
    }
    .soft-list {
        margin: 0;
        padding-left: 1.2rem;
        color: #d7e3f4;
    }
    .soft-list li {
        margin-bottom: 0.45rem;
        line-height: 1.45;
        color: #d7e3f4;
    }
    .dark-table-wrap {
        width: 100%;
        overflow-x: auto;
        border-radius: 18px;
        border: 1px solid rgba(148,163,184,0.14);
        background: rgba(15,23,42,0.70);
    }
    table.dark-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.92rem;
    }
    table.dark-table th {
        text-align: left;
        background: rgba(21,195,154,0.10);
        color: #dff9f1;
        padding: 0.72rem 0.75rem;
        border-bottom: 1px solid rgba(148,163,184,0.14);
        position: sticky;
        top: 0;
    }
    table.dark-table td {
        color: #e5eefc;
        padding: 0.7rem 0.75rem;
        border-bottom: 1px solid rgba(148,163,184,0.08);
        background: rgba(15,23,42,0.26);
    }
    table.dark-table tr:nth-child(even) td {
        background: rgba(15,23,42,0.46);
    }
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    [data-testid="stDateInput"] > div > div,
    [data-testid="stNumberInput"] > div > div {
        background: rgba(15,23,42,0.94) !important;
        border: 1px solid rgba(148,163,184,0.16) !important;
        color: #f8fafc !important;
    }
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stNumberInput"] input {
        color: #f8fafc !important;
    }
    .stSlider [data-baseweb="slider"] {
        padding-top: 0.2rem;
    }
    .stMarkdown code {
        color: #9be7d6;
        background: rgba(21,195,154,0.10);
        border: 1px solid rgba(21,195,154,0.12);
        border-radius: 6px;
        padding: 0.14rem 0.35rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _load_csv(path: Path, parse_dates: list[str] | None = None) -> pd.DataFrame:
    if not path.exists():
        st.error(
            "Les artefacts du projet sont absents. Lance d'abord "
            "`python scripts/train_pipeline.py`."
        )
        st.stop()
    return pd.read_csv(path, parse_dates=parse_dates)


@st.cache_data
def load_assets():
    if not SUMMARY_METRICS_PATH.exists():
        st.error(
            "Le pipeline n'a pas encore ete execute. Lance "
            "`python scripts/train_pipeline.py`."
        )
        st.stop()

    summary = json.loads(SUMMARY_METRICS_PATH.read_text(encoding="utf-8"))
    return {
        "summary": summary,
        "daily": _load_csv(DAILY_CONSUMPTION_PATH, parse_dates=["date"]),
        "features": _load_csv(CUSTOMER_FEATURES_PATH),
        "silhouette": _load_csv(SILHOUETTE_SCORES_PATH),
        "cluster_profile": _load_csv(CLUSTER_PROFILE_PATH),
        "pca": _load_csv(PCA_PROJECTION_PATH),
        "classification_metrics": _load_csv(CLASSIFICATION_METRICS_PATH),
        "classification_importance": _load_csv(CLASSIFICATION_IMPORTANCE_PATH),
        "forecast_predictions": _load_csv(FORECAST_PREDICTIONS_PATH, parse_dates=["date"]),
        "forecast_metrics": _load_csv(FORECAST_METRICS_PATH),
        "forecast_metrics_by_type": _load_csv(FORECAST_METRICS_BY_TYPE_PATH),
        "profile_templates": _load_csv(PROFILE_TEMPLATES_PATH),
        "generation_daily": _load_csv(GENERATION_DAILY_PATH, parse_dates=["date"]),
        "generation_metrics": _load_csv(GENERATION_METRICS_PATH),
    }


def metric_tile(title: str, value: str, caption: str):
    st.markdown(
        f"""
        <div class="metric-tile">
            <div class="metric-kicker">{html.escape(title)}</div>
            <div class="metric-value">{html.escape(value)}</div>
            <div class="metric-caption">{html.escape(caption)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def panel_header(title: str, subtitle: str | None = None):
    text = f'<div class="panel-title">{html.escape(title)}</div>'
    if subtitle:
        text += f'<div class="panel-subtitle">{html.escape(subtitle)}</div>'
    st.markdown(f'<div class="panel-box">{text}</div>', unsafe_allow_html=True)


def render_panel(title: str, subtitle: str | None = None, body_html: str = ""):
    inner = f'<div class="panel-title">{html.escape(title)}</div>'
    if subtitle:
        inner += f'<div class="panel-subtitle">{html.escape(subtitle)}</div>'
    inner += body_html
    st.markdown(f'<div class="panel-box">{inner}</div>', unsafe_allow_html=True)


def format_table(df: pd.DataFrame, decimals: int = 3) -> str:
    work = df.copy()
    for column in work.columns:
        if pd.api.types.is_numeric_dtype(work[column]):
            if pd.api.types.is_integer_dtype(work[column]):
                work[column] = work[column].map(lambda value: f"{int(value)}")
            else:
                work[column] = work[column].map(lambda value: f"{value:.{decimals}f}")
        else:
            work[column] = work[column].astype(str)

    header = "".join(f"<th>{html.escape(str(column))}</th>" for column in work.columns)
    rows = []
    for _, row in work.iterrows():
        cells = "".join(f"<td>{html.escape(str(value))}</td>" for value in row.tolist())
        rows.append(f"<tr>{cells}</tr>")

    return (
        '<div class="dark-table-wrap">'
        '<table class="dark-table">'
        f"<thead><tr>{header}</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table></div>"
    )


def apply_dark_layout(
    fig: go.Figure,
    title: str | None = None,
    xaxis_title: str | None = None,
    yaxis_title: str | None = None,
):
    fig.update_layout(
        title=title,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT),
        margin=dict(l=30, r=20, t=55, b=30),
        xaxis=dict(
            title=xaxis_title,
            gridcolor=GRID,
            linecolor=GRID,
            zerolinecolor=GRID,
            tickfont=dict(color=TEXT_MUTED),
            title_font=dict(color=TEXT),
        ),
        yaxis=dict(
            title=yaxis_title,
            gridcolor=GRID,
            linecolor=GRID,
            zerolinecolor=GRID,
            tickfont=dict(color=TEXT_MUTED),
            title_font=dict(color=TEXT),
        ),
        legend=dict(font=dict(color=TEXT)),
    )
    return fig


def render_confusion_matrix(matrix: list[list[int]], title: str):
    fig = go.Figure(
        data=go.Heatmap(
            z=matrix,
            x=["Pred RP", "Pred RS"],
            y=["True RP", "True RS"],
            text=matrix,
            texttemplate="%{text}",
            colorscale=[
                [0.0, "#0f172a"],
                [0.35, "#113446"],
                [0.7, "#0f766e"],
                [1.0, "#15c39a"],
            ],
            showscale=False,
        )
    )
    fig.update_traces(textfont={"color": "#f8fafc", "size": 16})
    fig.update_yaxes(autorange="reversed")
    apply_dark_layout(fig, title=title)
    st.plotly_chart(fig, use_container_width=True)


assets = load_assets()
summary = assets["summary"]
best_forecast_row = assets["forecast_metrics"].iloc[0]
best_classification_row = assets["classification_metrics"].iloc[0]

page = st.sidebar.radio(
    "Rubrique",
    ["Accueil", "Clustering", "Classification", "Forecasting", "Generation"],
)

st.sidebar.markdown("## RES2-6-9")
st.sidebar.markdown("Detection, prediction et generation de profils residentiels")
st.sidebar.caption("Theme sombre integral pour la soutenance")

if page == "Accueil":
    st.markdown(
        """
        <div class="hero-shell">
            <div class="hero-kicker">AI project / Enedis open data</div>
            <div class="hero-title">Peut-on reconnaitre une residence secondaire uniquement via sa courbe de charge ?</div>
            <p class="hero-text">
                Oui, dans une large mesure. Le projet montre qu'en capturant correctement
                l'intermittence, les gaps de presence et les rythmes saisonniers, on separe
                deja tres bien les profils RS et RP, puis on peut construire une chaine
                complete de classification, forecasting et generation.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        metric_tile("Clients", str(summary["data"]["n_customers"]), "Evaluation finale equilibree")
    with m2:
        metric_tile("F1 clustering", f"{summary['clustering']['metrics_vs_reference']['f1']:.3f}", "Pseudo-labels vs reference")
    with m3:
        metric_tile("F1 classification", f"{best_classification_row['reference_f1']:.3f}", best_classification_row["model"])
    with m4:
        metric_tile("RMSE forecasting", f"{best_forecast_row['rmse']:.3f}", best_forecast_row["model"])

    st.markdown(
        """
        <div class="insight-strip">
            Le coeur du signal est simple: une residence secondaire laisse des traces d'absence
            plus longues. C'est ce signal qui porte le clustering, puis toute la suite du pipeline.
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.05, 1.15])
    with left:
        balance = pd.Series(summary["data"]["selected_ids_per_class"]).rename("count")
        fig = px.bar(
            balance.reset_index(),
            x="index",
            y="count",
            color="index",
            color_discrete_map={"RP": ACCENT, "RS": ACCENT_2},
        )
        fig.update_traces(marker_line_width=0)
        apply_dark_layout(
            fig,
            title="Jeu d'evaluation equilibre",
            xaxis_title="Type de client",
            yaxis_title="Nombre de clients",
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with right:
        render_panel(
            "Architecture du projet",
            "Chaque brique du sujet a ete traitee dans une logique de soutenance claire.",
            """
            <ul class="soft-list">
                <li><b>Clustering</b> sur un espace metier resserre: runs, gaps et intensite d'activite.</li>
                <li><b>Classification</b> avec comparaison de plusieurs modeles supervises.</li>
                <li><b>Forecasting</b> quotidien avec lags, moyennes glissantes et calendrier cyclique.</li>
                <li><b>Generation</b> conditionnelle par type de client, week-end et saison.</li>
                <li><b>Dashboard</b> Streamlit et support de presentation pour l'oral.</li>
            </ul>
            """,
        )

if page == "Clustering":
    top1, top2, top3, top4 = st.columns(4)
    with top1:
        metric_tile("Accuracy", f"{summary['clustering']['metrics_vs_reference']['accuracy']:.3f}", "Tous clients")
    with top2:
        metric_tile("Balanced acc.", f"{summary['clustering']['metrics_vs_reference']['balanced_accuracy']:.3f}", "Jeu equilibre")
    with top3:
        metric_tile("Precision RS", f"{summary['clustering']['metrics_vs_reference']['precision']:.3f}", "Fausses alertes faibles")
    with top4:
        metric_tile("Recall RS", f"{summary['clustering']['metrics_vs_reference']['recall']:.3f}", "RS retrouves")

    render_panel(
        "Clustering RS / RP",
        "Le k-means final n'utilise pas toutes les variables. Il se concentre sur l'intermittence, qui est le signal le plus robuste.",
        f"""
        <ul class="soft-list">
            <li>Espace retenu: <code>{", ".join(summary["clustering"]["clustering_feature_columns"])}</code></li>
            <li>Idee: les RS ont des periodes d'absence plus longues et des episodes de presence plus concentres.</li>
            <li>Validation: comparaison directe avec la reference fournie sur le meme jeu equilibre.</li>
        </ul>
        """,
    )

    col1, col2 = st.columns([0.9, 1.2])
    with col1:
        fig = px.line(
            assets["silhouette"],
            x="k",
            y="silhouette_score",
            markers=True,
        )
        fig.update_traces(line_color=ACCENT, marker_color=ACCENT_2, marker_size=9)
        apply_dark_layout(fig, title="Score de silhouette selon k", xaxis_title="k", yaxis_title="Silhouette")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.scatter(
            assets["pca"],
            x="PC1",
            y="PC2",
            color="cluster_label_name",
            symbol="reference_label_name",
            color_discrete_map={"RP": ACCENT, "RS": ACCENT_2},
            hover_data=["id"],
        )
        apply_dark_layout(fig, title="Projection PCA des clients", xaxis_title="PC1", yaxis_title="PC2")
        st.plotly_chart(fig, use_container_width=True)

    render_confusion_matrix(
        summary["clustering"]["confusion_matrix_vs_reference"],
        "Matrice de confusion du clustering vs reference",
    )
    st.markdown(format_table(assets["cluster_profile"], decimals=4), unsafe_allow_html=True)

if page == "Classification":
    top1, top2, top3 = st.columns(3)
    with top1:
        metric_tile("Best model", summary["classification"]["best_model_name"], "Apprentissage des pseudo-labels")
    with top2:
        metric_tile("F1 vs reference", f"{best_classification_row['reference_f1']:.3f}", "Performance finale")
    with top3:
        metric_tile("Balanced test", str(summary["classification"]["balanced_test_size"]), "Evaluation RS/RP equilibree")

    render_panel(
        "Classification supervisee",
        "Les modeles apprennent les pseudo-labels du clustering, puis on regarde leur alignement avec la vraie reference.",
        """
        <ul class="soft-list">
            <li>Modeles compares: Logistic Regression, Random Forest, Extra Trees et MLP.</li>
            <li>Le MLP est le meilleur ici sur la reference, avec tres peu d'erreurs RS.</li>
            <li>Les variables les plus explicatives restent proches du signal d'intermittence.</li>
        </ul>
        """,
    )

    st.markdown(format_table(assets["classification_metrics"], decimals=3), unsafe_allow_html=True)

    col1, col2 = st.columns([1.05, 0.95])
    with col1:
        fig = px.bar(
            assets["classification_metrics"],
            x="model",
            y="reference_f1",
            color="model",
            text_auto=".3f",
            color_discrete_sequence=[ACCENT, ACCENT_2, ACCENT_3, "#d946ef"],
        )
        apply_dark_layout(fig, title="F1-score sur le test equilibre", xaxis_title="Modele", yaxis_title="F1")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        render_confusion_matrix(
            summary["classification"]["best_confusion_matrix_vs_reference"],
            f"Confusion matrix - {summary['classification']['best_model_name']}",
        )

    available_models = assets["classification_importance"]["model"].drop_duplicates().tolist()
    model_name = st.selectbox("Modele pour l'importance des variables", available_models)
    importance = assets["classification_importance"].loc[
        assets["classification_importance"]["model"] == model_name
    ].head(12)
    fig = px.bar(
        importance.sort_values("importance"),
        x="importance",
        y="feature",
        orientation="h",
        color="importance",
        color_continuous_scale=["#143044", "#1e6d75", ACCENT],
    )
    fig.update_layout(coloraxis_showscale=False)
    apply_dark_layout(fig, title=f"Top variables - {model_name}", xaxis_title="Importance", yaxis_title="Variable")
    st.plotly_chart(fig, use_container_width=True)

if page == "Forecasting":
    top1, top2, top3 = st.columns(3)
    with top1:
        metric_tile("Best model", summary["forecasting"]["best_model_name"], "Prediction quotidienne")
    with top2:
        metric_tile("MAE", f"{best_forecast_row['mae']:.3f} kWh", "Erreur moyenne absolue")
    with top3:
        metric_tile("RMSE", f"{best_forecast_row['rmse']:.3f} kWh", "Erreur quadratique")

    render_panel(
        "Forecasting quotidien",
        "Le forecasting est evalue avec un split temporel, donc sans fuite vers le futur.",
        """
        <ul class="soft-list">
            <li>Features: lags 1 a 28 jours, moyennes glissantes, week-end, mois et jour de l'annee en codage cyclique.</li>
            <li>Le boosting en log stabilise mieux les pics de consommation, surtout en hiver.</li>
            <li>La baseline saisonniere reste un point de comparaison utile, mais nettement moins performante.</li>
        </ul>
        """,
    )

    col1, col2 = st.columns([0.95, 1.05])
    with col1:
        st.markdown(format_table(assets["forecast_metrics"], decimals=3), unsafe_allow_html=True)
    with col2:
        fig = px.bar(
            assets["forecast_metrics"],
            x="model",
            y="rmse",
            color="model",
            text_auto=".3f",
            color_discrete_sequence=[ACCENT, ACCENT_2, ACCENT_3, "#d946ef", "#64748b"],
        )
        apply_dark_layout(fig, title="Comparaison RMSE", xaxis_title="Modele", yaxis_title="RMSE (kWh)")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown(format_table(assets["forecast_metrics_by_type"], decimals=3), unsafe_allow_html=True)

    customer_ids = sorted(assets["forecast_predictions"]["id"].unique().tolist())
    selected_id = st.selectbox("Client a visualiser", customer_ids)
    view = assets["forecast_predictions"].loc[
        assets["forecast_predictions"]["id"] == selected_id
    ].sort_values("date")
    model_columns = [
        column
        for column in view.columns
        if column
        not in {"id", "date", "daily_kwh", "cluster_label", "reference_label", "customer_type_name"}
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=view["date"],
            y=view["daily_kwh"],
            mode="lines+markers",
            name="Reel",
            line=dict(color="#f8fafc", width=3),
        )
    )
    palette = [ACCENT, ACCENT_2, ACCENT_3, "#d946ef", "#facc15"]
    for idx, column in enumerate(model_columns):
        fig.add_trace(
            go.Scatter(
                x=view["date"],
                y=view[column],
                mode="lines",
                name=column,
                line=dict(color=palette[idx % len(palette)], width=2.2),
            )
        )
    apply_dark_layout(fig, title=f"Exemple de prevision - client {selected_id}", xaxis_title="Date", yaxis_title="kWh / jour")
    st.plotly_chart(fig, use_container_width=True)

if page == "Generation":
    top1, top2 = st.columns(2)
    with top1:
        metric_tile("Generation", "Conditionnelle", "Type, saison et week-end")
    with top2:
        metric_tile("Profile RMSE", f"{summary['generation']['mean_profile_rmse']:.5f}", "Similarite moyenne avec le reel")

    render_panel(
        "Generation conditionnelle de courbes",
        "Le generateur sample une energie journaliere plausible puis reconstruit une forme demi-horaire avec un bruit controle.",
        """
        <ul class="soft-list">
            <li>Conditionnement par type de client, saison et week-end.</li>
            <li>Base empirique issue des distributions reelles de consommation journaliere.</li>
            <li>Objectif: produire des courbes plausibles, pas seulement des moyennes plates.</li>
        </ul>
        """,
    )

    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
    with c1:
        type_name = st.selectbox("Type de client", ["RP", "RS"])
    with c2:
        n_days = st.slider("Horizon (jours)", min_value=7, max_value=60, value=14)
    with c3:
        seed = st.number_input("Seed", min_value=0, value=42, step=1)
    with c4:
        start_date = st.date_input("Date de depart")

    type_id = 0 if type_name == "RP" else 1
    synthetic = generate_synthetic_daily_curves(
        assets["profile_templates"],
        assets["generation_daily"],
        customer_type=type_id,
        n_days=n_days,
        start_date=pd.Timestamp(start_date),
        seed=int(seed),
    )

    left, right = st.columns([1, 1])
    with left:
        daily_energy = (
            synthetic.groupby("date", as_index=False)
            .agg(daily_kwh=("step_kwh", "sum"))
            .sort_values("date")
        )
        fig = px.bar(
            daily_energy,
            x="date",
            y="daily_kwh",
            color_discrete_sequence=[ACCENT],
        )
        fig.update_traces(marker_line_width=0)
        apply_dark_layout(fig, title="Energie synthetique par jour", xaxis_title="Date", yaxis_title="kWh / jour")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        mean_profile = (
            synthetic.groupby("slot", as_index=False)
            .agg(step_kwh=("step_kwh", "mean"))
            .sort_values("slot")
        )
        fig = px.line(
            mean_profile,
            x="slot",
            y="step_kwh",
            markers=True,
        )
        fig.update_traces(line_color=ACCENT_2, marker_color=ACCENT_2, marker_size=7)
        apply_dark_layout(fig, title="Profil demi-horaire moyen genere", xaxis_title="Slot 30 min", yaxis_title="kWh / pas")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown(format_table(assets["generation_metrics"], decimals=4), unsafe_allow_html=True)
