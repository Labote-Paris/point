# Point équipe marketing — Labote

Ce repo alimente le point d'équipe marketing mensuel (avec suivi hebdo) de
Labote (cosmétiques, B2C + B2B). Il centralise l'extraction des canaux non
couverts par un connecteur claude.ai natif, en complément des connecteurs
Shopify/Klaviyo qui eux sont branchés directement en MCP.

## État des connecteurs par canal

| Canal | Comment on y accède | Détail |
|---|---|---|
| Shopify | Connecteur MCP natif (`mcp__Shopify__*`) | Direct, pas de setup |
| Klaviyo | Connecteur MCP natif (`mcp__Klaviyo__*`) | Direct, pas de setup |
| Google Ads | Pas de connecteur claude.ai — API directe via `scripts/google_ads_weekly_report.py` | Voir ci-dessous |
| Meta Ads (Facebook/Instagram Ads) | Pas de connecteur claude.ai — API directe via `scripts/meta_ads_weekly_report.py` | Voir ci-dessous |
| Instagram organique | **Même token que Meta Ads** (scopes `instagram_basic` + `instagram_manage_insights` déjà inclus) — pas de script dédié encore, voir "Instagram organique" plus bas pour les appels directs | |
| SEO (Search Console) | Pas de connecteur, pas d'accès API configuré | Export manuel pour l'instant |
| Réseaux sociaux hors Instagram | Pas de connecteur | Saisie manuelle |

## Identifiants du compte (à réutiliser, ne changent pas)

- **Google Ads customer ID** : `2133740191`
- **Meta ad account** : `act_10152740689823714` (compte "LABOTÉ", pas les autres comptes Talika visibles sur le même Business Manager)
- **Instagram Business Account ID** : `17841402256946867` (`@laboteparis`, lié à la Page Facebook "LABOTÉ" id `1095048830535565`)

## Google Ads

- Script : `scripts/google_ads_weekly_report.py` — extraction hebdo (lundi→dimanche) ou plage de dates libre, total compte + option `--by-campaign`.
- Auth : `google-ads.yaml` local (jamais commité, voir `.gitignore`) ou variables d'env `GOOGLE_ADS_*`. Template : `google-ads.yaml.example`.
- Automatisation : `.github/workflows/google-ads-weekly-report.yml`, cron tous les lundis 06:00 UTC + déclenchable manuellement (workflow_dispatch).
- Secrets stockés dans l'**environment GitHub `Google`** (Settings → Environments → Google), pas dans les secrets de repo : `GOOGLE_ADS_DEVELOPER_TOKEN`, `GOOGLE_ADS_CLIENT_ID`, `GOOGLE_ADS_CLIENT_SECRET`, `GOOGLE_ADS_REFRESH_TOKEN`, `GOOGLE_ADS_CUSTOMER_ID`. Pas de restriction de branche, pas de reviewers requis.
- **Piège d'environnement local** : le package `google-ads` entre en conflit avec le `cryptography` système préinstallé (`ModuleNotFoundError: No module named '_cffi_backend'`). Toujours l'installer dans un venv dédié :
  ```bash
  python3 -m venv /tmp/gads-venv
  /tmp/gads-venv/bin/pip install google-ads
  /tmp/gads-venv/bin/python scripts/google_ads_weekly_report.py ...
  ```
- Version d'API pinnée dans le script (`API_VERSION`) : le package `google-ads` ne supporte qu'une fenêtre glissante de versions (ex. v21-v25 pour la 31.x) — si le script échoue avec `Specified service ... does not exist`, vérifier la version installée (`pip show google-ads`) et ajuster la constante.

## Meta Ads (Facebook/Instagram Ads)

- Script : `scripts/meta_ads_weekly_report.py` — même format de sortie que le script Google Ads, via l'appel direct à la Graph API (`requests`, pas de SDK).
- Auth : `--access-token` ou variable `META_ACCESS_TOKEN`.
- **Toujours utiliser un token System User** (Business Settings → System Users → générer un token avec la permission `ads_read`), pas un token utilisateur classique qui expire en 1-2h. Vérifier avec :
  ```bash
  curl "https://graph.facebook.com/v21.0/debug_token?input_token=$TOKEN&access_token=$TOKEN"
  ```
  `type` doit être `SYSTEM_USER` et `expires_at` doit être `0`.
