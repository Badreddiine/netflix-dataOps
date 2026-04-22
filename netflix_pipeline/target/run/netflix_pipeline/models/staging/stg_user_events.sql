
  
  create view "netflix"."main"."stg_user_events__dbt_tmp" as (
    -- =============================================================
-- MODÈLE : stg_user_events.sql
-- Rôle   : Nettoie et standardise les événements utilisateurs bruts
-- Bug    : Aucun filtre sur user_id → les nulls passent en production
-- =============================================================

SELECT
    user_id,
    content_id,
    CAST(watch_time AS INTEGER)  AS watch_time,
    CAST(event_date AS DATE)     AS event_date

FROM "netflix"."main"."raw_user_events"

-- ============================================================
-- ÉTAPE 3 — CORRECTION : décommenter la ligne ci-dessous
-- pour filtrer les enregistrements sans user_id identifié.
-- ============================================================
-- WHERE user_id IS NOT NULL
  );
