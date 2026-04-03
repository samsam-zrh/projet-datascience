import json
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PRESENTATION_DIR = PROJECT_ROOT / "artifacts" / "presentation"
ASSETS_DIR = PRESENTATION_DIR / "assets"
SUMMARY_PATH = PROJECT_ROOT / "artifacts" / "summary_metrics.json"
IMPORTANCE_PATH = PROJECT_ROOT / "data" / "processed" / "classification_feature_importance.csv"
OUTPUT_PATH = PRESENTATION_DIR / "presentation_soutenance_auto.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

TITLE_FONT = "Aptos Display"
BODY_FONT = "Aptos"

BG = "F7F8FC"
CARD = "FFFFFF"
CARD_SOFT = "F1F5F9"
BORDER = "D9E2EC"
TEXT = "172033"
TEXT_MUTED = "5E6B84"
TEAL = "0F766E"
ORANGE = "EA580C"
BLUE = "2563EB"
GOLD = "CA8A04"


def rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def load_summary() -> dict:
    if not SUMMARY_PATH.exists():
        raise FileNotFoundError(
            "Le fichier summary_metrics.json est absent. Lance d'abord `python scripts/train_pipeline.py`."
        )
    return json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))


def load_feature_importance() -> list[str]:
    if not IMPORTANCE_PATH.exists():
        return []
    df = pd.read_csv(IMPORTANCE_PATH)
    for model_name in ["Logistic regression", "Extra trees", "Random forest"]:
        subset = df.loc[df["model"] == model_name].head(5)
        if not subset.empty:
            return subset["feature"].tolist()
    return []


def display_model_name(name: str) -> str:
    mapping = {
        "HistGradientBoosting": "Boosting hist.",
        "Logistic regression": "Regr. logistique",
        "Random forest": "Foret aleatoire",
        "Extra trees": "Extra Trees",
    }
    return mapping.get(name, name)


def asset(name: str) -> Path:
    path = ASSETS_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Image introuvable: {path}")
    return path


def add_background(slide) -> None:
    rect = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    rect.fill.solid()
    rect.fill.fore_color.rgb = rgb(BG)
    rect.line.fill.background()

    line = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        Inches(0),
        Inches(0),
        Inches(13.333),
        Inches(0.12),
    )
    line.fill.solid()
    line.fill.fore_color.rgb = rgb(TEAL)
    line.line.fill.background()


def add_card(slide, left, top, width, height, fill=CARD):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        left,
        top,
        width,
        height,
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(BORDER)
    return shape


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text,
    *,
    font_size=20,
    color=TEXT,
    bold=False,
    align=PP_ALIGN.LEFT,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    run = p.runs[0]
    run.font.name = TITLE_FONT if bold else BODY_FONT
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = rgb(color)
    return box


def add_bullets(slide, left, top, width, height, lines, *, font_size=16, color=TEXT):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    first = True
    for line in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.text = line
        p.level = 0
        p.bullet = True
        p.space_after = Pt(5)
        run = p.runs[0]
        run.font.name = BODY_FONT
        run.font.size = Pt(font_size)
        run.font.color.rgb = rgb(color)
    return box


def add_metric(slide, left, top, width, height, title, value, caption, accent, *, value_font_size=21):
    card = add_card(slide, left, top, width, height)
    tf = card.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Pt(12)
    tf.margin_top = Pt(10)
    tf.margin_right = Pt(8)

    p1 = tf.paragraphs[0]
    p1.text = title
    r1 = p1.runs[0]
    r1.font.name = BODY_FONT
    r1.font.size = Pt(10)
    r1.font.bold = True
    r1.font.color.rgb = rgb(TEXT_MUTED)

    p2 = tf.add_paragraph()
    p2.text = value
    r2 = p2.runs[0]
    r2.font.name = TITLE_FONT
    r2.font.size = Pt(value_font_size)
    r2.font.bold = True
    r2.font.color.rgb = rgb(accent)

    p3 = tf.add_paragraph()
    p3.text = caption
    r3 = p3.runs[0]
    r3.font.name = BODY_FONT
    r3.font.size = Pt(10)
    r3.font.color.rgb = rgb(TEXT)


