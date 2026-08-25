# CLAUDE.md — Laboté

Règles courtes, à charger à chaque session. Contexte complet : `MEMOIRE-PASSATION.md` (passation compte cloud) et `SEO-REPRISE.md` (état de reprise du chantier SEO). État courant de la routine SEO : `routines/labote-seo/`.

## Le projet en 3 lignes

Laboté (labote.com, Shopify `laboteparis`, plan Advanced) : cosmétique sur-mesure formulée à froid. Robin (bonjour@labote.paris / robinallainmkg@gmail.com) pilote technique/SEO/acquisition. L'équipe (Laura, Sophie, Chloé) travaille en continu dans l'admin Shopify — toute copie locale du thème est présumée périmée.

## 🔴 Règles absolues (chacune vient d'un incident réel)

1. **JAMAIS `shopify theme push` direct.** Uniquement `cd theme-antiox && ./safe-push.sh <fichiers…>` : sauvegarde la version distante dans `theme-backups/<horodatage>/`, diffe (sémantique pour les JSON), refuse le push si du contenu distant serait détruit (`--i-reviewed-the-diff` pour override conscient après relecture).
   Origine : incident du 28/07/2026 — un push de templates locaux périmés a écrasé des réécritures d'articles de Laura dans l'admin. Le thème live est **« Robin - Home Antiox (DEV) » #160447529173** (« DEV » dans le nom, mais publié — tout push est un déploiement en production).
   Avant d'éditer un JSON de thème : `shopify theme pull -e dev --only <fichier>` juste avant. Avant de modifier un template d'article : snapshot curl de la page rendue.
2. **MCP Shopify : `get-shop-info` avant CHAQUE lecture/écriture.** Il bascule sans prévenir entre Laboté et Talika (France/UK/USA), dans les deux sens, d'un run à l'autre voire en cours de session. Si le shop n'est pas Labote/labote.com → ne pas utiliser le MCP ce run (travailler via curl + GA4/GSC), le consigner. Ne JAMAIS appeler `switch-shop` dans un run autonome (révoque le token, ré-autorisation interactive requise).
3. **Publication d'article = relecture humaine obligatoire (P17, tranché par Robin le 11/08/2026).** La routine rédige des brouillons (`isPublished: false`), les annonce avec leur URL admin (`https://admin.shopify.com/store/laboteparis/content/articles/<id>`). Seuls Robin/Laura publient, après relecture. Jamais de publication automatique, même sur GO ancien.
4. **NOGO P1 : `/blogs/blog/astaxanthine` est INTOUCHABLE.** Ne jamais la rediriger/modifier — c'est elle qui porte le trafic du cluster, pas le pilier. Consolidation éventuelle un jour : dans l'autre sens, sur proposition re-validée.
5. **Modifications de données de production** (articles, pages, produits, redirections) : uniquement sur GO explicite de Robin. Le canal session (Claude/Robin en direct) vaut GO depuis le 11/08/2026 ; sinon réponse « GO P\<n\> » aux rapports.
6. **Architecture des articles récents : le contenu rendu vit dans les TEMPLATES de sections (`templates/article.*.json`), PAS dans le body de l'article.** Le body GraphQL n'est pas rendu sur ces layouts (section `main` désactivée). Modifier un article publié = modifier son template (via safe-push) ; le body est synchronisé ensuite pour archivage seulement.

## Données — pièges de mesure à connaître

- **GSC = référence SEO** (clics/impressions/positions). **GA4 = comportement on-site + monétisation seulement** : le bandeau cookies ampute ~45 % de la collecte organique.
- **GA4 juin 2026 (04/06→01/07) inexploitable** (Consent Mode cassé). Aucune comparaison ne doit traverser juin.
- **Tracking e-commerce GA4 cassé (P9 ouverte)** : purchase/add_to_cart quasi absents. Monétisation fiable = ShopifyQL (`run-analytics-query`) uniquement, quand le MCP est sur Labote.
- **Bascule algorithmique du 25/07/2026** (position moyenne 11,8 → 15-19, reprise réelle constatée le 25/08 — voir `routines/labote-seo/HANDOFF.md`). Toute comparaison qui traverse le 25/07 doit la mentionner.
- Comparaisons GSC : toujours des fenêtres de **même longueur**, calées sur le dernier jour complet (GSC a ~3 j de retard).

## Charte graphique

Navy `#071D49`, or `#a89968`, gris `#f3f4f6`, titres Copperplate/Cinzel 700 uppercase.

## Où trouver quoi

| Fichier | Rôle |
|---|---|
| `MEMOIRE-PASSATION.md` | Passation complète vers ce compte cloud (contexte, accès, checklist migration) |
| `SEO-REPRISE.md` | Point d'entrée état du chantier SEO (dernière mise à jour majeure : 11/08) |
| `routines/labote-seo/SKILL.md` | Prompt de la routine bi-hebdo (mardi + vendredi 8h Paris) |
| `routines/labote-seo/HANDOFF.md` | Reliquat du dernier run |
| `routines/labote-seo/LEARNINGS.md` | Leçons datées (pièges, incidents, règles) — la plus récente gagne |
| `routines/labote-seo/IMPROVEMENTS.md` | Backlog GO/NO-GO (P1→P20+) |
| `seo-reports/` | Rapports datés, `content-calendar.md`, `cohorte.md`, `drafts/` |
| `theme-antiox/` | Thème Shopify (à pull frais, jamais présumé à jour) — **`safe-push.sh` reste à migrer sur ce compte** |
