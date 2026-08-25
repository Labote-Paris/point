# Export hebdomadaire Google Ads - Labote

Script et automatisation pour alimenter le point d'equipe marketing mensuel
(avec suivi hebdo) en donnees Google Ads, en complement de Shopify et Klaviyo
(deja branches en direct sur claude.ai).

## Ce que ca produit

Un CSV `google_ads_semaine_<date>.csv` avec une ligne par semaine (lundi ->
dimanche) :

```
semaine_debut, semaine_fin, spend, impressions, clics, conversions,
valeur_conversion, roas, nouveaux_clients
```

Avec `--by-campaign`, un second CSV `..._par_campagne.csv` ajoute une colonne
`campagne` et detaille chaque ligne par campagne en plus du total compte.

La colonne `nouveaux_clients` n'est remplie que si vous fournissez le nom
d'une (ou plusieurs) action(s) de conversion dediee au tracking des nouveaux
clients (`--new-customer-actions`). Sans action fournie, elle reste vide et
le script affiche un avertissement explicite.

## Mise en place (une seule fois)

1. **Developer token** : Google Ads > Outils > Centre API > demander un
   developer token (niveau "test" suffit pour un seul compte, "standard"
   sinon).
2. **OAuth client** (Google Cloud Console > APIs & Services > Identifiants) :
   creer un "OAuth client ID" type "Desktop app", activer l'API Google Ads.
3. **Refresh token** : generer une fois via le script d'auth fourni par la
   librairie officielle :
   ```
   pip install google-ads
   python -m google.ads.googleads.util.generate_user_credentials \
       --client_secrets_path=client_secret.json
   ```
   (voir la doc officielle "Google Ads API - Obtain a refresh token" pour le
   detail selon votre OS).
4. **Customer ID** : l'identifiant du compte Google Ads Labote (format
   `123-456-7890`, visible en haut a droite de l'interface Google Ads).

## Utilisation locale (ponctuelle)

```bash
pip install -r requirements.txt
cp google-ads.yaml.example google-ads.yaml   # puis remplir les valeurs
python scripts/google_ads_weekly_report.py \
    --customer-id 123-456-7890 \
    --weeks 4 \
    --by-campaign \
    --new-customer-actions "Nouveau client Shopify"
```

## Automatisation hebdomadaire (recommandee)

Le workflow `.github/workflows/google-ads-weekly-report.yml` tourne tous les
lundis a 06:00 UTC, exporte les 4 dernieres semaines pleines, et :

- publie le CSV en artifact de la Action (telechargeable 90 jours) ;
- committe l'historique dans `reports/` sur la branche.

### Secrets GitHub a configurer une fois

Les secrets sont stockes dans l'**environment** GitHub `Google` (Settings >
Environments > Google > Environment secrets), et non dans les secrets de
repo - le workflow reference `environment: Google` pour y avoir acces :

| Secret | Valeur |
|---|---|
| `GOOGLE_ADS_DEVELOPER_TOKEN` | developer token |
| `GOOGLE_ADS_CLIENT_ID` | OAuth client id |
| `GOOGLE_ADS_CLIENT_SECRET` | OAuth client secret |
| `GOOGLE_ADS_REFRESH_TOKEN` | refresh token |
| `GOOGLE_ADS_LOGIN_CUSTOMER_ID` | (optionnel) ID du compte manager (MCC) si applicable |
| `GOOGLE_ADS_CUSTOMER_ID` | customer ID du compte Labote a exporter par defaut |

Si l'environment `Google` a des regles de protection (reviewers requis,
branches autorisees limitees), le job planifie par le cron attendra une
validation manuelle avant de s'executer - verifiez Settings > Environments >
Google > Deployment protection rules si l'automatisation semble bloquee.

### Lancer manuellement (sans attendre le lundi)

Onglet "Actions" du repo > "Google Ads - export hebdomadaire" > "Run
workflow". Vous pouvez y surcharger ponctuellement le customer_id, le nombre
de semaines, l'option par-campagne et les actions "nouveau client" sans
toucher au code.

## Meta Ads (Facebook/Instagram)

Meme principe, script separe `scripts/meta_ads_weekly_report.py` et workflow
`.github/workflows/meta-ads-weekly-report.yml` (environment GitHub `Meta`).

Mise en place :
1. Creer une app sur developers.facebook.com, activer le produit "Marketing API".
2. Generer un access token (systeme utilisateur) avec la permission `ads_read`.
3. Recuperer l'ad account id, format `act_123456789`.

Secrets a ajouter dans l'environment GitHub `Meta` :

| Secret | Valeur |
|---|---|
| `META_ACCESS_TOKEN` | access token |
| `META_AD_ACCOUNT_ID` | `act_123456789` |

Usage local :
```bash
python scripts/meta_ads_weekly_report.py \
    --ad-account-id act_123456789 \
    --weeks 4 \
    --by-campaign
```

Meta n'a pas de metrique "conversions" universelle : `conversions` /
`valeur_conversion` somment les actions dont le type contient
`purchase` ou `omni_purchase` (`--conversion-actions` pour changer).
`nouveaux_clients` reste vide sauf si `--new-customer-actions` est fourni.

## Notes

- Les valeurs `spend` sont en devise du compte (cost_micros / 1 000 000).
- `roas` = valeur_conversion / spend, laisse vide si spend = 0.
- Le fichier `google-ads.yaml` (credentials locales) n'est jamais committe
  (voir `.gitignore`) ; en CI, tout passe par les secrets GitHub via
  variables d'environnement.
