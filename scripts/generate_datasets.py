#!/usr/bin/env python3
"""Generate the six synthetic teaching datasets for Query & Frame.

The data is deterministic: running this script with the same seed produces
identical CSVs. Every table is synthetic and contains no real people.

Outputs:
  content/datasets/<dataset>/<table>.csv
  app/public/data/<dataset>/<table>.csv
  content/datasets.json
"""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
APP_DATA = ROOT / "app" / "public" / "data"
SEED = 20261201
rng = np.random.default_rng(SEED)

START = pd.Timestamp("2024-01-01")
END = pd.Timestamp("2025-12-31")
Q1_END = pd.Timestamp("2025-03-31")


def dt(value: pd.Timestamp | datetime) -> str:
    return pd.Timestamp(value).strftime("%Y-%m-%d")


def ts(value: pd.Timestamp | datetime) -> str:
    return pd.Timestamp(value).strftime("%Y-%m-%d %H:%M:%S")


def rand_date(start: pd.Timestamp, end: pd.Timestamp) -> pd.Timestamp:
    days = (end - start).days
    return start + pd.Timedelta(days=int(rng.integers(0, max(days, 1))))


def rand_ts(start: pd.Timestamp, end: pd.Timestamp) -> pd.Timestamp:
    seconds = int((end - start).total_seconds())
    return start + pd.Timedelta(seconds=int(rng.integers(0, max(seconds, 1))))


def choose(values, weights=None):
    return rng.choice(np.array(values, dtype=object), p=weights)


def rounded(value: float, digits: int = 2) -> float:
    return round(float(value), digits)


def write_dataset(slug: str, tables: dict[str, pd.DataFrame]) -> None:
    out_dir = CONTENT / "datasets" / slug
    app_dir = APP_DATA / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    app_dir.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        path = out_dir / f"{name}.csv"
        df.to_csv(path, index=False)
        shutil.copy2(path, app_dir / f"{name}.csv")
        print(f"  {slug}/{name}.csv  {len(df):>6,} rows  {len(df.columns)} cols")


