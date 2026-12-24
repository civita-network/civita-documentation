"""
Yearly publication counts on computational/numerical modeling of concrete,
from OpenAlex, with a normalized series (share of all concrete papers).

Usage:
    pip install requests pandas matplotlib
    python concrete_modeling_trend.py --email you@example.org

Outputs: concrete_modeling_counts.csv and concrete_modeling_trend.png
"""
import argparse
import time

import matplotlib.pyplot as plt
import pandas as pd
import requests

API = "https://api.openalex.org/works"

MATERIAL = (
    '(concrete OR "reinforced concrete" OR cementitious OR "cement paste" '
    'OR mortar OR UHPC)'
)
METHOD = (
    '("finite element" OR "numerical model" OR "numerical simulation" '
    'OR "computational model" OR "discrete element" OR "lattice model" '
    'OR "mesoscale model" OR "multiscale model" OR peridynamics '
    'OR "phase field" OR "molecular dynamics" OR "damage model" '
    'OR "constitutive model")'
)
# OpenAlex files conference papers under "article"
DOC_TYPES = "article|review"


def yearly_counts(search, first, last, email, api_key=None):
    """Return {year: count} for a title+abstract boolean search."""
    params = {
        "filter": (
            f"title_and_abstract.search:{search},"
            f"type:{DOC_TYPES},"
            f"publication_year:{first}-{last}"
        ),
        "group_by": "publication_year",
        "mailto": email,
    }
    if api_key:
        params["api_key"] = api_key
    for attempt in range(5):
        r = requests.get(API, params=params, timeout=60)
        if r.status_code == 429:
            time.sleep(2 ** attempt)
            continue
        if r.status_code >= 400:
            raise SystemExit(f"OpenAlex error {r.status_code}:\n{r.text[:1000]}")
        groups = r.json()["group_by"]
        return {int(g["key"]): g["count"] for g in groups}
    raise RuntimeError("OpenAlex kept rate-limiting; try again later.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--email", required=True, help="for OpenAlex polite pool")
    ap.add_argument("--api-key", default=None, help="OpenAlex API key, if you have one")
    ap.add_argument("--first", type=int, default=1990)
    ap.add_argument("--last", type=int, default=2025, help="last COMPLETE year")
    args = ap.parse_args()

    topic = yearly_counts(f"{MATERIAL} AND {METHOD}", args.first, args.last,
                          args.email, args.api_key)
    base = yearly_counts(MATERIAL, args.first, args.last, args.email, args.api_key)

    years = range(args.first, args.last + 1)
    df = pd.DataFrame({
        "year": list(years),
        "modeling_papers": [topic.get(y, 0) for y in years],
        "all_concrete_papers": [base.get(y, 0) for y in years],
    })
    df["share_pct"] = 100 * df["modeling_papers"] / df["all_concrete_papers"].where(
        df["all_concrete_papers"] > 0)
    df.to_csv("concrete_modeling_counts.csv", index=False)
    print(df.to_string(index=False))

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    ax1.bar(df["year"], df["modeling_papers"], color="#3b6ea5")
    ax1.set_ylabel("Publications per year")
    ax1.set_title("Computational / numerical modeling of concrete (OpenAlex)")
    ax2.plot(df["year"], df["share_pct"], color="#c0504d", marker="o", ms=3)
    ax2.set_ylabel("Share of all concrete papers (%)")
    ax2.set_xlabel("Publication year")
    for ax in (ax1, ax2):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.3)
    fig.text(0.01, 0.005,
             f"Title+abstract search; articles (incl. conference papers) and reviews; "
             f"{args.first}-{args.last}. Retrieved {pd.Timestamp.today():%Y-%m-%d}.",
             fontsize=7, color="gray")
    fig.tight_layout()
    fig.savefig("concrete_modeling_trend.png", dpi=200)
    print("Saved concrete_modeling_trend.png and concrete_modeling_counts.csv")


if __name__ == "__main__":
    main()
