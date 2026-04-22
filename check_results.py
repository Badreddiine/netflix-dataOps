"""
=================================================================
VÉRIFICATION FINALE — check_results.py
=================================================================
Interroge directement la base DuckDB produite par dbt pour
vérifier que la table de recommandations est propre.

Lancer APRÈS avoir corrigé stg_user_events.sql et relancé dbt :
    python check_results.py
=================================================================
"""

import duckdb
import os
import sys

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "netflix_pipeline",
    "netflix.duckdb"
)

print("=" * 60)
print("  VÉRIFICATION FINALE — Table recommendations")
print("=" * 60)

if not os.path.exists(DB_PATH):
    print(f"\n  ERREUR : base de données introuvable à {DB_PATH}")
    print("  → Lance d'abord : cd netflix_pipeline && dbt run\n")
    sys.exit(1)

conn = duckdb.connect(DB_PATH, read_only=True)

# ------------------------------------------------------------------
# Lister les tables disponibles
# ------------------------------------------------------------------
tables = conn.execute("SHOW TABLES").fetchall()
print(f"\n  Tables disponibles : {[t[0] for t in tables]}\n")

# ------------------------------------------------------------------
# Chercher la table recommendations (avec schéma dbt)
# ------------------------------------------------------------------
try:
    df = conn.execute("""
        SELECT *
        FROM main.recommendations
        ORDER BY total_watch_time DESC
    """).df()
except Exception:
    try:
        df = conn.execute("SELECT * FROM recommendations ORDER BY total_watch_time DESC").df()
    except Exception as e:
        print(f"  ERREUR lors de la lecture : {e}")
        print("  → Vérifie que dbt run s'est bien terminé sans erreur.\n")
        conn.close()
        sys.exit(1)

# ------------------------------------------------------------------
# Afficher le résultat
# ------------------------------------------------------------------
print("-" * 60)
print("  Contenu de la table recommendations :\n")
print(df.to_string(index=False))
print()

# ------------------------------------------------------------------
# Contrôles qualité finaux
# ------------------------------------------------------------------
null_user_ids   = df["user_id"].isnull().sum()
total_rows      = len(df)
null_content    = df["content_id"].isnull().sum()

print("-" * 60)
print("  CONTRÔLES QUALITÉ FINAUX")
print("-" * 60)
print(f"  Lignes totales        : {total_rows}")
print(f"  Nulls dans user_id    : {null_user_ids}  {'✓' if null_user_ids == 0 else '✗ PROBLÈME DÉTECTÉ'}")
print(f"  Nulls dans content_id : {null_content}   {'✓' if null_content == 0 else '✗ PROBLÈME DÉTECTÉ'}")
print()

if null_user_ids == 0 and null_content == 0:
    print("  RÉSULTAT : ✓ Pipeline au vert — recommandations fiables !")
    print("             Le pattern Write-Audit-Publish est respecté.\n")
else:
    print("  RÉSULTAT : ✗ Des nulls persistent dans la table finale.")
    print("             Vérifie que tu as décommenté le WHERE dans")
    print("             stg_user_events.sql et relancé : dbt run\n")

conn.close()
