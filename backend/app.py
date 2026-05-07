from flask import Flask, render_template, request
import pandas as pd
import os

app = Flask(__name__)

# =========================
# LOAD DATASET
# =========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

data_path = os.path.join(
    BASE_DIR,
    "..",
    "dataset",
    "cleaned_drug_data.csv"
)

df = pd.read_csv(data_path)

selected_drug = {}

# =========================
# DRUG-DISEASE MAPPING
# =========================

drug_disease_map = {

    "Aspirin": [

        "Pain",
        "Fever"

    ],

    "Paracetamol": [

        "Pain",
        "Fever"

    ],

    "Ibuprofen": [

        "Pain",
        "Inflammation"

    ],

    "Metformin": [

        "Diabetes"

    ],

    "Amoxicillin": [

        "Infection"

    ]
}

# =========================
# HOME PAGE
# =========================

@app.route("/")
def home():

    drugs = df["Drug Name"].dropna().unique()

    return render_template(
        "index.html",
        drugs=drugs
    )

# =========================
# CHEMICAL PAGE
# =========================

@app.route("/chemical", methods=["POST"])
def chemical():

    global selected_drug

    drug_name = request.form["drug_name"]

    drug_info = df[
        df["Drug Name"].str.lower() == drug_name.lower()
    ]

    if drug_info.empty:

        return "Drug Not Found"

    selected_drug = drug_info.iloc[0]

    return render_template(
        "chemical.html",
        drug=selected_drug
    )

# =========================
# LEVEL ANALYSIS PAGE
# =========================

@app.route("/levels")
def levels():

    return render_template(
        "levels.html",
        drug=selected_drug
    )

# =========================
# PATIENT PAGE
# =========================

@app.route("/patient")
def patient():

    return render_template(
        "patient.html",
        drug=selected_drug
    )

# =========================
# GRAPH PAGE
# =========================

@app.route("/graph", methods=["POST"])
def graph():

    age = int(request.form["age"])

    weight = int(request.form["weight"])

    disease = request.form["disease"]

    drug_name = selected_drug["Drug Name"]

    # =========================
    # GET VALID DISEASES
    # =========================

    valid_diseases = drug_disease_map.get(
        drug_name
    )

    # =========================
    # DRUG NOT REGISTERED
    # =========================

    if valid_diseases is None:

        return render_template(

            "not_suitable.html",

            drug=drug_name,

            disease=disease,

            message="This drug is not registered in AI medical database."
        )

    # =========================
    # INVALID DISEASE
    # =========================

    if disease not in valid_diseases:

        return render_template(

            "not_suitable.html",

            drug=drug_name,

            disease=disease,

            message="This drug is not recommended for selected disease."
        )

    # =========================
    # LOAD BIOLOGICAL VALUES
    # =========================

    gene = float(selected_drug["Gene Expression"])

    protein = float(selected_drug["Protein Level"])

    metabolite = float(selected_drug["Metabolite Level"])

    epigenetic = float(selected_drug["Epigenetic Modification"])

    # =========================
    # DOSAGE CALCULATION
    # =========================

    if age < 18:

        dosage = round((weight * 5) + metabolite * 10)

    elif age < 50:

        dosage = round((weight * 7) + protein * 12)

    else:

        dosage = round((weight * 4) + gene * 8)

    # =========================
    # ACCURACY
    # =========================

    accuracy = round(

        (
            gene +
            protein +
            metabolite +
            epigenetic
        ) * 8

    )

    accuracy = min(accuracy, 99)

    # =========================
    # RISK LEVEL
    # =========================

    if age > 60:

        risk = "High"

    elif age > 40:

        risk = "Medium"

    else:

        risk = "Low"

    # =========================
    # INTERACTION VALUES
    # =========================

    interaction = [

        round(gene * 15),

        round(protein * 18),

        round(metabolite * 12),

        round(epigenetic * 20),

        round((gene + protein) * 10)

    ]

    return render_template(

        "graph.html",

        drug=selected_drug,

        dosage=dosage,

        accuracy=accuracy,

        risk=risk,

        disease=disease,

        age=age,

        weight=weight,

        interaction=interaction
    )

# =========================
# RUN APP
# =========================

if __name__ == "__main__":

    app.run(debug=True)