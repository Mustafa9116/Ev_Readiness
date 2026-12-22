import pandas as pd

# read the three clean tables
chargers = pd.read_csv("data/processed/charging_points_clean.csv")
ev = pd.read_csv("data/processed/ev_clean.csv")
total = pd.read_csv("data/processed/total_cars_clean.csv")

# rename value/flag in each table so they don't clash when joined
chargers = chargers.rename(columns={"value": "charging_points", "flag": "flag_points"})
ev = ev.rename(columns={"value": "ev_stock", "flag": "flag_ev"})
total = total.rename(columns={"value": "total_cars", "flag": "flag_total"})

# join: keep every charger row, add EV and total cars where country and year match
df = chargers.merge(ev, on=["geo", "year"], how="left")
df = df.merge(total, on=["geo", "year"], how="left")
print("rows and columns after join:", df.shape)
print("empty cells per column:")
print(df.isna().sum())
print("rows with no EV number:")
print(df[df["ev_stock"].isna()])

# main numbers
df["evs_per_charger"] = df["ev_stock"] / df["charging_points"]
df["ev_share_pct"] = df["ev_stock"] / df["total_cars"] * 100

print("Hungary:")
print(df[df["geo"] == "Hungary"][["year", "evs_per_charger", "ev_share_pct"]])

# 2025 ranking: best supplied first
y2025 = df[df["year"] == 2025].dropna(subset=["evs_per_charger"]).sort_values("evs_per_charger")
print("5 best supplied in 2025:")
print(y2025[["geo", "evs_per_charger", "ev_share_pct"]].head(5))
print("5 most crowded in 2025:")
print(y2025[["geo", "evs_per_charger", "ev_share_pct"]].tail(5))

# which year to rank? count countries with a result in each year
complete = df.dropna(subset=["evs_per_charger"])
print("countries with a result per year:")
print(complete.groupby("year").size())

in_2024 = complete[complete["year"] == 2024]["geo"].unique()
in_2025 = complete[complete["year"] == 2025]["geo"].unique()
print("only in 2024:")
for country in in_2024:
    if country not in in_2025:
        print(country)
print("only in 2025:")
for country in in_2025:
    if country not in in_2024:
        print(country)

# growth: sort by country and year, then look at last year's value
# shift(1) = take the value from the row above, within the same country
df = df.sort_values(["geo", "year"])
df["ev_prev"] = df.groupby("geo")["ev_stock"].shift(1)
df["chargers_prev"] = df.groupby("geo")["charging_points"].shift(1)

df["ev_growth_pct"] = (df["ev_stock"] / df["ev_prev"] - 1) * 100
df["charger_growth_pct"] = (df["charging_points"] / df["chargers_prev"] - 1) * 100

# a "b" flag means the counting method changed, so growth there isn't valid
df.loc[df["flag_ev"] == "b", "ev_growth_pct"] = None
df.loc[df["flag_points"] == "b", "charger_growth_pct"] = None

print("Hungary growth:")
print(df[df["geo"] == "Hungary"][["year", "ev_growth_pct", "charger_growth_pct"]])
print("France and Luxembourg 2025:")
print(df[(df["year"] == 2025) & ((df["geo"] == "France") | (df["geo"] == "Luxembourg"))][["geo", "ev_growth_pct", "charger_growth_pct"]])

# growth gap: positive means EVs are growing faster than chargers
df["growth_gap_pp"] = df["ev_growth_pct"] - df["charger_growth_pct"]

gap2025 = df[df["year"] == 2025].dropna(subset=["growth_gap_pp"]).sort_values("growth_gap_pp")
print("countries with a growth gap in 2025:", len(gap2025))
print("chargers keeping up best:")
print(gap2025[["geo", "ev_growth_pct", "charger_growth_pct", "growth_gap_pp"]].head(5))
print("EVs outrunning chargers most:")
print(gap2025[["geo", "ev_growth_pct", "charger_growth_pct", "growth_gap_pp"]].tail(5))

# mark growth numbers that rest on an estimated ("i") value
df["flag_points_prev"] = df.groupby("geo")["flag_points"].shift(1)
df["flag_ev_prev"] = df.groupby("geo")["flag_ev"].shift(1)

df["growth_uses_estimate"] = (
    (df["flag_points"] == "i") | (df["flag_ev"] == "i")
    | (df["flag_points_prev"] == "i") | (df["flag_ev_prev"] == "i")
)

check = df[(df["year"] == 2025) & df["growth_gap_pp"].notna()]
print("2025 growth numbers that use an estimate:")
print(check["growth_uses_estimate"].value_counts())
print(check[(check["geo"] == "Poland") | (check["geo"] == "Spain") | (check["geo"] == "Romania") | (check["geo"] == "Hungary")][["geo", "growth_gap_pp", "growth_uses_estimate"]])

# save the main table
df.to_csv("data/processed/mart_ev_readiness.csv", index=False)
print("final rows and columns:", df.shape)