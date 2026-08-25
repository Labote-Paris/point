# MÉMOIRE DE PASSATION — Projet SEO & Site Laboté

> Document de transfert vers un compte Claude d'équipe (cloud). Rédigé le 25/08/2026, migré dans `Labote-Paris/point` le 25/08/2026 (le repo d'origine du thème/de la routine, sur un compte GitHub personnel différent, n'était pas accessible depuis ce compte d'équipe — voir §8).
> À lire EN ENTIER avant toute action. Les règles de la section 2 (reprises dans `CLAUDE.md`) sont non négociables.
> Compléments : `CLAUDE.md` (règles courtes toujours chargées), `SEO-REPRISE.md` (état de reprise du 11/08), et les 3 fichiers d'état de la routine (section 7, dans `routines/labote-seo/`).

---

## 1. Le contexte en 10 lignes

- **Laboté** (labote.com, Shopify `laboteparis`, plan Advanced) : cosmétique sur-mesure formulée à froid, laboratoire parisien. Charte : navy `#071d49`, or `#a89968`, gris `#f3f4f6`, titres Copperplate/Cinzel 700 uppercase.
- **Robin** (robinallainmkg@gmail.com) pilote la technique/le SEO/l'acquisition. Il veut le **résultat d'abord, zéro blabla, des chiffres nets** (jamais de ≈ dans les rapports — les réserves en toutes lettres).
- **L'équipe travaille en continu dans l'admin Shopify** : Laura Bonnot (contenu/blog — c'est elle qui relit et publie), Sophie (direction — points hebdo mardi), Chloé. Toute copie locale du thème est présumée périmée.
- Le thème **live** est « Robin - Home Antiox (DEV) » **#160447529173**. Oui, « DEV » dans le nom : il a été publié en juillet. Tout push = production.
- Gros historique 2026 : intégration de la home Anti-Oxydation, restyle global navy, refonte du blog LE JOURNAL (listing auto, chips produits, sommaires sticky), plan SEO par clusters, routine bi-hebdo autonome.

## 2. Règles absolues (chacune vient d'un incident réel)

1. **JAMAIS `shopify theme push` direct.** Uniquement `cd theme-antiox && ./safe-push.sh <fichiers…>` : il sauvegarde la version distante dans `theme-backups/<horodatage>/`, diffe (sémantique pour les JSON), refuse le push si du contenu distant serait détruit (`--i-reviewed-the-diff` pour override conscient). **Origine : incident du 28/07** — un push de templates locaux périmés a écrasé les réécritures d'articles de Laura (récupérées via snapshots curl, archives dans `seo-reports/recovery-20260728/`). C'était au moins la 10e occurrence de ce type d'erreur sur ce projet. Avant d'ÉDITER un JSON : `shopify theme pull -e dev --only <fichier>` juste avant. Avant de modifier un template d'article : snapshot curl de la page rendue.
2. **MCP Shopify : `get-shop-info` avant CHAQUE lecture/écriture.** Il bascule sans prévenir entre Laboté et Talika (France/UK/USA), dans les deux sens, d'un jour à l'autre. Ne JAMAIS appeler `switch-shop` dans un run autonome (révoque le token, ré-autorisation interactive requise).
3. **Publication d'article = relecture humaine obligatoire (P17, tranché par Robin le 11/08).** La routine/Claude rédige des brouillons (`isPublished: false`), les annonce avec leur URL admin (`https://admin.shopify.com/store/laboteparis/content/articles/<id>`), et c'est Robin/Laura qui publie après relecture. Pas de publication automatique, même sur GO ancien.
4. **NOGO P1 (11/08) : la page `/blogs/blog/astaxanthine` est INTOUCHABLE.** Ne jamais la rediriger/modifier — c'est elle qui porte le trafic (27 clics / 4 118 impr sur 28 j), pas le pilier. Si consolidation un jour : dans l'autre sens, sur proposition re-validée.
5. **Modifications de données de production** (articles, pages, produits) : uniquement sur GO explicite de Robin (le canal session vaut GO depuis le 11/08 ; sinon réponse « GO P\<n\> » aux rapports).
6. **⚠️ Architecture des articles récents : le contenu rendu vit dans les TEMPLATES de sections (`templates/article.*.json`), PAS dans le body de l'article.** Le body GraphQL n'est pas rendu sur ces layouts. Modifier un article = modifier son template (via safe-push) ; le body est synchronisé ensuite pour archivage seulement. Découvert à la dure le 11/08 (P6/P7 refaits).

## 3. Accès & outillage

- **Shopify CLI** : sur le cloud, le thème n'est plus lié à un compte utilisateur interactif — utiliser un **theme access token** en variable d'environnement `SHOPIFY_CLI_THEME_TOKEN` (à générer dans l'admin Shopify, app « Theme Access »). `theme-antiox/safe-push.sh` reste le seul chemin de push (script à migrer — voir §8).
- **Google (GA4 + GSC + Ads)** : en local, token multiscope `~/.config/google-ads/refresh_token_multiscope.txt` + `client_secret.json` (champ `installed`), qui **meurt tous les 7 jours** (app OAuth en mode Testing — P4 ouverte : « Publier l'application » dans Cloud Console le réglerait). Sur le cloud : recréer ce token et le stocker en variables d'environnement du sandbox (ex. `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET`, `GOOGLE_OAUTH_REFRESH_TOKEN`), jamais dans le repo.
- **GA4 Laboté** : `properties/321240418` (seul compte Laboté existant). **GSC** : `sc-domain:labote.com`, permission **siteOwner** (validation DNS TXT sur Route 53, posée le 28/07 — 3 lignes TXT à la racine, ne jamais en supprimer).
- **Vercel vault** : projet `labote-dashboard` (variables d'env partagées entre devices — `Labote-Dashboard/ENV-VAULT.md`). Le refresh token Google qui y est stocké est probablement mort.
- **MCP disponibles** (à reconnecter sur le compte d'équipe) : Shopify (règle n°2 !), Gmail (robinallainmkg — peut remplacer le SMTP/IMAP local), Klaviyo Laboté (Vmg53J), Supabase (drip B2B).
- **Blog LE JOURNAL** : `gid://shopify/Blog/92404580565`, handle `/blogs/news`. Blog legacy ingrédients : `/blogs/blog/` (56 fiches). Dates de publication réelles : flux `https://labote.com/blogs/news.atom` (le `lastmod` du sitemap est une date de MODIFICATION — piège connu).
- **Anti-bot** : curl rapide sur labote.com → pages de challenge (~8,8 Ko). User-Agent navigateur + param cache-buster + espacer les requêtes.

## 4. Ce qu'il faut savoir sur la DONNÉE (pièges mesure)

- **GSC = référence SEO** (clics/impressions/positions, ~3 j de latence). **GA4 = comportement on-site + monétisation seulement** : le bandeau cookies ampute ~45 % de la collecte organique.
- **GA4 juin 2026 (04/06→01/07) inexploitable** (Consent Mode cassé, corrigé le 02/07). GSC n'est pas affecté.
- **GA4 purchase et add_to_cart à ZÉRO** depuis fin juillet (begin_checkout et view_item OK) — P9 ouverte, à faire réparer (intégration Google & YouTube). Monétisation fiable = ShopifyQL (`run-analytics-query`) uniquement.
- **Bascule algorithmique datée du 25/07/2026** : position moyenne 11,8 → 15-19, ~255 requêtes sorties du top 10 en 10 jours, sans update Google confirmée ni problème technique. Toute comparaison qui traverse le 25/07 doit la mentionner. **Bonne nouvelle du 25/08 : reprise réelle, 70-99 clics/j les 18-21/08 (niveaux pré-bascule).**
- **Comparaisons GSC : toujours des fenêtres de MÊME longueur**, calées sur le dernier jour complet. Exclure les `pagePath` contenant `web-pixels@` en GA4, séparer blog vs produits.
- Tendance longue : érosion Avr25 (8 588 clics/mois) → 2026 (~1 900-2 700). Baisse générale : demande saisonnière + CTR (réponses IA) + positions. Rien n'a été supprimé.
- **Chiffres transmis par l'équipe** (résumés IA Shopify, etc.) : toujours re-vérifier à la source avant d'en tirer quoi que ce soit (cas vécu : « 1 139 sessions en 3 jours » qui était un cumul 12 mois).

## 5. État du plan SEO au 25/08

**Plan clusters** : `assets/Labote-SEO-astaxanthine.xlsx` (comparatif clusters + plan 10 contenus astaxanthine + checklist qualité article — fichier resté sur le Mac de Robin, à re-fournir si besoin). Calendrier vivant : `seo-reports/content-calendar.md`.

- **Cluster Astaxanthine (test n°1)** : 7/10 publiés. **5 brouillons au standard complet** (gabarit héro + sommaire sticky + FAQ + maillage + Sources, 1 300-1 600 mots — remis à niveau le 14-18/08 après le constat P18 « trop courts ») attendent la **relecture de Robin/Laura** : `astaxanthine-avis` (priorité 1 — requête n°1 du cluster, 1 226 impr pos 9,2), `teint-terne-que-faire`, `astaxanthine-gelules-ou-topique`, `astaxanthine-danger-effets-secondaires`, `pouvoir-antioxydant-paot`. **⚠️ AUCUNE publication depuis le 24/07 (32 jours) — c'est LE goulot. PAOT doit sortir avant le salon The New Well (4-6 septembre).**
- **Gel P16** : pas de rédaction d'articles neufs jusqu'au 01/09 (rétro prévue) — capacité sur refontes + CTR des pages déjà positionnées.
- **P10 fait (meta peptide-de-cuivre)** : CTR 1,87 % → 2,36 % à position égale — mesure J+28 à poursuivre.
- **Centella (test n°2)** : décision C0 tranchée par la donnée = ENRICHIR `/blogs/blog/centella-asiatica` (pas de pilier neuf). Texte complet prêt : `seo-reports/drafts/centella-asiatica-refonte.md` (à re-fournir si besoin) → application par `articleUpdate` (jamais articleCreate) **sur GO (P13)**.
- **Découverte P19 (11/08, signalée par Robin)** : le cluster ACNÉ/IMPERFECTIONS manquait au plan — c'est le 1er cluster du blog (10 articles, 158 clics / 25 010 impr sur 28 j, 10× l'astaxanthine). Refontes prioritaires : cicatrice-d-acne (pos 30,7 / 5 780 impr), boutons-rouges (15,5 / 7 362), acné-hormonale (19,9 / 3 362).
- **P20 (25/08)** : `comment-utiliser-astaxanthine` PAS INDEXÉ à J+32 — à investiguer (inspection URL, demande d'indexation).
- Backlog ouvert également : P3 (capture email fin d'article), P4 (publier l'app OAuth), P9 (tracking), P12 (3 pages antioxydant se cannibalisent), P14 (hreflang /en/).
- **Fait sur le site en juillet** : chips « Le soin concerné » dans le héro + carte produit sticky sous le sommaire sur ~79 articles du JOURNAL, sommaires réparés (0 ancre morte), metas des articles récents complétées, bloc produit fp-v2 passé à la charte claire.

## 6. La routine planifiée `labote-seo`

Tâche cron **mardi + vendredi ~8h05 Paris** (`routines/labote-seo/SKILL.md`, adapté du prompt original `~/.claude/scheduled-tasks/labote-seo/SKILL.md`). Son contrat :
- Analyse GSC/GA4/Shopify → rapport (archive `seo-reports/YYYY-MM-DD.md`) envoyé à Robin (Gmail sur le cloud, remplace le SMTP local).
- Rédige des brouillons (gabarit complet obligatoire), n'exécute sur le site QUE les propositions « GO P\<n\> » (backlog `routines/labote-seo/IMPROVEMENTS.md`).
- Premier et dernier geste de chaque run : `routines/labote-seo/HANDOFF.md`. Leçons : `routines/labote-seo/LEARNINGS.md` (les lire = obligatoire, une leçon récente bat le prompt).
- Sur le cloud, l'état (HANDOFF/LEARNINGS/IMPROVEMENTS) doit être **commité à chaque run** pour persister entre sessions — le prompt adapté le rappelle.

## 7. Les fichiers qui font foi (à lire au démarrage)

| Fichier | Rôle |
|---|---|
| `CLAUDE.md` (racine repo) | Règles courtes, chargées à chaque session |
| `MEMOIRE-PASSATION.md` | Ce document |
| `SEO-REPRISE.md` | État de reprise écrit pour Robin le 11/08 |
| `seo-reports/content-calendar.md` | File de production de contenu (source de vérité) |
| `routines/labote-seo/IMPROVEMENTS.md` | Backlog GO/NO-GO complet (P1→P20+, avec historique des arbitrages de Robin) |
| `routines/labote-seo/LEARNINGS.md` | TOUTES les leçons datées (pièges de mesure, incidents, règles) |
| `routines/labote-seo/HANDOFF.md` | Reliquat du dernier run |
| `assets/Labote-SEO-astaxanthine.xlsx` | Plan SEO clusters + checklist article (à re-fournir) |
| `theme-antiox/safe-push.sh` | LE chemin de push obligatoire (à re-fournir, voir §8) |
| `seo-reports/recovery-20260728/`, `theme-backups/` | Archives de récupération et pré-images de push (à re-fournir si besoin) |

## 8. Migration vers ce compte d'équipe (cloud) — état au 25/08/2026

Le repo d'origine du thème/de la routine (`robinallainmkg/labote-theme`, sur un compte GitHub personnel) n'est pas accessible depuis le compte Claude d'équipe qui héberge `Labote-Paris/point` — comptes GitHub différents, et une session ne peut pas mélanger des repos de deux propriétaires différents. Le contenu ci-dessus a donc été reconstitué dans `Labote-Paris/point` à partir de fichiers collés directement en conversation (SKILL.md, HANDOFF/LEARNINGS/IMPROVEMENTS.md, SEO-REPRISE.md, 3 derniers rapports), et non copié depuis le repo d'origine.

**Ce qui manque encore ici et reste à re-fournir (coller en conversation ou transférer le repo d'origine vers l'org `Labote-Paris`) :**
- `theme-antiox/safe-push.sh` (le script de sécurité lui-même — sans lui, aucune modification de thème ne doit être tentée sur le cloud)
- `assets/Labote-SEO-astaxanthine.xlsx` (plan de clusters)
- `seo-reports/drafts/centella-asiatica-refonte.md` (texte prêt pour P13)
- `seo-reports/cohorte.md` et `seo-reports/content-calendar.md` d'origine (des versions reconstruites à partir des rapports ont été créées, à vérifier/compléter)

**Checklist restante :**
1. Reconnecter les MCP sur ce compte : Shopify (vérifier `get-shop-info` = Labote !), Gmail, Klaviyo, Supabase.
2. Provisionner les secrets en variables d'environnement du sandbox cloud (jamais dans le repo) : `SHOPIFY_CLI_THEME_TOKEN`, `GOOGLE_OAUTH_CLIENT_ID`/`_SECRET`/`_REFRESH_TOKEN`.
3. Récupérer `safe-push.sh` et le xlsx du plan SEO pour restaurer la capacité complète de la routine.
4. Recréer la tâche planifiée mardi + vendredi 8h Paris à partir de `routines/labote-seo/SKILL.md`.
5. Premier réflexe métier : relancer la relecture des 5 brouillons (PAOT avant le 4/09) et la rétro P16 du 01/09.
