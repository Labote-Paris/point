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

## Klaviyo — coût d'abonnement (spend)

Klaviyo n'expose pas son propre coût d'abonnement via l'API (ce n'est pas une
donnée de campagne). Coût réel confirmé par capture d'écran de la facturation
Klaviyo le 15/09/2026 :

- **Abonnement Profils + E-mail : 650,00 $US/mois** (palier "45k Profiles,
  450k Emails"). Peut changer de palier si la liste de contacts grossit —
  revérifier dans Klaviyo > Settings > Billing si le montant semble décorréler
  du reporting.
- Convertir en EUR au taux du jour (ex. via `https://api.frankfurter.dev/v1/latest?from=USD&to=EUR`)
  plutôt que d'utiliser un taux fige en dur.
- Dans le tableau "Acquisition" du deck (colonne Spend, ligne Klaviyo) :
  utiliser ce montant **mensuel complet**, non proratisé, même sur une ligne
  "month-to-date" — même convention que le fixe mensuel de Claris (Influence).

## Meta Ads — miniatures créatives (pour la slide "Meta contenus" / tops-flops)

Testé et fonctionnel le 15/09/2026, avec le même token System User que Meta Ads :

```bash
# 1. Insights par annonce (spend, actions, action_values) sur la periode
curl -s "https://graph.facebook.com/v21.0/act_10152740689823714/insights?level=ad&fields=ad_id,ad_name,spend,impressions,actions,action_values&time_range={\"since\":\"YYYY-MM-DD\",\"until\":\"YYYY-MM-DD\"}&limit=50&access_token=$TOKEN"

# 2. Miniature créative pour une annonce donnée (thumbnail_width/height pour une résolution correcte —
#    64x64 par défaut si on ne les précise pas, trop petit pour une slide)
curl -s "https://graph.facebook.com/v21.0/<AD_ID>?fields=creative.thumbnail_width(600).thumbnail_height(600){thumbnail_url}&access_token=$TOKEN"
# thumbnail_url renvoyé est une URL CDN signée, téléchargeable directement (pas d'auth supplémentaire nécessaire, expire au bout d'un moment)
```

- Classer les annonces par ROAS (action_values purchase / spend) ou par
  volume d'achats pour désigner les "tops" et "flops" de la période.
- Attention à l'encodage du paramètre `time_range` dans une commande shell :
  passer le JSON tel quel entre guillemets doubles fait que bash interprète
  `{...}` comme une expansion d'accolades si on n'échappe pas — préférer
  `%7B...%7D` (URL-encodé) ou passer par un script Python/`requests` plutôt
  que `curl` en ligne de commande brute.
- Pas encore de script dédié (`scripts/meta_ads_creative_report.py` serait le
  nom logique) — à écrire si ce tri top/flop devient systématique chaque mois.

## Le deck PowerPoint mensuel

Le montage habituel du PPTX se fait dans une autre conversation claude.ai qui a
Shopify/Klaviyo en direct. Mais une session peut aussi construire le deck ici
(voir `Point_equipe_Aout_2026.pptx`/`Point_equipe_Septembre_2026.pptx` dans le
scratchpad de session, généré à partir du template
`Point_equipe_Juillet_2026.pptx`) :

- Structure de référence : Performance B2C, Acquisition, [French Days ou
  autre opération commerciale ponctuelle, si applicable], Meta, Meta contenus
  (tops/flops), Klaviyo, Réseaux sociaux, SEO (×2), Influence, KPIs B2B
  (×2 + suite), Animations commerciales (×2). Le deck a grossi à 19-20 slides
  avec l'ajout d'un volet B2B plus détaillé (Résultats commerciaux,
  Prospection, Formation, etc.) fourni par l'équipe et de slides ponctuelles
  (ex. French Days) — vérifier le nombre réel de slides à chaque reprise
  (`markitdown deck.pptx | grep "Slide number"`) plutôt que de supposer un
  nombre fixe, **et vérifier la position réelle de chaque slide nommée
  ci-dessous à chaque reprise** : une insertion (ex. French Days) décale la
  numérotation affichée de toutes les slides suivantes sans changer leur nom
  de fichier physique (`slideN.xml`) — toujours raisonner par nom de slide,
  jamais par numéro mémorisé d'une session précédente.

### Checklist obligatoire à chaque mise à jour du deck

**Cause du problème répété : plusieurs mises à jour ont oublié la slide
Meta contenus (tops/flops) et/ou la slide SEO parce que l'attention s'est
portée sur les slides "évidentes" (Performance B2C, Acquisition). Pour ne
plus reproduire ça, dérouler explicitement CETTE liste à chaque mise à
jour du deck, dans l'ordre, et donner un statut à CHAQUE ligne dans la
réponse à l'utilisateur (fait / bloqué + raison / non applicable ce
mois-ci) — ne jamais s'arrêter après les 2-3 premières slides sans avoir
statué sur toutes :**

