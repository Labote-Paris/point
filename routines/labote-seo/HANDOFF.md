# HANDOFF — labote-seo

2026-08-28 attendu — dernier run complet : 2026-08-25 ~08h20, rapport écrit (seo-reports/2026-08-25.md) et envoyé par email (SMTP_SSL 465, « EMAIL SENT »).

## Faits marquants du run du 25/08
- **REPRISE CONFIRMÉE** : 70-99 clics/j les 18-21/08 (= niveau pré-bascule). 14 j GSC : site 825 (+12 %), blog 491 (+18 %). Traîne 50+ en recul (851→701), top 10 à 1 349. La bascule du 25/07 = épisode de ~3 semaines, comparaisons redevenues normales.
- **5 jalons cohorte renseignés** : ou-vitamine-c J+60 = 18 clics pos 6,8 (meilleur du cluster) ; oxydation-peau-effet J+30 = 6 clics pos 10,8 ; ou-retinol J+60 = 2 clics pos 32 (échec) ; peau-sensible J+30 = 0 clic ; **comment-utiliser J+30 = PAS INDEXÉ** (« Discovered - currently not indexed » à J+32) → **P20 proposé** (demande d'indexation manuelle GSC par Robin).
- **P10 J+14 mesuré** : peptide CTR 1,87 %→2,36 % à position égale (12-22/08 : 177 clics / 7 514 impr / pos 6,5). Effet meta réel. J+28 à mesurer au run du 08/09.
- MCP sur Talika UK (4e fois sur 6), 0 GO IMAP/session, 0 publication depuis le 24/07 (32 j).

## Non terminé / à reprendre (run du 28/08)
- **Sync d'archivage des bodies** danger-effets (613167661269) + paot (613167726805) SI MCP = Labote (3e report, cosmétique).
- **⚠️ RAPPEL SALON** : pouvoir-antioxydant-paot à publier avant The New Well (4-6 sept) — le répéter dans chaque rapport.
- **NOUVEAU check santé à systématiser** : URL Inspection API sur tout article publié < 60 j (leçon du 25/08).
- **RÉTRO MENSUELLE au prochain run** (28/08 est le dernier run d'août ; si la règle « 1er run du mois » est stricte, la rétro tombe au 01/09 — vendredi 28/08 = run normal, mardi 01/09 = rétro). Matière prête : cohorte.md complet (7 jalons mesurés), critère de bascule cluster à trancher (2 articles sur 7 produisent des clics ; cluster ~2-5 clics/sem).
- P13 (Centella) : GO toujours absent. P16 : gel jusqu'au 01/09.

## Baseline chiffrée (25/08, dernier jour GSC complet = 22/08)
- GSC 14 j (09-22/08 vs 26/07-08/08) : site 825 / 53 939 / pos 16,5 (vs 738 / 51 428 / 17,3) ; blog 491 / 45 600 / 16,2 (vs 417 / 44 220 / 16,3).
- Clics/j 16-22/08 : 57, 57, 70, 80, 99, 98, 65.
- Buckets 10 j (13-22/08 vs 03-12/08) : total 3 467 vs 3 926, top10 1 349 vs 1 295, 21-50 933 vs 1 207, 50+ 701 vs 851.
- Cluster semaine 17-22/08 (6 j) : 2 clics / 237 impr. Pilier 14 j : 0 clic / 100 impr / pos 7,2. Legacy astaxanthine 14 j : 9 / 2 005 / 11,8.
- Peptide 12-22/08 : 177 / 7 514 / 6,5 / CTR 2,36 %.
- GA4 14 j (11-24/08 vs 28/07-10/08) : total 1 903 vs 2 595 ; orga site 569 vs 515 ; blog orga 279 vs 252. Events : purchase 11 / add_to_cart 0 / begin_checkout 9 → P9 cassée.

## État du blog au 25/08 (pour diff)
- Dernière publication : 24/07 (Atom). Sitemap blogs : 129 URLs. 5 URLs clés en 200. 8 brouillons tous au standard.
- comment-utiliser-astaxanthine : non indexé (à re-vérifier par URL Inspection après GO P20).

## Migration cloud (25/08/2026)
- Routine, état (ce fichier + LEARNINGS/IMPROVEMENTS) et 3 derniers rapports migrés dans `Labote-Paris/point` (repo d'origine `labote-theme` inaccessible depuis ce compte — voir `MEMOIRE-PASSATION.md` §8). Chemins du SKILL.md adaptés (`routines/labote-seo/`), SMTP/IMAP à remplacer par le connecteur Gmail, `SHOPIFY_CLI_THEME_TOKEN` à provisionner. `safe-push.sh`, le xlsx du plan et `cohorte.md`/`content-calendar.md` d'origine restent à re-fournir.
- **GA4/Search Console pas encore branchés sur ce compte cloud** (confirmé 25/08 : aucun connecteur marketplace GA4/GSC n'existe, contrairement à Gmail/Drive/Klaviyo/Shopify déjà connectés). Décision de Robin : réutiliser le token OAuth existant (`~/.config/google-ads/client_secret.json` + `refresh_token_multiscope.txt`) plutôt que republier l'app OAuth tout de suite. Reste à faire côté Robin : poser `GOOGLE_OAUTH_CLIENT_ID`/`_CLIENT_SECRET`/`_REFRESH_TOKEN` en variables d'environnement de CET environnement cloud (pas dans le repo, pas collées en chat), puis relancer une session pour qu'elles soient prises en compte. Tant que ce n'est pas fait, aucun refresh de stats cluster (GSC = référence SEO) n'est possible depuis le cloud.
- **Nouveau brouillon repéré hors suivi (25/08, via capture Shopify de Robin)** : « À quel âge boire du collagène ? » visible en Hidden dans l'admin, absent de `content-calendar.md`/`IMPROVEMENTS.md` — à intégrer au calendrier au prochain run (créé par quelqu'un d'autre, pas la routine).
