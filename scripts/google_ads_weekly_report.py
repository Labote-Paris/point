#!/usr/bin/env python3
"""
Extraction hebdomadaire (lundi -> dimanche) des metriques Google Ads pour le
point d'equipe marketing Labote.

Produit un CSV "compte" avec une ligne par semaine et, en option, un CSV
"par campagne" avec le detail par campagne.

Colonnes du CSV compte :
    semaine_debut, semaine_fin, spend, impressions, clics, conversions,
    valeur_conversion, roas, nouveaux_clients

Le suivi des "nouveaux clients" repose sur une ou plusieurs actions de
conversion dediees (ex: "Nouveau client Shopify"). Si aucune action n'est
fournie via --new-customer-actions, la colonne nouveaux_clients est laissee
vide et un avertissement est affiche.

Authentification : via google-ads.yaml (voir google-ads.yaml.example) ou via
les variables d'environnement standard du client Google Ads Python
(GOOGLE_ADS_DEVELOPER_TOKEN, GOOGLE_ADS_CLIENT_ID, GOOGLE_ADS_CLIENT_SECRET,
GOOGLE_ADS_REFRESH_TOKEN, GOOGLE_ADS_LOGIN_CUSTOMER_ID).

Exemples :
    python google_ads_weekly_report.py \\
        --customer-id 123-456-7890 \\
        --weeks 4 \\
        --output google_ads_semaine_2026-08-25.csv \\
        --by-campaign \\
        --new-customer-actions "Nouveau client Shopify"
"""

import argparse
import csv
import datetime as dt
import sys
from collections import defaultdict

try:
    from google.ads.googleads.client import GoogleAdsClient
    from google.ads.googleads.errors import GoogleAdsException
except ImportError:
    print(
        "Le package 'google-ads' n'est pas installe. Lancez : pip install google-ads",
        file=sys.stderr,
    )
    raise

API_VERSION = "v25"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--customer-id", required=True, help="Customer ID Google Ads, avec ou sans tirets (ex: 123-456-7890)")
    p.add_argument("--config", default=None, help="Chemin vers google-ads.yaml (defaut: variables d'environnement / ~/google-ads.yaml)")

    period = p.add_mutually_exclusive_group(required=True)
    period.add_argument("--weeks", type=int, help="Nombre de semaines pleines (lundi->dimanche) precedant aujourd'hui, ex: 4")
    period.add_argument("--start-date", help="Date de debut YYYY-MM-DD (sera ramenee au lundi de sa semaine)")
    p.add_argument("--end-date", help="Date de fin YYYY-MM-DD (utilisee seulement avec --start-date, ramenee au dimanche de sa semaine)")

    p.add_argument("--output", default=None, help="Chemin du CSV compte en sortie (defaut: google_ads_semaine_<date_du_jour>.csv)")
    p.add_argument("--by-campaign", action="store_true", help="Produit en plus un CSV avec le detail par campagne")
    p.add_argument(
        "--new-customer-actions",
        default="",
        help="Liste (separee par des virgules) de noms d'actions de conversion a considerer comme 'nouveau client'. "
        "Correspondance insensible a la casse, sur une sous-chaine du nom de l'action.",
    )
    return p.parse_args()


def resolve_period(args):
    today = dt.date.today()

    if args.weeks is not None:
        last_monday = today - dt.timedelta(days=today.weekday())
        start = last_monday - dt.timedelta(weeks=args.weeks)
        end = last_monday - dt.timedelta(days=1)
        return start, end

    start = dt.date.fromisoformat(args.start_date)
    start = start - dt.timedelta(days=start.weekday())  # ramene au lundi

    if args.end_date:
        end = dt.date.fromisoformat(args.end_date)
    else:
        end = today - dt.timedelta(days=1)
    end = end + dt.timedelta(days=(6 - end.weekday()))  # ramene au dimanche

    return start, end


def build_client(args):
    if args.config:
        return GoogleAdsClient.load_from_storage(args.config, version=API_VERSION)
    try:
        return GoogleAdsClient.load_from_env(version=API_VERSION)
    except Exception:
        return GoogleAdsClient.load_from_storage(version=API_VERSION)


def run_query(client, customer_id, query):
    # Kept as a generator function so `service` (and its underlying gRPC
    # channel) stays alive for the lifetime of the stream iteration -
    # returning it directly let the channel get garbage-collected mid-stream.
    service = client.get_service("GoogleAdsService")
    yield from service.search_stream(customer_id=customer_id, query=query)


