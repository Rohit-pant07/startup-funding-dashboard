"""Data preparation and calculations for the funding dashboard."""
from pathlib import Path
import re

import pandas as pd

CSV = Path(__file__).with_name("startup_cleaned.csv")


def investor_names(text):
    """Keep first spelling per row and remove generic disclosure labels."""
    unique = {}
    for part in str(text).split(","):
        name = " ".join(part.split())
        name = re.sub(r"\s+(?:&|and)\s+(?:other|existing) investors?$", "", name, flags=re.I)
        if not name or re.fullmatch(
            r"(?:(?:undisclosed|existing|unknown|unnamed)(?: (?:angel )?investors?)?|others?|n/?a|-)",
            name, re.I
        ):
            continue
        unique.setdefault(name.casefold(), name)
    return list(unique.values())


def load_data(path=CSV):
    df = pd.read_csv(path).rename(columns={"start up": "startup"})
    for column in ["startup", "city", "vertical", "round", "investors"]:
        df[column] = df[column].fillna("Unknown").str.strip()
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    amount = pd.to_numeric(df["amount"], errors="coerce")
    df["amount"] = amount.where(amount > 0)
    df["names"] = df["investors"].map(investor_names)
    return df.sort_values("date", ascending=False, kind="stable")


def investor_index(df):
    # Store row IDs separately so co-investors never multiply a funding amount.
    names = df["names"].explode().dropna()
    return {group.iloc[0]: group.index.tolist()
            for _, group in names.groupby(names.str.casefold())}


def timeline(df, frequency):
    groups = df.dropna(subset=["date"]).resample(frequency, on="date")
    return pd.DataFrame({"Rounds": groups.size(),
                         "Amount": groups["amount"].sum(min_count=1)}).reset_index()


def history(df):
    return df[["date", "startup", "vertical", "city", "round", "investors", "amount"]].rename(
        columns={"date": "Date", "startup": "Startup", "vertical": "Sector",
                 "city": "City", "round": "Round", "investors": "Investors",
                 "amount": "Amount (₹ cr)"})