def add_image(slide, image_path: Path, left, top, width, height):
    add_card(slide, left, top, width, height, fill=CARD)
    margin = Inches(0.08)
    slide.shapes.add_picture(
        str(image_path),
        left + margin,
        top + margin,
        width - 2 * margin,
        height - 2 * margin,
    )


def add_footer(slide, text: str):
    add_text(
        slide,
        Inches(0.55),
        Inches(7.02),
        Inches(12.0),
        Inches(0.18),
        text,
        font_size=9,
        color=TEXT_MUTED,
    )


def build_presentation() -> Path:
    summary = load_summary()
    top_features = load_feature_importance()
    clustering = summary["clustering"]["metrics_vs_reference"]
    classification = summary["classification"]
    forecasting = summary["forecasting"]
    generation = summary["generation"]

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.55), Inches(4.5), Inches(0.22), "PROJET IA / ENEDIS RES2-6-9", font_size=10, color=BLUE, bold=True)
    add_text(slide, Inches(0.72), Inches(0.95), Inches(7.2), Inches(1.35), "Détecter les résidences secondaires à partir des courbes de charge", font_size=29, color=TEXT, bold=True)
    add_text(slide, Inches(0.75), Inches(2.35), Inches(7.0), Inches(0.95), "Question à laquelle répond le projet : peut-on reconnaître une résidence principale ou secondaire à partir de la seule dynamique de consommation électrique ?", font_size=18, color=TEXT)
    add_card(slide, Inches(8.05), Inches(1.02), Inches(4.3), Inches(2.15), fill=CARD_SOFT)
    add_text(slide, Inches(8.35), Inches(1.35), Inches(3.7), Inches(0.18), "Réponse courte", font_size=12, color=TEAL, bold=True)
    add_text(slide, Inches(8.35), Inches(1.72), Inches(3.55), Inches(1.15), "Oui. Le meilleur signal vient de l'intermittence : les résidences secondaires présentent des périodes d'absence plus longues.", font_size=17, color=TEXT)
    add_metric(slide, Inches(0.75), Inches(4.20), Inches(2.20), Inches(1.45), "F1 clustering", f"{clustering['f1']:.3f}", "alignement avec la référence", TEAL)
    add_metric(slide, Inches(3.15), Inches(4.20), Inches(2.20), Inches(1.45), "Classification", display_model_name(classification["best_model_name"]), f"F1 = {classification['best_reference_f1']:.3f}", ORANGE, value_font_size=18)
    add_metric(slide, Inches(5.55), Inches(4.20), Inches(2.20), Inches(1.45), "Forecasting", display_model_name(forecasting["best_model_name"]), f"RMSE = {forecasting['best_rmse']:.3f}", BLUE, value_font_size=16)
    add_metric(slide, Inches(7.95), Inches(4.20), Inches(2.20), Inches(1.45), "Génération", f"{generation['mean_profile_rmse']:.5f}", "écart moyen de profil", GOLD)
    add_card(slide, Inches(10.55), Inches(4.12), Inches(1.75), Inches(1.55), fill=CARD_SOFT)
    add_text(slide, Inches(10.78), Inches(4.38), Inches(1.25), Inches(0.75), "72 RP\n72 RS", font_size=20, color=TEXT, bold=True, align=PP_ALIGN.CENTER)
    add_footer(slide, "Slide d'ouverture : question, réponse et résultats principaux.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(5.6), Inches(0.42), "1. Jeu de données et protocole d'évaluation", font_size=25, color=TEXT, bold=True)
    add_card(slide, Inches(0.75), Inches(1.25), Inches(4.2), Inches(2.1))
    add_text(slide, Inches(1.05), Inches(1.55), Inches(3.4), Inches(0.18), "But du projet", font_size=12, color=BLUE, bold=True)
    add_text(slide, Inches(1.05), Inches(1.88), Inches(3.35), Inches(1.0), "Distinguer les résidences principales (RP) et secondaires (RS), puis construire une chaîne complète avec classification, forecasting et génération.", font_size=18, color=TEXT)
    add_card(slide, Inches(5.20), Inches(1.25), Inches(2.9), Inches(2.1))
    add_text(slide, Inches(5.48), Inches(1.55), Inches(2.2), Inches(0.18), "Contraintes", font_size=12, color=ORANGE, bold=True)
    add_bullets(slide, Inches(5.48), Inches(1.88), Inches(2.15), Inches(1.1), ["pas de 30 minutes", "conversion en kWh", "jeu de labels déséquilibré"], font_size=16)
    add_image(slide, asset("balance.png"), Inches(8.45), Inches(1.18), Inches(3.85), Inches(2.40))
    add_card(slide, Inches(0.75), Inches(4.10), Inches(11.55), Inches(1.55), fill=CARD_SOFT)
    add_text(slide, Inches(1.02), Inches(4.40), Inches(10.9), Inches(0.20), "Choix méthodologique", font_size=12, color=TEAL, bold=True)
    add_text(slide, Inches(1.02), Inches(4.76), Inches(10.7), Inches(0.68), "J'utilise un sous-jeu équilibré de 72 RP et 72 RS pour évaluer proprement les modèles. Cela évite des métriques artificiellement bonnes dues à la surreprésentation des RP dans les 500 labels fournis.", font_size=17, color=TEXT)
    add_footer(slide, "Le protocole est explicité avant de montrer les modèles.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(4.8), Inches(0.42), "2. Pipeline du projet", font_size=25, color=TEXT, bold=True)
    steps = [
        ("Agrégation", "courbes demi-horaires vers énergie quotidienne"),
        ("Signal d'activité", "jours actifs / inactifs avec seuil adaptatif"),
        ("Intermittence", "runs, gaps, activité moyenne, absences longues"),
        ("Modélisation", "clustering, classification, forecasting et génération"),
    ]
    xs = [0.80, 3.20, 5.60, 8.00]
    accents = [BLUE, TEAL, ORANGE, GOLD]
    for (title, body), x_pos, accent in zip(steps, xs, accents):
        add_card(slide, Inches(x_pos), Inches(1.70), Inches(2.10), Inches(2.90), fill=CARD_SOFT)
        add_text(slide, Inches(x_pos + 0.18), Inches(1.98), Inches(1.72), Inches(0.20), title, font_size=14, color=accent, bold=True)
        add_text(slide, Inches(x_pos + 0.18), Inches(2.38), Inches(1.72), Inches(1.2), body, font_size=17, color=TEXT)
    add_card(slide, Inches(0.82), Inches(5.05), Inches(11.45), Inches(1.10))
    add_text(slide, Inches(1.08), Inches(5.35), Inches(10.9), Inches(0.48), "Point essentiel : le clustering ne doit pas utiliser trop de variables. Il fonctionne mieux quand on le centre sur les signatures d'occupation réellement interprétables.", font_size=18, color=TEXT)
    add_footer(slide, "Un slide simple pour situer toute la démarche.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(6.6), Inches(0.42), "3. Variables créées à partir des courbes", font_size=25, color=TEXT, bold=True)
    feature_cards = [
        ("Énergie et activité", ["énergie journalière", "jours actifs / inactifs", "active_day_rate"]),
        ("Gaps d'absence", ["mean_gap_len", "max_gap_len", "n_gaps"]),
        ("Runs d'occupation", ["mean_run_len", "max_run_len", "n_runs"]),
        ("Fréquence lente", ["fft_lowfreq_ratio", "cycles lents", "saisonnalité d'usage"]),
    ]
    positions = [(0.82, 1.38), (6.72, 1.38), (0.82, 3.42), (6.72, 3.42)]
    accents = [BLUE, ORANGE, TEAL, GOLD]
    for (title, lines), (x_pos, y_pos), accent in zip(feature_cards, positions, accents):
        add_card(slide, Inches(x_pos), Inches(y_pos), Inches(5.35), Inches(1.62), fill=CARD)
        add_text(slide, Inches(x_pos + 0.28), Inches(y_pos + 0.24), Inches(2.6), Inches(0.18), title, font_size=14, color=accent, bold=True)
        add_bullets(slide, Inches(x_pos + 0.28), Inches(y_pos + 0.56), Inches(4.55), Inches(0.80), lines, font_size=15)
    add_card(slide, Inches(0.82), Inches(5.63), Inches(11.45), Inches(0.62), fill=CARD_SOFT)
    add_text(slide, Inches(1.08), Inches(5.81), Inches(10.9), Inches(0.18), "Idée clé : on transforme une courbe brute en des indicateurs simples, stables et interprétables du mode d'occupation.", font_size=16, color=TEXT)
    add_footer(slide, "Cette slide explique d'où viennent les variables utilisées ensuite par les modèles.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(6.0), Inches(0.42), "4. Pourquoi le clustering fonctionne", font_size=25, color=TEXT, bold=True)
    add_image(slide, asset("silhouette.png"), Inches(0.75), Inches(1.18), Inches(3.90), Inches(2.65))
    add_image(slide, asset("pca.png"), Inches(4.95), Inches(1.12), Inches(4.35), Inches(2.95))
    add_card(slide, Inches(9.62), Inches(1.12), Inches(2.65), Inches(2.95), fill=CARD_SOFT)
    add_text(slide, Inches(9.88), Inches(1.40), Inches(2.05), Inches(0.18), "Variables retenues", font_size=12, color=BLUE, bold=True)
    add_bullets(slide, Inches(9.88), Inches(1.78), Inches(2.0), Inches(1.55), ["mean_gap_len", "max_gap_len", "active_day_rate", "mean_run_len", "n_runs"], font_size=15)
    add_card(slide, Inches(0.75), Inches(4.42), Inches(11.55), Inches(1.30), fill=CARD_SOFT)
    add_text(slide, Inches(1.02), Inches(4.74), Inches(10.9), Inches(0.52), "La séparation vient d'abord des périodes d'absence. La PCA sert à visualiser la structure, mais la décision finale du clustering reste pilotée par les variables d'intermittence.", font_size=17, color=TEXT)
    add_footer(slide, "Les graphes sont directement repris depuis les sorties du projet.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(4.8), Inches(0.42), "5. Résultats du clustering", font_size=25, color=TEXT, bold=True)
    add_image(slide, asset("clustering_cm.png"), Inches(0.78), Inches(1.18), Inches(3.55), Inches(3.05))
    add_metric(slide, Inches(4.60), Inches(1.22), Inches(2.05), Inches(1.35), "Accuracy", f"{clustering['accuracy']:.3f}", "tous clients", TEAL)
    add_metric(slide, Inches(6.90), Inches(1.22), Inches(2.05), Inches(1.35), "Balanced acc.", f"{clustering['balanced_accuracy']:.3f}", "jeu équilibré", BLUE)
    add_metric(slide, Inches(9.20), Inches(1.22), Inches(2.05), Inches(1.35), "Recall RS", f"{clustering['recall']:.3f}", "RS retrouvées", ORANGE)
    add_metric(slide, Inches(4.60), Inches(2.88), Inches(2.05), Inches(1.35), "Precision RS", f"{clustering['precision']:.3f}", "fausses alertes faibles", GOLD)
    add_metric(slide, Inches(6.90), Inches(2.88), Inches(2.05), Inches(1.35), "F1", f"{clustering['f1']:.3f}", "métrique finale", TEAL)
    add_card(slide, Inches(9.20), Inches(2.88), Inches(3.05), Inches(1.35), fill=CARD_SOFT)
    add_text(slide, Inches(9.46), Inches(3.14), Inches(2.5), Inches(0.56), "Les erreurs restantes viennent surtout de RS atypiques proches de profils RP peu occupés.", font_size=13, color=TEXT)
    add_card(slide, Inches(0.78), Inches(4.60), Inches(11.50), Inches(1.16))
    add_text(slide, Inches(1.02), Inches(4.90), Inches(10.9), Inches(0.45), "Le clustering est déjà suffisamment fiable pour servir de base à la pseudo-labellisation du reste du projet.", font_size=17, color=TEXT)
    add_footer(slide, "Une slide très lisible, centrée sur la matrice de confusion.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(5.4), Inches(0.42), "6. Classification supervisée", font_size=25, color=TEXT, bold=True)
    add_image(slide, asset("classification_bar.png"), Inches(0.75), Inches(1.15), Inches(4.25), Inches(2.95))
    add_image(slide, asset("classification_cm.png"), Inches(5.22), Inches(1.12), Inches(3.42), Inches(2.95))
    add_card(slide, Inches(8.92), Inches(1.12), Inches(3.35), Inches(2.95), fill=CARD_SOFT)
    add_text(slide, Inches(9.18), Inches(1.40), Inches(2.8), Inches(0.18), "Lecture", font_size=12, color=BLUE, bold=True)
    add_text(slide, Inches(9.18), Inches(1.78), Inches(2.75), Inches(0.30), f"Meilleur modèle : {classification['best_model_name']}", font_size=17, color=TEXT)
    add_text(slide, Inches(9.18), Inches(2.18), Inches(2.75), Inches(0.30), f"F1 vs référence : {classification['best_reference_f1']:.3f}", font_size=17, color=TEXT)
    if top_features:
        bullets = top_features[:5]
    else:
        bullets = ["n_runs", "max_gap_len", "mean_gap_len", "mean_run_len", "signal d'intermittence"]
    add_text(slide, Inches(9.18), Inches(2.56), Inches(2.7), Inches(0.18), "Variables utiles", font_size=12, color=TEXT_MUTED, bold=True)
    add_bullets(slide, Inches(9.18), Inches(2.84), Inches(2.7), Inches(1.02), bullets, font_size=13)
    add_card(slide, Inches(0.78), Inches(4.45), Inches(11.50), Inches(1.30))
    add_text(slide, Inches(1.02), Inches(4.78), Inches(10.9), Inches(0.52), "Une fois les pseudo-labels appris, on obtient un modèle rapide et exploitable, sans perdre l'intuition métier portée par les variables d'intermittence.", font_size=17, color=TEXT)
    add_footer(slide, "Je remplace le graphe d'importance vide par une lecture textuelle plus propre.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(4.8), Inches(0.42), "7. Forecasting quotidien", font_size=25, color=TEXT, bold=True)
    add_image(slide, asset("forecast_bar.png"), Inches(0.75), Inches(1.15), Inches(4.25), Inches(2.95))
    add_image(slide, asset("forecast_example.png"), Inches(5.15), Inches(1.10), Inches(7.15), Inches(3.05))
    add_metric(slide, Inches(0.80), Inches(4.48), Inches(2.25), Inches(1.25), "Meilleur modèle", display_model_name(forecasting["best_model_name"]), "split temporel", BLUE, value_font_size=15)
    add_metric(slide, Inches(3.30), Inches(4.48), Inches(2.10), Inches(1.25), "RMSE", f"{forecasting['best_rmse']:.3f}", "kWh", ORANGE)
    add_card(slide, Inches(5.65), Inches(4.48), Inches(6.60), Inches(1.25), fill=CARD_SOFT)
    add_text(slide, Inches(5.95), Inches(4.78), Inches(6.0), Inches(0.48), "Les variables de retard, les moyennes glissantes et le calendrier cyclique permettent de battre clairement la baseline saisonnière.", font_size=16, color=TEXT)
    add_footer(slide, "Le graphe exemple est repris tel quel, en version claire et lisible.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(5.4), Inches(0.42), "8. Génération conditionnelle", font_size=25, color=TEXT, bold=True)
    add_image(slide, asset("generation_panel.png"), Inches(0.75), Inches(1.10), Inches(6.55), Inches(3.25))
    add_card(slide, Inches(7.58), Inches(1.10), Inches(4.72), Inches(1.52), fill=CARD_SOFT)
    add_text(slide, Inches(7.88), Inches(1.38), Inches(4.0), Inches(0.18), "Principe", font_size=12, color=BLUE, bold=True)
    add_bullets(slide, Inches(7.88), Inches(1.74), Inches(3.85), Inches(0.92), ["tirage d'une énergie journalière plausible", "profil conditionné par type, saison et week-end", "reconstruction sur 48 pas"], font_size=14)
    add_metric(slide, Inches(7.58), Inches(2.90), Inches(2.20), Inches(1.30), "Profile RMSE", f"{generation['mean_profile_rmse']:.5f}", "cohérence moyenne", TEAL)
    add_card(slide, Inches(10.02), Inches(2.90), Inches(2.25), Inches(1.30), fill=CARD_SOFT)
    add_text(slide, Inches(10.28), Inches(3.16), Inches(1.75), Inches(0.52), "Objectif : produire des profils cohérents pour la démonstration.", font_size=12, color=TEXT)
    add_card(slide, Inches(0.75), Inches(4.62), Inches(11.55), Inches(1.16))
    add_text(slide, Inches(1.02), Inches(4.92), Inches(10.9), Inches(0.50), "La génération est volontairement simple et interprétable. Elle est déjà suffisante pour illustrer le comportement attendu d'une RS ou d'une RP.", font_size=17, color=TEXT)
    add_footer(slide, "Une slide génération plus aérée, avec un seul message.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(5.0), Inches(0.42), "9. Dashboard et livrables", font_size=25, color=TEXT, bold=True)
    deliverables = [
        ("Dashboard Streamlit", "visualisation des 4 briques du projet"),
        ("Pipeline Python", "clustering, classification, forecasting et génération"),
        ("Artefacts de métriques", "CSV et JSON prêts à montrer"),
        ("Présentation", "support oral clair, en français et lisible"),
    ]
    y_positions = [1.35, 2.42, 3.49, 4.56]
    accents = [TEAL, ORANGE, BLUE, GOLD]
    for (title, body), y_pos, accent in zip(deliverables, y_positions, accents):
        add_card(slide, Inches(0.88), Inches(y_pos), Inches(11.35), Inches(0.86), fill=CARD)
        badge = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.OVAL, Inches(1.08), Inches(y_pos + 0.15), Inches(0.36), Inches(0.36))
        badge.fill.solid()
        badge.fill.fore_color.rgb = rgb(accent)
        badge.line.fill.background()
        add_text(slide, Inches(1.58), Inches(y_pos + 0.10), Inches(2.7), Inches(0.18), title, font_size=14, color=TEXT, bold=True)
        add_text(slide, Inches(3.92), Inches(y_pos + 0.10), Inches(7.6), Inches(0.24), body, font_size=13, color=TEXT)
    add_card(slide, Inches(0.88), Inches(5.82), Inches(11.35), Inches(0.50), fill=CARD_SOFT)
    add_text(slide, Inches(1.12), Inches(5.98), Inches(10.9), Inches(0.16), "Le projet est maintenant prêt pour un rendu GitHub, une démonstration locale et une soutenance.", font_size=15, color=TEXT)
    add_footer(slide, "Avant-dernière slide : rappeler les livrables concrets.")

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, Inches(0.72), Inches(0.60), Inches(5.7), Inches(0.42), "10. Limites et prolongements", font_size=25, color=TEXT, bold=True)
    add_card(slide, Inches(0.82), Inches(1.30), Inches(5.60), Inches(3.90), fill=CARD_SOFT)
    add_text(slide, Inches(1.12), Inches(1.60), Inches(2.2), Inches(0.18), "Limites actuelles", font_size=12, color=ORANGE, bold=True)
    add_bullets(slide, Inches(1.12), Inches(1.96), Inches(4.9), Inches(2.55), ["le sous-jeu final reste relativement petit", "la génération reste empirique", "le forecasting est quotidien et non demi-horaire"], font_size=17)
    add_card(slide, Inches(6.68), Inches(1.30), Inches(5.60), Inches(3.90), fill=CARD)
    add_text(slide, Inches(6.98), Inches(1.60), Inches(2.2), Inches(0.18), "Pistes d'amélioration", font_size=12, color=TEAL, bold=True)
    add_bullets(slide, Inches(6.98), Inches(1.96), Inches(4.9), Inches(2.55), ["tester d'autres jeux RES Enedis", "faire une validation croisée temporelle plus riche", "aller vers une génération probabiliste plus avancée", "déployer le dashboard publiquement"], font_size=17)
    add_card(slide, Inches(0.82), Inches(5.55), Inches(11.46), Inches(0.82), fill=CARD_SOFT)
    add_text(slide, Inches(1.08), Inches(5.78), Inches(10.9), Inches(0.22), "Message final : le projet répond au sujet tout en restant interprétable, ce qui est un vrai point fort pour l'oral.", font_size=16, color=TEXT)
    add_footer(slide, "Dernière slide : rester honnête sur les limites tout en montrant la solidité du travail.")

    prs.save(OUTPUT_PATH)
    return OUTPUT_PATH


if __name__ == "__main__":
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    build_presentation()
    print(f"Présentation créée : {OUTPUT_PATH}")
