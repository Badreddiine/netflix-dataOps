-- =============================================================
-- TEST CUSTOM : assert_no_null_user_id.sql
-- Ce test échoue si des lignes avec user_id NULL existent
-- dans la table de recommandations.
-- Un bon test dbt retourne 0 ligne quand tout va bien.
-- =============================================================

SELECT *
FROM {{ ref('recommendations') }}
WHERE user_id IS NULL
