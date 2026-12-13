
"""
Train a Random Forest classifier using generated demonstration data.

NOTE:
This is synthetic training data for demonstration purposes only.
Replace it with authorized, real campaign data before making
actual business decisions.
"""
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer


# -----------------------------
# 1. FEATURE DEFINITIONS
# -----------------------------

NUMERIC = [
    "budget",
    "interactions",
    "days_since_contact",
    "pages_viewed",
    "requested_callback"
]

CATEGORICAL = [
    "industry",
    "source"
]

FEATURES = NUMERIC + CATEGORICAL


# -----------------------------
# 2. GENERATE TRAINING DATA
# -----------------------------

def build_training_data(n=1800, seed=42):

    rng = np.random.default_rng(seed)

    industries = np.array([
        "Real Estate",
        "E-commerce",
        "Services"
    ])

    sources = np.array([
        "Google Ads",
        "Facebook Ads",
        "Instagram",
        "Website",
        "Referral"
    ])

    # Generate synthetic lead features
    budget = rng.lognormal(
        mean=10.4, sigma=0.8, size=n
    ).clip(3000, 500000)

    interactions = rng.integers(0, 13, size=n)

    days_since_contact = rng.integers(0, 31, size=n)

    pages_viewed = rng.integers(1, 16, size=n)

    requested_callback = rng.integers(0, 2, size=n)

    industry = rng.choice(industries, size=n)

    source = rng.choice(sources, size=n)

    # Synthetic lead scoring pattern
    score = (
        -2.0
        + interactions * 0.27
        + pages_viewed * 0.12
        + requested_callback * 1.15
        + np.log1p(budget) * 0.18
        - days_since_contact * 0.075
        + np.where(source == "Referral", 0.65, 0)
        + np.where(source == "Google Ads", 0.25, 0)
        + np.where(industry == "Real Estate", 0.15, 0)
    )

    # Convert score into probability
    probability = 1 / (1 + np.exp(-score))

    # Generate binary labels
    labels = (
        rng.random(n) < probability
    ).astype(int)

    # Create feature DataFrame
    X = pd.DataFrame({
        "budget": budget,
        "interactions": interactions,
        "days_since_contact": days_since_contact,
        "pages_viewed": pages_viewed,
        "requested_callback": requested_callback,
        "industry": industry,
        "source": source
    })

    return X, labels


# -----------------------------
# 3. TRAIN RANDOM FOREST MODEL
# -----------------------------

def train_model():

    X, y = build_training_data()

    # Preprocess categorical and numerical features
    preprocessor = ColumnTransformer([
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            CATEGORICAL
        ),
        (
            "numeric",
            "passthrough",
            NUMERIC
        )
    ])

    # Create ML pipeline
    model = Pipeline([
        ("preprocessor", preprocessor),

        ("classifier", RandomForestClassifier(
            n_estimators=180,
            max_depth=9,
            min_samples_leaf=3,
            class_weight="balanced",
            random_state=42
        ))
    ])

    # Train model
    model.fit(X, y)

    return model


# Train model when module loads
MODEL = train_model()


# -----------------------------
# 4. PREDICT LEAD QUALITY
# -----------------------------

def predict_lead(lead):

    # Check for missing features
    missing = [
        key for key in FEATURES
        if key not in lead
    ]

    if missing:
        raise ValueError(
            f"Missing lead features: {missing}"
        )

    # Prepare input in the correct format
    features = pd.DataFrame([
        {key: lead[key] for key in FEATURES}
    ])

    # Predict conversion probability
    probability = float(
        MODEL.predict_proba(features)[0][1]
    )

    # Classify lead
    if probability >= 0.70:
        category = "High"

    elif probability >= 0.40:
        category = "Medium"

    else:
        category = "Low"

    return {
        "probability": round(probability, 4),
        "category": category
    }
