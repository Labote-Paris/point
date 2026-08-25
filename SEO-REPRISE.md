# Reprendre le projet SEO Laboté — point d'entrée unique

*Écrit le 11/08/2026 par la routine labote-seo, à la demande de Robin. Migré dans `Labote-Paris/point` le 25/08/2026 (compte Claude d'équipe cloud) — chemins adaptés au repo, contenu inchangé sinon. Pour l'état le plus frais (25/08), voir `routines/labote-seo/HANDOFF.md` et `seo-reports/2026-08-25.md`.*

---

## 1. Le projet en 5 lignes

Le SEO de labote.com repose sur un blog (LE JOURNAL `/blogs/news/` + legacy `/blogs/blog/`, 56 pages) et une routine automatisée qui tourne **mardi et vendredi à 8h** : elle analyse Search Console + GA4, rédige des brouillons d'articles, et propose des actions (P1, P2, P3…) validables par GO. Elle ne publie et ne modifie **jamais** le site sans un « GO P\<n\> » de Robin. Le chantier en cours : cluster astaxanthine (7 articles publiés sur 10) + refontes des pages legacy qui rankent déjà.

## 2. ⚡ Décisions — état au 11/08 après-midi (Robin a arbitré en session)

1. **P17 tranché — pas d'auto-publication.** Toute publication passe par une relecture humaine de Robin. La routine notifie chaque brouillon (liste + URL admin dans chaque rapport). Pour publier : admin → Contenu → Articles de blog → ouvrir le brouillon → Publier.
2. **P10 FAIT (GO Robin)** — meta de `peptide-de-cuivre` réécrites le 11/08 : title « Peptide de cuivre (GHK-Cu) : bienfaits, utilisation, avis » (57 c.), description 150 c. Effet CTR mesuré à J+14 (25/08) : 1,87 % → 2,36 % à position égale. Mesure J+28 à poursuivre.
3. **P16 (gel du contenu neuf)** — en clair : ne plus écrire de NOUVEAUX articles jusqu'au 01/09 et mettre l'énergie sur l'amélioration des pages qui rankent déjà (refontes, meta, maillage), parce que le contexte algo était défavorable au contenu neuf et que les refontes rapportent plus. La routine applique ce mode par défaut — dire « reprends la rédaction » pour l'annuler. Rétro et arbitrage prévus au run du 01/09.

Fait aussi le 11/08 sur délégation : **P6** (titre peau-sensible corrigé) et **P7** (2 liens satellites ajoutés au pilier).

Le backlog complet (20+ propositions) : [`routines/labote-seo/IMPROVEMENTS.md`](routines/labote-seo/IMPROVEMENTS.md)

## 3. État au 11/08/2026 (chiffres GSC, la référence)

- **Bascule algorithmique le 25/07, qui s'est aggravée jusqu'à mi-août puis résorbée** : position moyenne du site 11,8 → 17,4 au pire (7-9/08), puis reprise réelle constatée au 25/08 (70-99 clics/j les 18-21/08, niveaux pré-bascule — voir `seo-reports/2026-08-25.md`). Rien de cassé techniquement (tout en 200, canonical ok, pas de noindex, sitemap stable à 129 URLs). Re-classement algorithmique large d'environ 3 semaines, corrélé à une volatilité mondiale rapportée les 23-24/07.
- **Cluster astaxanthine : progresse lentement.** Meilleurs jalons au 25/08 : `astaxanthine-ou-vitamine-c` J+60 = 18 clics / 549 impr / pos 6,8 (meilleur du cluster) ; `oxydation-peau-effet` J+30 = 6 clics / 428 impr / pos 10,8. `comment-utiliser-astaxanthine` reste NON INDEXÉ à J+32 (P20). La page legacy `/blogs/blog/astaxanthine` fait toujours mieux que le pilier à elle seule (NOGO P1 — intouchable).
- **Ce qui marche** : `/blogs/blog/peptide-de-cuivre` et les pages legacy déjà rankées. D'où la stratégie : refontes > contenu neuf (P16).
- **Tracking e-commerce GA4 toujours cassé (P9)** : add_to_cart à 0 sur la dernière fenêtre mesurée (11-24/08) — inutilisable pour attribuer le CA au SEO. ShopifyQL reste la seule source fiable, disponible seulement quand le MCP est sur Labote (pas Talika).

## 4. Le contenu prêt à partir

**5 brouillons Shopify**, tous au standard complet depuis le 18/08 (blog LE JOURNAL, invisibles du public) — [voir les brouillons dans l'admin](https://admin.shopify.com/store/laboteparis/content/articles) :
| Ordre | Handle | Note |
|---|---|---|
| 1 | `astaxanthine-avis` | cible la requête n°1 du cluster (1 226 impr/28 j, pos 9,2) — P15 |
| 2 | `teint-terne-que-faire` | P8 |
| 3 | `astaxanthine-gelules-ou-topique` | |
| 4 | `astaxanthine-danger-effets-secondaires` | |
| 5 | `pouvoir-antioxydant-paot` | ⚠️ à sortir avant le salon The New Well (4-6 sept) |

**1 refonte prête** (texte non encore migré dans ce repo, à re-fournir) : `seo-reports/drafts/centella-asiatica-refonte.md` → à appliquer en `articleUpdate` sur `/blogs/blog/centella-asiatica` (⚠️ jamais en création : la page existante a du trafic historique, un doublon le jetterait). GO P13 requis.

Pour publier soi-même : admin Shopify → Contenu → Articles de blog → ouvrir le brouillon → « Publier ». La routine le détectera au run suivant (flux Atom).

## 5. Carte des fichiers (chemins adaptés au repo `Labote-Paris/point`)

| Fichier | Rôle |
|---|---|
| `seo-reports/YYYY-MM-DD.md` | Rapports de chaque run (le dernier = état le plus frais) |
| `seo-reports/content-calendar.md` | File de production : quoi publier, quoi rédiger, journal des décisions |
| `seo-reports/cohorte.md` | Juge de paix : clics GSC à J+30/60/90 de chaque article publié |
| `seo-reports/drafts/` | Textes rédigés en local (quand le MCP Shopify est indisponible) — à re-fournir |
| `routines/labote-seo/SKILL.md` | Le prompt de la routine (son « contrat »), adapté pour le cloud |
| `routines/labote-seo/IMPROVEMENTS.md` | Backlog P\<n\> avec statuts (proposé/validé/fait/abandonné) |
| `routines/labote-seo/HANDOFF.md` | Passation entre runs (à lire pour savoir où on en est) |
| `routines/labote-seo/LEARNINGS.md` | Leçons accumulées (pièges de mesure, incidents) |
| `assets/Labote-SEO-astaxanthine.xlsx` | Plan SEO d'origine : clusters, 10 contenus astaxanthine, checklist article (à re-fournir) |
| `theme-antiox/safe-push.sh` | LE chemin de push obligatoire (à re-fournir, voir `MEMOIRE-PASSATION.md` §8) |

## 6. Accès & outils

- **Search Console** (`sc-domain:labote.com`, référence SEO) et **GA4** (`properties/321240418`) : sur le cloud, auth via variables d'environnement (`GOOGLE_OAUTH_CLIENT_ID`/`_SECRET`/`_REFRESH_TOKEN`) plutôt que le fichier local `~/.config/google-ads/`. Le token expirait tous les 7 jours en local (app en mode Testing) — P4 (publier l'app OAuth) réglerait ça durablement, à faire aussi côté cloud.
- **MCP Shopify** : bascule aléatoirement entre Laboté et Talika — toujours vérifier `get-shop-info` avant toute action. Ne JAMAIS appeler `switch-shop` (révoque le token).
- **Thème Shopify** : 🔴 **RÈGLE ABSOLUE — l'équipe (Laura, Sophie, Chloé) modifie le site en continu dans l'admin.** Les copies locales de `theme-antiox/` sont TOUJOURS présumées périmées (surtout `templates/*.json`, `config/settings_data.json`, `assets/custom-style.css`). Tout push vers le thème live (#160447529173) est un déploiement en production et peut écraser leur travail. Donc : jamais de `shopify theme push` direct → uniquement `theme-antiox/safe-push.sh <fichiers>` (backup distant + diff + refus si du contenu distant serait détruit) ; avant d'éditer un JSON, `shopify theme pull -e dev --only <fichier>` d'abord ; snapshot curl des pages avant toute modif de template. Thème « Backup » #160817381589 (état du 21/07) en dernier recours. Sur le cloud, l'authentification CLI passe par `SHOPIFY_CLI_THEME_TOKEN` (variable d'environnement, token « Theme Access » généré dans l'admin).
- **Boucle de décision** : sur le cloud, remplace le SMTP/IMAP local par le connecteur Gmail (envoi du rapport + relevé des réponses GO/NOGO, sujet « [LABOTE-SEO] … »). Répondre « GO P8 P15 / NOGO P3 » suffit — le run suivant lit et exécute. Le canal session (Robin en direct avec Claude) reste aussi valide.

## 7. Pièges de mesure (les 4 qui coûtent cher)

1. **GA4 juin 2026 (04/06-01/07) est inexploitable** (consent mode cassé, collecte à 25 %) — aucune comparaison ne doit traverser juin.
2. **GSC = la référence SEO** (GA4 sous-estime l'organique blog de ~45 % à cause du bandeau cookies). GA4 sert au comportement on-site seulement.
3. **Toute comparaison qui traverse le 25/07** doit mentionner la bascule algorithmique.
4. **GSC a ~3 jours de retard** — toujours comparer des fenêtres de longueur STRICTEMENT égale, calées sur le dernier jour complet.