def build_saas() -> dict[str, pd.DataFrame]:
    print("saas_growth")
    n = 420
    prefixes = [
        "Northwind", "Acme", "Lumen", "Harbor", "Atlas", "Cobalt", "Juniper",
        "Meridian", "Sable", "Orbit", "Tandem", "Vela", "Kestrel", "Mosaic",
        "Pine", "Summit", "Beacon", "Cedar", "Drift", "Ember", "Fable",
        "Grove", "Hearth", "Ionic", "Keel", "Loam", "Nimbus", "Onyx",
        "Prism", "Quarry", "Ridge", "Slate", "Thistle", "Umber", "Vista",
        "Willow", "Yarrow", "Zephyr",
    ]
    suffixes = ["Labs", "Systems", "Health", "Retail", "Logistics", "Works", "Group", "Cloud", "Analytics", "Studio"]
    industries = ["SaaS", "Fintech", "Healthcare", "Retail", "Logistics", "Education", "Media"]
    countries = ["US", "GB", "DE", "CA", "AU", "SG", "IN", "BR"]
    plans = ["Starter", "Growth", "Scale", "Enterprise"]
    sources = ["organic", "paid_search", "partner", "outbound", "referral"]

    account_ids = [f"A{i:04d}" for i in range(1, n + 1)]
    names = [f"{choose(prefixes)} {choose(suffixes)}" for _ in range(n)]
    for i in range(10):
        names[i] = f"Internal Sandbox {i + 1}"

    created = []
    for i in range(n):
        if i < 270:
            created.append(rand_date(pd.Timestamp("2024-01-01"), pd.Timestamp("2024-12-31")))
        else:
            created.append(rand_date(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-03-15")))

    # Status mix is chosen so the active base and Q1 trial conversion problems
    # both have a realistic population.
    statuses = []
    for i in range(n):
        if i < 10:
            statuses.append("active")
        elif created[i].year == 2024:
            statuses.append(choose(["active", "trial", "churned"], [0.72, 0.10, 0.18]))
        else:
            statuses.append(choose(["active", "trial", "churned"], [0.48, 0.42, 0.10]))

    plan = [choose(plans, [0.35, 0.30, 0.20, 0.15]) for _ in range(n)]
    seats = []
    for p in plan:
        if p == "Starter":
            seats.append(int(rng.integers(2, 21)))
        elif p == "Growth":
            seats.append(int(rng.integers(10, 101)))
        elif p == "Scale":
            seats.append(int(rng.integers(50, 301)))
        else:
            seats.append(int(rng.integers(100, 801)))

    industry = [choose(industries) for _ in range(n)]
    country = [choose(countries, [0.55, 0.12, 0.08, 0.08, 0.06, 0.04, 0.04, 0.03]) for _ in range(n)]
    source = [choose(sources, [0.30, 0.25, 0.15, 0.15, 0.15]) for _ in range(n)]

    # Q1 acquisition is deliberately source-dependent so the trial-conversion
    # problem has a real pattern to discover rather than random noise.
    conversion_by_source = {
        "organic": 0.48,
        "referral": 0.52,
        "partner": 0.42,
        "outbound": 0.35,
        "paid_search": 0.24,
    }
    for i in range(270, n):
        converted_flag = rng.random() < conversion_by_source[source[i]]
        if converted_flag:
            statuses[i] = "churned" if rng.random() < 0.12 else "active"
        else:
            statuses[i] = "trial"

    trial_started, converted, churned = [], [], []
    for i in range(n):
        if statuses[i] == "active" and i < 10:
            trial_started.append(pd.NaT)
            converted.append(created[i] + pd.Timedelta(days=2))
            churned.append(pd.NaT)
            continue
        if created[i].year == 2025 or rng.random() < 0.72:
            trial = created[i] + pd.Timedelta(days=int(rng.integers(0, 6)))
            trial_started.append(trial)
        else:
            trial = pd.NaT
            trial_started.append(pd.NaT)
        if statuses[i] in ("active", "churned"):
            base = trial if pd.notna(trial) else created[i]
            conv = base + pd.Timedelta(days=int(rng.integers(7, 31)))
            if conv > Q1_END:
                conv = Q1_END - pd.Timedelta(days=int(rng.integers(0, 5)))
            converted.append(conv)
            if statuses[i] == "churned":
                churn = conv + pd.Timedelta(days=int(rng.integers(45, 300)))
                if churn > Q1_END:
                    churn = Q1_END - pd.Timedelta(days=int(rng.integers(0, 20)))
                churned.append(churn)
            else:
                churned.append(pd.NaT)
        else:
            converted.append(pd.NaT)
            churned.append(pd.NaT)

    accounts = pd.DataFrame({
        "account_id": account_ids,
        "account_name": names,
        "industry": industry,
        "country": country,
        "plan": plan,
        "seats": seats,
        "status": statuses,
        "signup_source": source,
        "trial_started_at": [dt(x) if pd.notna(x) else "" for x in trial_started],
        "converted_at": [dt(x) if pd.notna(x) else "" for x in converted],
        "created_at": [dt(x) for x in created],
        "churned_at": [dt(x) if pd.notna(x) else "" for x in churned],
        "is_internal": [i < 10 for i in range(n)],
    })

    # Intentional quality issues.
    for i in rng.choice(np.arange(10, n), size=12, replace=False):
        accounts.loc[i, "industry"] = ""
    for i in rng.choice(np.arange(10, n), size=6, replace=False):
        accounts.loc[i, "country"] = ""
    for i in rng.choice(np.arange(10, n), size=4, replace=False):
        accounts.loc[i, "seats"] = 0

    mrr_base = {"Starter": 99, "Growth": 499, "Scale": 1499, "Enterprise": 4999}
    seat_rate = {"Starter": 15, "Growth": 25, "Scale": 40, "Enterprise": 60}

    subscriptions = []
    sid = 1
    for _, row in accounts.iterrows():
        if row["status"] == "trial":
            continue
        conv = pd.Timestamp(row["converted_at"]) if row["converted_at"] else pd.Timestamp(row["created_at"])
        current_plan = row["plan"]
        current_start = conv
        current_mrr = rounded(
            (mrr_base[current_plan] + seat_rate[current_plan] * max(int(row["seats"]), 1))
            * rng.uniform(0.92, 1.10),
            2,
        )
        upgrades = 0
        if rng.random() < 0.55:
            upgrades = 1
        if upgrades and rng.random() < 0.35:
            upgrades = 2

        periods = []
        for u in range(upgrades + 1):
            is_last = u == upgrades
            if not is_last:
                new_start = current_start + pd.Timedelta(days=int(rng.integers(100, 280)))
                if new_start > Q1_END:
                    is_last = True
                elif row["status"] == "churned" and new_start >= pd.Timestamp(row["churned_at"]):
                    is_last = True

            if is_last:
                if row["status"] == "churned":
                    end = pd.Timestamp(row["churned_at"])
                    if end < current_start:
                        end = current_start
                    status = "canceled"
                else:
                    end = pd.NaT
                    status = "active"
            else:
                end = new_start - pd.Timedelta(days=1)
                status = "canceled"

            periods.append({
                "subscription_id": f"S{sid:05d}",
                "account_id": row["account_id"],
                "plan": current_plan,
                "mrr": current_mrr,
                "started_at": dt(current_start),
                "ended_at": dt(end) if pd.notna(end) else "",
                "status": status,
            })
            sid += 1
            if is_last:
                break
            current_start = new_start
            current_plan = (
                choose(plans, [0.05, 0.35, 0.40, 0.20])
                if row["plan"] == "Enterprise"
                else choose(plans, [0.10, 0.45, 0.35, 0.10])
            )
            current_mrr = rounded(
                (mrr_base[current_plan] + seat_rate[current_plan] * max(int(row["seats"]), 1))
                * rng.uniform(0.95, 1.15),
                2,
            )

        subscriptions.extend(periods)

    subscriptions_df = pd.DataFrame(subscriptions)

    event_names = ["login", "dashboard_view", "report_export", "invite_member", "api_call", "alert_created"]
    features = ["dashboards", "reports", "alerts", "api", "sso", "exports"]
    event_rows = []
    active_accounts = accounts[accounts["status"] == "active"]
    for i, row in active_accounts.iterrows():
        if rng.random() > 0.82:
            continue
        count = int(rng.integers(5, 41))
        for _ in range(count):
            event_rows.append({
                "event_id": f"E{len(event_rows)+1:06d}",
                "account_id": row["account_id"],
                "event_name": choose(event_names, [0.30, 0.28, 0.12, 0.10, 0.12, 0.08]),
                "feature": choose(features, [0.28, 0.25, 0.15, 0.12, 0.08, 0.12]),
                "occurred_at": ts(rand_ts(pd.Timestamp("2025-01-01"), Q1_END)),
            })
    events = pd.DataFrame(event_rows)
    if len(events) > 8000:
        events = events.sample(n=8000, random_state=42).sort_values("occurred_at").reset_index(drop=True)
        events["event_id"] = [f"E{i+1:06d}" for i in range(len(events))]

    ticket_rows = []
    for i in range(650):
        row = accounts.sample(1, random_state=int(rng.integers(0, 1_000_000))).iloc[0]
        opened = rand_ts(pd.Timestamp("2025-01-01"), Q1_END)
        resolved = opened + pd.Timedelta(hours=int(rng.integers(1, 120))) if rng.random() < 0.78 else pd.NaT
        ticket_rows.append({
            "ticket_id": f"T{i+1:05d}",
            "account_id": row["account_id"],
            "opened_at": ts(opened),
            "resolved_at": ts(resolved) if pd.notna(resolved) else "",
            "priority": choose(["low", "normal", "high", "urgent"], [0.30, 0.45, 0.19, 0.06]),
            "satisfaction": int(rng.integers(1, 6)) if pd.notna(resolved) and rng.random() < 0.8 else "",
        })
    tickets = pd.DataFrame(ticket_rows)

    return {
        "accounts": accounts,
        "subscriptions": subscriptions_df,
        "events": events,
        "support_tickets": tickets,
    }


def build_ecommerce() -> dict[str, pd.DataFrame]:
    print("ecommerce")
    n_customers = 1000
    countries = ["US", "GB", "DE", "CA", "AU", "FR", "JP", "BR"]
    channels = ["organic", "paid_search", "social", "email", "referral", "affiliate"]
    customer_ids = [f"C{i:04d}" for i in range(1, n_customers + 1)]
    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "signup_date": [dt(rand_date(pd.Timestamp("2024-01-01"), pd.Timestamp("2025-10-31"))) for _ in range(n_customers)],
        "country": [choose(countries, [0.55, 0.12, 0.08, 0.08, 0.06, 0.05, 0.03, 0.03]) for _ in range(n_customers)],
        "acquisition_channel": [choose(channels, [0.30, 0.25, 0.18, 0.10, 0.10, 0.07]) for _ in range(n_customers)],
    })

    categories = ["Apparel", "Home", "Electronics", "Beauty", "Outdoor", "Grocery"]
    cat_weights = [0.28, 0.20, 0.16, 0.14, 0.12, 0.10]
    product_rows = []
    for i in range(1, 121):
        cat = choose(categories, cat_weights)
        if cat == "Apparel":
            price = rng.uniform(20, 120)
        elif cat == "Home":
            price = rng.uniform(30, 300)
        elif cat == "Electronics":
            price = rng.uniform(80, 900)
        elif cat == "Beauty":
            price = rng.uniform(10, 80)
        elif cat == "Outdoor":
            price = rng.uniform(40, 400)
        else:
            price = rng.uniform(5, 40)
        cost = price * rng.uniform(0.32, 0.58)
        product_rows.append({
            "product_id": f"P{i:03d}",
            "product_name": f"{cat} item {i:03d}",
            "category": cat,
            "cost": rounded(cost),
            "list_price": rounded(price),
        })
    products = pd.DataFrame(product_rows)

    order_ids = [f"O{i:05d}" for i in range(1, 3001)]
    order_dates = [rand_date(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-20")) for _ in range(3000)]
    order_status = [choose(["completed", "cancelled", "returned", "pending"], [0.82, 0.06, 0.07, 0.05]) for _ in range(3000)]
    order_channels = [choose(["web", "mobile", "marketplace", "store"], [0.45, 0.35, 0.12, 0.08]) for _ in range(3000)]
    orders = pd.DataFrame({
        "order_id": order_ids,
        "customer_id": [choose(customer_ids) for _ in range(3000)],
        "order_date": [dt(x) for x in order_dates],
        "status": order_status,
        "channel": order_channels,
        "shipping_country": [choose(countries, [0.55, 0.12, 0.08, 0.08, 0.06, 0.05, 0.03, 0.03]) for _ in range(3000)],
    })

    item_rows = []
    item_id = 1
    for _, order in orders.iterrows():
        n_items = int(rng.integers(1, 5))
        chosen = rng.choice(products["product_id"].to_numpy(), size=n_items, replace=False)
        for pid in chosen:
            prod = products[products["product_id"] == pid].iloc[0]
            qty = int(rng.integers(1, 5))
            unit = rounded(float(prod["list_price"]) * rng.uniform(0.88, 1.08))
            discount = choose([0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40],
                              [0.55, 0.08, 0.10, 0.08, 0.07, 0.05, 0.04, 0.02, 0.01])
            item_rows.append({
                "order_item_id": f"OI{item_id:06d}",
                "order_id": order["order_id"],
                "product_id": pid,
                "quantity": qty,
                "unit_price": unit,
                "discount": discount,
            })
            item_id += 1
    order_items = pd.DataFrame(item_rows)

    completed_items = order_items[order_items["order_id"].isin(
        orders[orders["status"] == "completed"]["order_id"]
    )].sample(n=min(420, len(order_items)), random_state=42)
    return_rows = []
    for i, item in enumerate(completed_items.itertuples(), start=1):
        order_date = pd.Timestamp(orders[orders["order_id"] == item.order_id]["order_date"].iloc[0])
        return_rows.append({
            "return_id": f"R{i:04d}",
            "order_item_id": item.order_item_id,
            "returned_at": dt(order_date + pd.Timedelta(days=int(rng.integers(3, 31)))),
            "reason": choose(["size", "damaged", "not_as_described", "changed_mind", "late"], [0.30, 0.14, 0.16, 0.32, 0.08]),
        })
    returns = pd.DataFrame(return_rows)

    return {
        "customers": customers,
        "orders": orders,
        "order_items": order_items,
        "products": products,
        "returns": returns,
    }


def build_payments() -> dict[str, pd.DataFrame]:
    print("payments_risk")
    n_customers = 1500
    countries = ["US", "GB", "DE", "CA", "AU", "SG", "IN", "BR"]
    customer_ids = [f"C{i:04d}" for i in range(1, n_customers + 1)]
    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "signup_date": [dt(rand_date(pd.Timestamp("2024-01-01"), pd.Timestamp("2025-06-30"))) for _ in range(n_customers)],
        "country": [choose(countries, [0.55, 0.12, 0.08, 0.08, 0.06, 0.04, 0.04, 0.03]) for _ in range(n_customers)],
        "segment": [choose(["consumer", "smb", "enterprise"], [0.60, 0.30, 0.10]) for _ in range(n_customers)],
        "risk_tier": [choose(["low", "medium", "high"], [0.65, 0.25, 0.10]) for _ in range(n_customers)],
    })

    categories = ["Travel", "Electronics", "Grocery", "Fashion", "Gaming", "Utilities", "Health"]
    cat_weights = [0.12, 0.14, 0.16, 0.18, 0.08, 0.16, 0.16]
    merchant_rows = []
    for i in range(1, 151):
        cat = choose(categories, cat_weights)
        merchant_rows.append({
            "merchant_id": f"M{i:03d}",
            "merchant_name": f"{cat} Merchant {i:03d}",
            "category": cat,
            "country": choose(countries, [0.55, 0.12, 0.08, 0.08, 0.06, 0.04, 0.04, 0.03]),
            "onboarded_at": dt(rand_date(pd.Timestamp("2023-01-01"), pd.Timestamp("2025-06-30"))),
        })
    merchants = pd.DataFrame(merchant_rows)

    tx_rows = []
    for i in range(8000):
        cust = customers.sample(1, random_state=int(rng.integers(0, 1_000_000))).iloc[0]
        merch = merchants.sample(1, random_state=int(rng.integers(0, 1_000_000))).iloc[0]
        base = {"consumer": 65, "smb": 180, "enterprise": 900}[cust["segment"]]
        cat_mult = {"Travel": 1.8, "Electronics": 1.6, "Grocery": 0.45, "Fashion": 0.8, "Gaming": 0.7, "Utilities": 0.55, "Health": 1.1}[merch["category"]]
        amount = rounded(max(2, rng.lognormal(mean=np.log(base * cat_mult), sigma=0.75)))
        status = choose(["captured", "failed", "refunded", "pending"], [0.82, 0.06, 0.07, 0.05])
        tx_rows.append({
            "transaction_id": f"T{i+1:06d}",
            "customer_id": cust["customer_id"],
            "merchant_id": merch["merchant_id"],
            "amount": amount,
            "currency": choose(["USD", "EUR", "GBP"], [0.80, 0.12, 0.08]),
            "status": status,
            "payment_method": choose(["card", "bank_transfer", "wallet"], [0.60, 0.20, 0.20]),
            "created_at": ts(rand_ts(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-20"))),
        })
    transactions = pd.DataFrame(tx_rows)

    captured = transactions[transactions["status"] == "captured"].copy()
    captured = captured.merge(merchants[["merchant_id", "category"]], on="merchant_id", how="left")
    risk = {"Gaming": 0.070, "Travel": 0.050, "Electronics": 0.030, "Fashion": 0.020, "Health": 0.010, "Grocery": 0.006, "Utilities": 0.007}
    weights = captured["category"].map(risk).fillna(0.01).to_numpy()
    weights = weights / weights.sum()
    chosen = rng.choice(captured.index.to_numpy(), size=min(180, len(captured)), replace=False, p=weights)
    cb_rows = []
    for i, idx in enumerate(chosen, start=1):
        tx = captured.loc[idx]
        opened = pd.Timestamp(tx["created_at"]) + pd.Timedelta(days=int(rng.integers(1, 61)))
        cb_rows.append({
            "chargeback_id": f"CB{i:04d}",
            "transaction_id": tx["transaction_id"],
            "reason": choose(["fraud", "product_not_received", "duplicate", "unauthorized"], [0.52, 0.18, 0.10, 0.20]),
            "opened_at": dt(opened),
            "status": choose(["won", "lost", "pending"], [0.35, 0.55, 0.10]),
            "amount": tx["amount"],
        })
    chargebacks = pd.DataFrame(cb_rows)

    return {
        "customers": customers,
        "merchants": merchants,
        "transactions": transactions,
        "chargebacks": chargebacks,
    }


def build_city() -> dict[str, pd.DataFrame]:
    print("city_services")
    hoods = [
        ("N0001", "Alder Heights", 82_000, "North"),
        ("N0002", "Birchwood", 54_000, "North"),
        ("N0003", "Cedar Park", 39_000, "North"),
        ("N0004", "Downtown", 121_000, "Central"),
        ("N0005", "Elm Crossing", 67_000, "Central"),
        ("N0006", "Foundry District", 45_000, "Central"),
        ("N0007", "Grove Hill", 73_000, "South"),
        ("N0008", "Harbor Point", 58_000, "South"),
        ("N0009", "Iris Valley", 31_000, "South"),
        ("N0010", "Juniper Flats", 92_000, "West"),
        ("N0011", "Kestrel Creek", 48_000, "West"),
        ("N0012", "Linden Square", 63_000, "West"),
    ]
    neighborhoods = pd.DataFrame(hoods, columns=["neighborhood_id", "name", "population", "district"])

    sla_rows = [
        ("Public Works", "pothole", 48),
        ("Public Works", "streetlight", 72),
        ("Public Works", "sidewalk", 120),
        ("Water", "water_leak", 24),
        ("Water", "permit", 168),
        ("Transportation", "traffic_signal", 48),
        ("Transportation", "sidewalk", 120),
        ("Parks", "tree", 96),
        ("Parks", "trash", 48),
        ("Sanitation", "trash", 24),
        ("Sanitation", "noise", 72),
        ("Housing", "permit", 168),
        ("Housing", "noise", 72),
        ("Health", "noise", 48),
        ("Health", "permit", 168),
    ]
    sla_targets = pd.DataFrame(sla_rows, columns=["agency", "service_type", "target_hours"])

    agency_services = {
        "Public Works": ["pothole", "streetlight", "sidewalk"],
        "Water": ["water_leak", "permit"],
        "Transportation": ["traffic_signal", "sidewalk"],
        "Parks": ["tree", "trash"],
        "Sanitation": ["trash", "noise"],
        "Housing": ["permit", "noise"],
        "Health": ["noise", "permit", "other"],
    }
    agency_weights = [0.20, 0.16, 0.14, 0.13, 0.13, 0.12, 0.12]
    agencies = list(agency_services.keys())
    target_map = {(r.agency, r.service_type): r.target_hours for r in sla_targets.itertuples()}

    req_rows = []
    for i in range(2000):
        agency = choose(agencies, agency_weights)
        service = choose(agency_services[agency])
        created = rand_ts(pd.Timestamp("2024-01-01"), pd.Timestamp("2025-12-20"))
        status = choose(["closed", "open", "in_progress"], [0.82, 0.12, 0.06])
        closed = pd.NaT
        if status == "closed":
            target = target_map.get((agency, service), 72)
            hours = float(rng.lognormal(mean=np.log(max(target * 0.78, 1)), sigma=0.85))
            closed = created + pd.Timedelta(hours=max(1, int(hours)))
            if closed > pd.Timestamp("2025-12-31"):
                closed = pd.Timestamp("2025-12-31")
        req_rows.append({
            "request_id": f"R{i+1:05d}",
            "created_at": ts(created),
            "closed_at": ts(closed) if pd.notna(closed) else "",
            "agency": agency,
            "service_type": service,
            "neighborhood_id": choose(neighborhoods["neighborhood_id"].tolist()),
            "status": status,
            "priority": choose(["low", "normal", "high"], [0.35, 0.55, 0.10]),
            "channel": choose(["web", "phone", "app", "walk_in"], [0.42, 0.28, 0.22, 0.08]),
            "requester_id": f"RQ{int(rng.integers(1, 700)):04d}",
        })
    requests = pd.DataFrame(req_rows)

    # Bias open/in-progress requests toward recent dates so the backlog-aging
    # problem has a realistic mix of age buckets rather than one old pile.
    open_mask = requests["status"].isin(["open", "in_progress"])
    for idx in requests[open_mask].index:
        roll = rng.random()
        if roll < 0.42:
            created = rand_ts(pd.Timestamp("2025-11-01"), pd.Timestamp("2025-12-30"))
        elif roll < 0.72:
            created = rand_ts(pd.Timestamp("2025-09-01"), pd.Timestamp("2025-10-31"))
        else:
            continue
        requests.loc[idx, "created_at"] = ts(created)
        requests.loc[idx, "closed_at"] = ""

    # A few quality traps: closed before created, only on closed requests.
    closed_idx = requests[requests["status"] == "closed"].index.to_numpy()
    bad_idx = rng.choice(closed_idx, size=5, replace=False)
    for idx in bad_idx:
        created = pd.Timestamp(requests.loc[idx, "created_at"])
        requests.loc[idx, "closed_at"] = ts(created - pd.Timedelta(hours=int(rng.integers(1, 8))))

    budgets = pd.DataFrame([
        {"agency": agency, "fiscal_year": year, "budget_usd": rounded(rng.uniform(1.2, 18.0) * 1_000_000, 0)}
        for agency in agencies for year in (2024, 2025)
    ])

    return {
        "neighborhoods": neighborhoods,
        "sla_targets": sla_targets,
        "requests": requests,
        "budgets": budgets,
    }


def build_marketing() -> dict[str, pd.DataFrame]:
    print("campaign_performance")
    channels = ["Search", "Social", "Display", "Email", "Podcast", "Affiliate"]
    channel_weights = [0.24, 0.22, 0.18, 0.14, 0.10, 0.12]
    objectives = ["awareness", "acquisition", "retention"]
    campaign_rows = []
    for i in range(1, 41):
        start = rand_date(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-10-01"))
        duration = int(rng.integers(30, 181))
        end = start + pd.Timedelta(days=duration)
        channel = choose(channels, channel_weights)
        campaign_rows.append({
            "campaign_id": f"CMP{i:03d}",
            "campaign_name": f"{channel} campaign {i:03d}",
            "channel": channel,
            "start_date": dt(start),
            "end_date": dt(end),
            "budget": rounded(rng.uniform(5_000, 150_000), 0),
            "objective": choose(objectives, [0.25, 0.60, 0.15]),
        })
    campaigns = pd.DataFrame(campaign_rows)

    spend_rows = []
    conversion_rows = []
    for camp in campaigns.itertuples():
        start = pd.Timestamp(camp.start_date)
        end = min(pd.Timestamp(camp.end_date), pd.Timestamp("2025-12-20"))
        days = max((end - start).days + 1, 1)
        budget = float(camp.budget)
        for d in range(days):
            day = start + pd.Timedelta(days=d)
            daily_budget = budget / days * rng.uniform(0.65, 1.35)
            impressions = int(max(100, daily_budget * rng.uniform(8, 30)))
            ctr = rng.uniform(0.008, 0.045)
            clicks = int(max(1, impressions * ctr))
            spend_rows.append({
                "spend_id": f"DS{len(spend_rows)+1:06d}",
                "campaign_id": camp.campaign_id,
                "date": dt(day),
                "spend": rounded(daily_budget),
                "impressions": impressions,
                "clicks": clicks,
            })
            if rng.random() < 0.55:
                conv = int(rng.poisson(max(0.5, clicks * rng.uniform(0.01, 0.06))))
                if conv > 0:
                    aov = {"Search": 190, "Social": 150, "Display": 120, "Email": 230, "Podcast": 180, "Affiliate": 160}[camp.channel]
                    conversion_rows.append({
                        "conversion_id": f"CV{len(conversion_rows)+1:06d}",
                        "campaign_id": camp.campaign_id,
                        "date": dt(day),
                        "conversions": conv,
                        "revenue": rounded(conv * aov * rng.uniform(0.8, 1.25)),
                        "new_customers": int(max(0, round(conv * rng.uniform(0.35, 0.7)))),
                    })
    daily_spend = pd.DataFrame(spend_rows)
    conversions = pd.DataFrame(conversion_rows)

    return {
        "campaigns": campaigns,
        "daily_spend": daily_spend,
        "conversions": conversions,
    }


def build_healthcare() -> dict[str, pd.DataFrame]:
    print("care_operations")
    n_patients = 850
    age_bands = ["0-17", "18-34", "35-49", "50-64", "65+"]
    regions = ["North", "South", "East", "West"]
    insurance = ["Commercial", "Medicare", "Medicaid", "Self-pay"]
    patient_ids = [f"PT{i:04d}" for i in range(1, n_patients + 1)]
    patients = pd.DataFrame({
        "patient_id": patient_ids,
        "age_band": [choose(age_bands, [0.10, 0.24, 0.24, 0.22, 0.20]) for _ in range(n_patients)],
        "sex": [choose(["F", "M", "Other"], [0.51, 0.47, 0.02]) for _ in range(n_patients)],
        "region": [choose(regions, [0.30, 0.26, 0.24, 0.20]) for _ in range(n_patients)],
        "insurance": [choose(insurance, [0.52, 0.24, 0.18, 0.06]) for _ in range(n_patients)],
    })

    departments = pd.DataFrame([
        ("D01", "Emergency", "1", 28),
        ("D02", "Cardiology", "3", 18),
        ("D03", "Orthopedics", "4", 22),
        ("D04", "Pediatrics", "2", 20),
        ("D05", "Oncology", "5", 16),
        ("D06", "Neurology", "6", 14),
    ], columns=["department_id", "name", "floor", "beds"])

    dept_weights = [0.40, 0.12, 0.12, 0.14, 0.10, 0.12]
    dept_ids = departments["department_id"].tolist()
    wait_median = {"D01": 48, "D02": 22, "D03": 28, "D04": 18, "D05": 26, "D06": 34}
    los_median = {"D01": 4.5, "D02": 26, "D03": 18, "D04": 3.2, "D05": 30, "D06": 20}

    encounter_rows = []
    for i in range(3600):
        patient = patients.sample(1, random_state=int(rng.integers(0, 1_000_000))).iloc[0]
        dept_id = choose(dept_ids, dept_weights)
        arrived = rand_ts(pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-20"))
        triaged = arrived + pd.Timedelta(minutes=int(rng.integers(3, 31)))
        status = choose(["discharged", "admitted", "transferred", "left_without_being_seen"], [0.85, 0.07, 0.03, 0.05])
        if status == "left_without_being_seen":
            seen = pd.NaT
            discharged = pd.NaT
            readmitted = False
        else:
            wait = max(2, float(rng.lognormal(mean=np.log(wait_median[dept_id]), sigma=0.65)))
            seen = triaged + pd.Timedelta(minutes=int(wait))
            los_hours = max(0.5, float(rng.lognormal(mean=np.log(los_median[dept_id]), sigma=0.55)))
            discharged = seen + pd.Timedelta(hours=los_hours)
            readmitted = bool(rng.random() < (0.06 if patient["age_band"] in ("0-17", "18-34") else 0.12 if patient["age_band"] in ("35-49", "50-64") else 0.18))
        encounter_rows.append({
            "encounter_id": f"ENC{i+1:05d}",
            "patient_id": patient["patient_id"],
            "department_id": dept_id,
            "arrived_at": ts(arrived),
            "triaged_at": ts(triaged),
            "seen_at": ts(seen) if pd.notna(seen) else "",
            "discharged_at": ts(discharged) if pd.notna(discharged) else "",
            "acuity": int(rng.integers(1, 6)),
            "status": status,
            "readmitted_30d": readmitted,
        })
    encounters = pd.DataFrame(encounter_rows)

    # A few timestamp quality traps.
    for idx in rng.choice(encounters.index.to_numpy(), size=4, replace=False):
        if encounters.loc[idx, "seen_at"]:
            seen = pd.Timestamp(encounters.loc[idx, "seen_at"])
            encounters.loc[idx, "triaged_at"] = ts(seen + pd.Timedelta(minutes=int(rng.integers(1, 10))))

    staffing_rows = []
    for dept_id in dept_ids:
        for d in range(92):
            day = pd.Timestamp("2025-10-01") + pd.Timedelta(days=d)
            base_nurses = {"D01": 14, "D02": 7, "D03": 8, "D04": 7, "D05": 6, "D06": 6}[dept_id]
            staffing_rows.append({
                "staffing_id": f"ST{len(staffing_rows)+1:05d}",
                "department_id": dept_id,
                "shift_date": dt(day),
                "nurses": max(1, int(base_nurses + rng.integers(-2, 4))),
                "physicians": max(1, int({"D01": 4, "D02": 3, "D03": 3, "D04": 2, "D05": 2, "D06": 2}[dept_id] + rng.integers(-1, 2))),
            })
    staffing = pd.DataFrame(staffing_rows)

    return {
        "patients": patients,
        "departments": departments,
        "encounters": encounters,
        "staffing": staffing,
    }


def main() -> None:
    CONTENT.mkdir(parents=True, exist_ok=True)
    APP_DATA.mkdir(parents=True, exist_ok=True)

    datasets = {
        "saas_growth": build_saas(),
        "ecommerce": build_ecommerce(),
        "payments_risk": build_payments(),
        "city_services": build_city(),
        "campaign_performance": build_marketing(),
        "care_operations": build_healthcare(),
    }

    for slug, tables in datasets.items():
        write_dataset(slug, tables)

    metadata = {}
    titles = {
        "saas_growth": ("SaaS Growth", "B2B SaaS accounts, subscriptions, product events, and support."),
        "ecommerce": ("Commerce Orders", "Direct-to-consumer orders, line items, products, and returns."),
        "payments_risk": ("Payments Risk", "Customers, merchants, transactions, and chargebacks."),
        "city_services": ("City Services", "311 requests, neighborhoods, SLA targets, and agency budgets."),
        "campaign_performance": ("Campaign Performance", "Marketing campaigns, daily spend, and conversions."),
        "care_operations": ("Care Operations", "Synthetic encounters, departments, patients, and staffing."),
    }
    for slug, tables in datasets.items():
        title, description = titles[slug]
        metadata[slug] = {
            "id": slug,
            "title": title,
            "description": description,
            "tables": {
                name: {"rows": int(len(df)), "columns": list(df.columns)}
                for name, df in tables.items()
            },
        }

    (CONTENT / "datasets.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"\nWrote {len(metadata)} datasets and content/datasets.json")


if __name__ == "__main__":
    main()
