
  
    
    

    create  table
      "netflix"."main"."recommendations__dbt_tmp"
  
    as (
      -- =============================================================
-- MODÈLE : recommendations.sql
-- Rôle   : Agrège le temps de visionnage par utilisateur/contenu
--           pour alimenter le moteur de recommandations Netflix
-- =============================================================

SELECT
    user_id,
    content_id,
    SUM(watch_time)                          AS total_watch_time,
    COUNT(*)                                 AS nb_sessions,
    MIN(event_date)                          AS first_watch,
    MAX(event_date)                          AS last_watch

FROM "netflix"."main"."stg_user_events"

GROUP BY
    user_id,
    content_id

ORDER BY
    total_watch_time DESC
    );
  
  