1. Performance B2C — pilotable (Shopify)
2. Acquisition — pilotable (Shopify + Klaviyo + Google Ads + Meta Ads)
3. Opération commerciale ponctuelle en cours (ex. French Days) — pilotable
   (Shopify + Klaviyo), à créer/mettre à jour seulement si une opération de
   ce type est en cours ou vient de se terminer
4. Meta (tableau mensuel) — pilotable (Meta Ads)
5. **Meta contenus / tops-flops** — pilotable (voir "Meta Ads — miniatures
   créatives" ci-dessus) : retélécharger les miniatures et refaire le
   classement à CHAQUE mise à jour, même "month-to-date", tant que l'API
   Meta répond. Ne jamais se contenter des tops/flops d'une période
   antérieure sans le signaler explicitement comme périmé.
6. Klaviyo — pilotable (Klaviyo)
7. Réseaux sociaux (Instagram organique) — pilotable pour les stats
   ponctuelles (reach, profile views, abonnés actuels) via le token Meta ;
   le graphique historique reste une image statique à ne pas régénérer
   sans nouvelles données mensuelles complètes
8. SEO (×2 slides) — **bloqué tant que le fichier de clé JSON du compte de
   service GCP (`claude@glp1-490307.iam.gserviceaccount.com`) n'a pas été
   fourni.** L'utilisateur a donné l'accès UI (Search Console + Google
   Analytics) mais ça ne suffit pas : sans le fichier JSON pour signer les
   requêtes API, ces slides restent non pilotables. Vérifier à chaque
   session si le fichier a été uploadé (dossier uploads de la session)
   avant de déclarer le blocage encore actif — ne pas redemander à
   l'utilisateur de re-confirmer l'accès UI, il l'a déjà fait plusieurs
   fois, c'est le fichier de clé qui manque.
9. Influence — pilotable (Klaviyo/Shopify + tableur "La Beauté by Labote"
   pour les commissions réelles)
10. KPIs B2B / Animations commerciales — manuel/qualitatif, laissé tel quel
    sauf contenu fourni par l'équipe

**Si l'API Meta est bloquée par la politique réseau de la session** (vérifier
via `curl -sS "$HTTPS_PROXY/__agentproxy/status"` puis un vrai test contre
`graph.facebook.com` — le status général ne dit pas si ce host précis est
bloqué), le signaler explicitement pour TOUTES les slides concernées
(Meta tableau, Meta contenus tops/flops, Instagram organique), avec un
suffixe de date de dernière donnée fraîche (ex. "(15/09)") sur chaque
chiffre resté périmé, plutôt que de laisser certaines slides silencieusement
non retouchées.

- Les slides Performance B2C / Acquisition / Meta / Klaviyo / Influence sont
  entièrement pilotables par API (Shopify + Klaviyo + Google Ads + Meta Ads).
- **Meta contenus (tops/flops) EST pilotable** via l'API Meta (voir
  "Meta Ads — miniatures créatives" ci-dessus) : classement par ROAS/achats +
  téléchargement des miniatures créatives. Ne pas la laisser en "conservée
  telle quelle" par défaut — c'est une des rares slides qualitatives qui a en
  fait des données API disponibles, contrairement au SEO ou aux factures
  influenceurs.
- **Toute figure récupérée par API doit être répercutée dans le contenu
  visible de la slide (texte/tableau), pas seulement dans les notes
  orateur**, quand ce contenu est du texte éditable (bullets, stats). Les
  notes orateur documentent la méthodologie/source en plus, elles ne
  remplacent pas la mise à jour visible. Exception : un graphique/image
  qu'on ne peut pas régénérer (ex. le graphe mensuel abonnés/vues
  d'Instagram) reste tel quel, mais dans ce cas les nouvelles données
  ponctuelles (reach, profile views, follower count actuel) doivent quand
  même apparaître quelque part de visible sur la slide (texte à côté du
  graphique), pas seulement en note.
- Les slides SEO, B2B (commentaires qualitatifs), animations commerciales
  restent manuels/qualitatifs — pas de connecteur pour Search Console, pas de
  données pour les factures influenceurs (formules de commission calculables,
  voir plus bas, mais pas les factures elles-mêmes).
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