- Meta n'a pas de métrique "conversions" universelle : le script somme les `actions` dont le `action_type` contient `purchase`/`omni_purchase` par défaut (`--conversion-actions` pour changer).
- Automatisation : `.github/workflows/meta-ads-weekly-report.yml`, même cadence que Google Ads.
- Secrets dans l'**environment GitHub `Meta`** : `META_ACCESS_TOKEN`, `AD_ACCOUNT_ID` (attention au nom exact, pas `META_AD_ACCOUNT_ID`).

## Instagram organique

Le même token System User Meta (scopes `instagram_basic` + `instagram_manage_insights` déjà présents) donne accès aux stats organiques du compte `@laboteparis`. Pas encore de script dédié — appels directs testés et fonctionnels :

```bash
# Retrouver l'Instagram Business Account ID depuis une Page gérée par le token
curl "https://graph.facebook.com/v21.0/me/accounts?fields=id,name,instagram_business_account&access_token=$TOKEN"

# Profil (abonnés, nb de posts)
curl "https://graph.facebook.com/v21.0/17841402256946867?fields=username,followers_count,media_count&access_token=$TOKEN"

# Reach (série temporelle)
curl "https://graph.facebook.com/v21.0/17841402256946867/insights?metric=reach&period=day&since=YYYY-MM-DD&until=YYYY-MM-DD&access_token=$TOKEN"

# Métriques "total_value" (profile_views, website_clicks) — nécessitent metric_type=total_value depuis l'API v22+
curl "https://graph.facebook.com/v21.0/17841402256946867/insights?metric=profile_views,website_clicks&metric_type=total_value&period=day&since=YYYY-MM-DD&until=YYYY-MM-DD&access_token=$TOKEN"
```

Si ce canal devient récurrent dans le reporting, envisager d'écrire `scripts/instagram_weekly_report.py` sur le même modèle que les deux autres.

## Le deck PowerPoint mensuel

Le montage habituel du PPTX se fait dans une autre conversation claude.ai qui a
Shopify/Klaviyo en direct. Mais une session peut aussi construire le deck ici
(voir `Point_equipe_Aout_2026.pptx` généré en août 2026 à partir du template
`Point_equipe_Juillet_2026.pptx`) :

- Structure de référence (15 slides) : Performance B2C, Acquisition,
  Meta, Meta contenus, Klaviyo, Réseaux sociaux, SEO (×2), Influence,
  KPIs B2B (×2 + suite), slide blanche, Animations commerciales (×2).
- Les slides Performance B2C / Acquisition / Meta / Klaviyo / Influence sont
  entièrement pilotables par API (Shopify + Klaviyo + Google Ads + Meta Ads).
- Les slides SEO, contenus Meta (tops/flops), B2B, animations commerciales
  restent manuels/qualitatifs — pas de connecteur pour Search Console, pas de
  données pour la curation créative ou les factures influenceurs.
- **Toujours documenter la méthodologie et les approximations dans les notes
  orateur de chaque slide modifié** (source exacte, période, ce qui n'a pas pu
  être obtenu) plutôt que de fabriquer un chiffre. Les colonnes "nouveaux
  clients" par canal payant (Meta/Google) restent vides tant qu'aucune action
  de conversion dédiée n'est configurée côté annonceur.
- **QA visuelle indisponible dans ce sandbox** : `soffice --convert-to pdf`
  échoue systématiquement ici, y compris sur un fichier minimal généré à la
  volée (testé — pas spécifique à un deck en particulier). Impossible de
  générer des captures d'écran pour la QA visuelle habituelle du skill pptx.
  Compter uniquement sur `markitdown` (contenu) et
  `scripts/office/validate.py --original <template>` (structure/schéma), et
  le signaler explicitement à l'utilisateur plutôt que de prétendre avoir
  vérifié visuellement.

## Sécurité

- Ne jamais committer de vrais secrets (`google-ads.yaml`, tokens Meta) —
  toujours passer par les environments GitHub `Google` et `Meta`.
- Si un secret est collé en clair dans le chat, l'utiliser localement pour
  tester si besoin, mais ne jamais l'écrire dans un fichier suivi par git.
