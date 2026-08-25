#!/usr/bin/env python3
"""
Extraction hebdomadaire (lundi -> dimanche) des metriques Meta Ads
(Facebook/Instagram) via la Graph API, meme structure de sortie que
google_ads_weekly_report.py.

Meta n'a pas de metrique "conversions" universelle : on somme les
"actions" dont le action_type correspond a --conversion-actions
(defaut: "purchase,omni_purchase") pour conversions/valeur_conversion.

Colonnes du CSV compte :
    semaine_debut, semaine_fin, spend, impressions, clics, conversions,
    valeur_conversion, roas, nouveaux_clients

Authentification : --access-token / META_ACCESS_TOKEN (env), un access
token systeme utilisateur avec la permission ads_read.

Exemples :
    python meta_ads_weekly_report.py \\
        --ad-account-id act_123456789 \\
        --weeks 4 \\
        --output google_ads_semaine_2026-08-25.csv \\
        --by-campaign \\
        --new-customer-actions "complete_registration"
"""

import argparse
import csv
import datetime as dt
import os
import sys
from collections import defaultdict

import requests

GRAPH_API_VERSION = "v21.0"
GRAPH_API_BASE = f"https://graph.facebook.com/{GRAPH_API_VERSION}"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ad-account-id", required=True, help="ID du compte pub Meta, ex: act_123456789")
    p.add_argument("--access-token", default=os.environ.get("META_ACCESS_TOKEN"), help="Access token (defaut: variable META_ACCESS_TOKEN)")

    period = p.add_mutually_exclusive_group(required=True)
    period.add_argument("--weeks", type=int, help="Nombre de semaines pleines (lundi->dimanche) precedant aujourd'hui")
    period.add_argument("--start-date", help="Date de debut YYYY-MM-DD (ramenee au lundi de sa semaine)")
    p.add_argument("--end-date", help="Date de fin YYYY-MM-DD (utilisee seulement avec --start-date, ramenee au dimanche de sa semaine)")

    p.add_argument("--output", default=None, help="Chemin du CSV compte en sortie (defaut: meta_ads_semaine_<date_du_jour>.csv)")
    p.add_argument("--by-campaign", action="store_true", help="Produit en plus un CSV avec le detail par campagne")
    p.add_argument(
        "--conversion-actions",
        default="purchase,omni_purchase",
        help="Noms d'action_type (separes par des virgules, sous-chaine) comptes comme 'conversions'. "
        "Defaut: purchase,omni_purchase",
    )
    p.add_argument(
        "--new-customer-actions",
        default="",
        help="Noms d'action_type (separes par des virgules, sous-chaine) comptes comme 'nouveau client'. "
        "Vide par defaut -> colonne nouveaux_clients laissee vide.",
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
    start = start - dt.timedelta(days=start.weekday())

    if args.end_date:
        end = dt.date.fromisoformat(args.end_date)
    else:
        end = today - dt.timedelta(days=1)
    end = end + dt.timedelta(days=(6 - end.weekday()))

    return start, end


def fetch_insights(access_token, ad_account_id, start, end, by_campaign):
    fields = "spend,impressions,clicks,actions,action_values"
    params = {
        "access_token": access_token,
        "level": "campaign" if by_campaign else "account",
        "fields": fields,
        "time_increment": 7,
        "time_range": f'{{"since":"{start.isoformat()}","until":"{end.isoformat()}"}}',
        "limit": 500,
    }
    if by_campaign:
        fields += ",campaign_name"
        params["fields"] = fields

    url = f"{GRAPH_API_BASE}/{ad_account_id}/insights"
    rows = []
    while url:
        resp = requests.get(url, params=params, timeout=60)
        if resp.status_code != 200:
            print(f"Erreur Meta Graph API ({resp.status_code}): {resp.text}", file=sys.stderr)
            resp.raise_for_status()
        payload = resp.json()
        rows.extend(payload.get("data", []))
        next_page = payload.get("paging", {}).get("next")
        url = next_page
        params = None  # deja inclus dans l'URL "next"

    return rows


def sum_actions(actions, filters_lower, value_key="value"):
    if not actions or not filters_lower:
        return 0.0
    total = 0.0
    for a in actions:
        action_type = (a.get("action_type") or "").lower()
        if any(f in action_type for f in filters_lower):
            total += float(a.get(value_key, 0) or 0)
    return total


def aggregate(rows, by_campaign, conversion_filters, new_customer_filters):
    agg = defaultdict(lambda: {
        "spend": 0.0, "impressions": 0, "clics": 0,
        "conversions": 0.0, "valeur_conversion": 0.0, "nouveaux_clients": 0.0,
    })

    for row in rows:
        debut, fin = row["date_start"], row["date_stop"]
        key = (debut, fin, row["campaign_name"]) if by_campaign else (debut, fin)
        r = agg[key]
        r["spend"] += float(row.get("spend", 0) or 0)
        r["impressions"] += int(row.get("impressions", 0) or 0)
        r["clics"] += int(row.get("clicks", 0) or 0)
        r["conversions"] += sum_actions(row.get("actions"), conversion_filters)
        r["valeur_conversion"] += sum_actions(row.get("action_values"), conversion_filters)
        r["nouveaux_clients"] += sum_actions(row.get("actions"), new_customer_filters)

    return agg


def write_csv(path, agg, by_campaign, warn_no_new_customers):
    fieldnames = ["semaine_debut", "semaine_fin"]
    if by_campaign:
        fieldnames.append("campagne")
    fieldnames += ["spend", "impressions", "clics", "conversions", "valeur_conversion", "roas", "nouveaux_clients"]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for key in sorted(agg.keys()):
            debut, fin = key[0], key[1]
            r = agg[key]
            spend = round(r["spend"], 2)
            valeur = round(r["valeur_conversion"], 2)
            roas = round(valeur / spend, 2) if spend > 0 else ""
            nouveaux = "" if warn_no_new_customers else round(r["nouveaux_clients"])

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
                out["campagne"] = key[2]
            writer.writerow(out)


def main():
    args = parse_args()
    if not args.access_token:
        print("Aucun access token fourni (--access-token ou META_ACCESS_TOKEN).", file=sys.stderr)
        sys.exit(1)

    start, end = resolve_period(args)

    conversion_filters = [a.strip().lower() for a in args.conversion_actions.split(",") if a.strip()]
    new_customer_filters = [a.strip().lower() for a in args.new_customer_actions.split(",") if a.strip()]
    warn_no_new_customers = not new_customer_filters
    if warn_no_new_customers:
        print(
            "ATTENTION: aucune --new-customer-actions fournie -> la colonne "
            "'nouveaux_clients' sera laissee vide.",
            file=sys.stderr,
        )

    today_str = dt.date.today().isoformat()
    output = args.output or f"meta_ads_semaine_{today_str}.csv"

    rows = fetch_insights(args.access_token, args.ad_account_id, start, end, by_campaign=False)
    agg = aggregate(rows, by_campaign=False, conversion_filters=conversion_filters, new_customer_filters=new_customer_filters)
    write_csv(output, agg, by_campaign=False, warn_no_new_customers=warn_no_new_customers)
    print(f"CSV compte ecrit: {output}")

    if args.by_campaign:
        rows_c = fetch_insights(args.access_token, args.ad_account_id, start, end, by_campaign=True)
        agg_c = aggregate(rows_c, by_campaign=True, conversion_filters=conversion_filters, new_customer_filters=new_customer_filters)
        campaign_output = output.replace(".csv", "") + "_par_campagne.csv"
        write_csv(campaign_output, agg_c, by_campaign=True, warn_no_new_customers=warn_no_new_customers)
        print(f"CSV par campagne ecrit: {campaign_output}")


if __name__ == "__main__":
    main()
