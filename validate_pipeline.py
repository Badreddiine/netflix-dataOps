"""
=================================================================
ÉTAPE 1 — DÉTECTION avec Great Expectations
=================================================================
Ce script simule la détection automatique d'anomalies dans le
pipeline de recommandations Netflix.

Pattern appliqué : Write-Audit-Publish
  → On audite les données AVANT de les publier aux utilisateurs.

Lancer avec :
    python validate_pipeline.py
=================================================================
"""

import great_expectations as gx
import pandas as pd
import sys
import os

# ------------------------------------------------------------------
# 1. Charger les données produites par le pipeline dbt
# ------------------------------------------------------------------
CSV_PATH = os.path.join(
    os.path.dirname(__file__),
    "netflix_pipeline",
    "seeds",
    "raw_user_events.csv"
)

print("=" * 60)
print("  GREAT EXPECTATIONS — Validation pipeline Netflix")
print("=" * 60)

df = pd.read_csv(CSV_PATH)

print(f"\n  Données chargées : {len(df)} lignes\n")
print(df.to_string(index=False))
print()

# ------------------------------------------------------------------
# 2. Initialiser GE et créer le contexte en mémoire
# ------------------------------------------------------------------
context = gx.get_context(mode="ephemeral")

datasource = context.data_sources.add_pandas("netflix_source")
asset      = datasource.add_dataframe_asset("user_events")
batch_def  = asset.add_batch_definition_whole_dataframe("batch")
batch      = batch_def.get_batch(batch_parameters={"dataframe": df})

# ------------------------------------------------------------------
# 3. Définir les règles de qualité (Expectations)
# ------------------------------------------------------------------
suite = gx.ExpectationSuite(name="recommendations_quality_suite")

# RÈGLE 1 : user_id ne doit JAMAIS être null
#           → Un null = une recommandation orpheline, sans utilisateur
suite.add_expectation(
    gx.expectations.ExpectColumnValuesToNotBeNull(column="user_id")
)

# RÈGLE 2 : content_id obligatoire
suite.add_expectation(
    gx.expectations.ExpectColumnValuesToNotBeNull(column="content_id")
)

# RÈGLE 3 : watch_time doit être un entier positif
suite.add_expectation(
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="watch_time", min_value=1
    )
)

# RÈGLE 4 : Les colonnes attendues doivent toutes exister
for col in ["user_id", "content_id", "watch_time", "event_date"]:
    suite.add_expectation(
        gx.expectations.ExpectColumnToExist(column=col)
    )

# RÈGLE 5 : watch_time raisonnable (max 600 min = 10h)
suite.add_expectation(
    gx.expectations.ExpectColumnValuesToBeBetween(
        column="watch_time", min_value=1, max_value=600
    )
)

# ------------------------------------------------------------------
# 4. Valider
# ------------------------------------------------------------------
suite_added  = context.suites.add(suite)
validation_def = context.validation_definitions.add(
    gx.ValidationDefinition(
        name="netflix_validation",
        data=batch_def,
        suite=suite_added,
    )
)

results = validation_def.run(batch_parameters={"dataframe": df})

# ------------------------------------------------------------------
# 5. Afficher les résultats
# ------------------------------------------------------------------
print("-" * 60)
print("  RÉSULTATS DES TESTS")
print("-" * 60)

all_passed = True
for r in results.results:
    success    = r.success
    all_passed = all_passed and success
    status     = "✓ OK    " if success else "✗ ÉCHEC "
    exp_type   = r.expectation_config.type
    col        = r.expectation_config.column if hasattr(r.expectation_config, "column") else "-"

    print(f"  {status} | {col:<15} | {exp_type}")

    # Détail en cas d'échec
    if not success and hasattr(r, "result"):
        res = r.result
        if "unexpected_count" in res:
            print(f"            → {res['unexpected_count']} valeur(s) invalide(s) détectée(s)")
        if "unexpected_values" in res and res["unexpected_values"]:
            print(f"            → Exemples : {res['unexpected_values'][:3]}")

print("-" * 60)

if all_passed:
    print("\n  PIPELINE : ✓ TOUS LES TESTS PASSENT — données prêtes à publier\n")
    sys.exit(0)
else:
    print("\n  PIPELINE : ✗ ÉCHEC — corriger les anomalies avant publication\n")
    print("  → Passer à l'Étape 2 : localiser la source avec dbt docs serve\n")
    sys.exit(1)