def fetch_core_metrics(client, customer_id, start, end, by_campaign):
    dims = "segments.week"
    if by_campaign:
        dims = "campaign.id, campaign.name, segments.week"

    query = f"""
        SELECT
            {dims},
            metrics.cost_micros,
            metrics.impressions,
            metrics.clicks,
            metrics.conversions,
            metrics.conversions_value
        FROM campaign
        WHERE segments.date BETWEEN '{start.isoformat()}' AND '{end.isoformat()}'
          AND campaign.status != 'REMOVED'
    """

    rows = defaultdict(lambda: {
        "spend": 0.0, "impressions": 0, "clics": 0,
        "conversions": 0.0, "valeur_conversion": 0.0,
    })

    for batch in run_query(client, customer_id, query):
        for row in batch.results:
            week = row.segments.week  # format YYYY-MM-DD, lundi de la semaine
            key = (week, row.campaign.name) if by_campaign else (week,)
            r = rows[key]
            r["spend"] += row.metrics.cost_micros / 1_000_000
            r["impressions"] += row.metrics.impressions
            r["clics"] += row.metrics.clicks
            r["conversions"] += row.metrics.conversions
            r["valeur_conversion"] += row.metrics.conversions_value

    return rows


def fetch_new_customers(client, customer_id, start, end, by_campaign, action_filters):
    if not action_filters:
        return {}

    dims = "segments.week, segments.conversion_action_name"
    if by_campaign:
        dims = "campaign.name, segments.week, segments.conversion_action_name"

    query = f"""
        SELECT
            {dims},
            metrics.conversions
        FROM campaign
        WHERE segments.date BETWEEN '{start.isoformat()}' AND '{end.isoformat()}'
          AND campaign.status != 'REMOVED'
    """

    filters_lower = [f.strip().lower() for f in action_filters if f.strip()]
    totals = defaultdict(float)

    for batch in run_query(client, customer_id, query):
        for row in batch.results:
            action_name = (row.segments.conversion_action_name or "").lower()
            if not any(f in action_name for f in filters_lower):
                continue
            week = row.segments.week
            key = (week, row.campaign.name) if by_campaign else (week,)
            totals[key] += row.metrics.conversions

    return totals


def week_bounds(monday_str):
    monday = dt.date.fromisoformat(monday_str)
    sunday = monday + dt.timedelta(days=6)
    return monday.isoformat(), sunday.isoformat()


def write_csv(path, rows, new_customers, by_campaign, warn_no_new_customers):
    fieldnames = ["semaine_debut", "semaine_fin"]
    if by_campaign:
        fieldnames.append("campagne")
    fieldnames += ["spend", "impressions", "clics", "conversions", "valeur_conversion", "roas", "nouveaux_clients"]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for key in sorted(rows.keys()):
            week = key[0]
            debut, fin = week_bounds(week)
            r = rows[key]
            spend = round(r["spend"], 2)
            valeur = round(r["valeur_conversion"], 2)
            roas = round(valeur / spend, 2) if spend > 0 else ""

            if warn_no_new_customers:
                nouveaux = ""
            else:
                nouveaux = new_customers.get(key, 0)
                nouveaux = round(nouveaux) if nouveaux else 0

            out = {
                "semaine_debut": debut,
                "semaine_fin": fin,
                "spend": spend,
                "impressions": int(r["impressions"]),
                "clics": int(r["clics"]),
                "conversions": round(r["conversions"], 2),
                "valeur_conversion": valeur,
                "roas": roas,
                "nouveaux_clients": nouveaux,
            }
            if by_campaign:
                out["campagne"] = key[1]
            writer.writerow(out)


def main():
    args = parse_args()
    start, end = resolve_period(args)
    customer_id = args.customer_id.replace("-", "")

    action_filters = [a for a in args.new_customer_actions.split(",") if a.strip()]
    warn_no_new_customers = not action_filters
    if warn_no_new_customers:
        print(
            "ATTENTION: aucune --new-customer-actions fournie -> la colonne "
            "'nouveaux_clients' sera laissee vide (non trackable sans action de "
            "conversion dediee).",
            file=sys.stderr,
        )

    client = build_client(args)

    try:
        core_account = fetch_core_metrics(client, customer_id, start, end, by_campaign=False)
        new_cust_account = fetch_new_customers(client, customer_id, start, end, by_campaign=False, action_filters=action_filters)
    except GoogleAdsException as ex:
        for error in ex.failure.errors:
            print(f"Erreur Google Ads: {error.message}", file=sys.stderr)
        sys.exit(1)

    today_str = dt.date.today().isoformat()
    output = args.output or f"google_ads_semaine_{today_str}.csv"
    write_csv(output, core_account, new_cust_account, by_campaign=False, warn_no_new_customers=warn_no_new_customers)
    print(f"CSV compte ecrit: {output}")

    if args.by_campaign:
        core_campaign = fetch_core_metrics(client, customer_id, start, end, by_campaign=True)
        new_cust_campaign = fetch_new_customers(client, customer_id, start, end, by_campaign=True, action_filters=action_filters)
        campaign_output = output.replace(".csv", "") + "_par_campagne.csv"
        write_csv(campaign_output, core_campaign, new_cust_campaign, by_campaign=True, warn_no_new_customers=warn_no_new_customers)
        print(f"CSV par campagne ecrit: {campaign_output}")


if __name__ == "__main__":
    main()
