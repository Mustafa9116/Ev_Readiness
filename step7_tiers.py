import pandas as pd

df = pd.read_csv("data/processed/mart_final.csv")

# only 2025, and only countries with a result
y = df[df["year"] == 2025].dropna(subset=["evs_per_charger"]).copy()

# the two cut-offs
median = y["evs_per_charger"].median()
early_cutoff = 1   # EV share (%) below this counts as "Early"
print("median EVs per charger:", median)

# everyone starts as "Catching up", later lines overwrite earlier ones
y["tier"] = "Catching up"
y.loc[y["evs_per_charger"] <= median, "tier"] = "Ready"
y.loc[(y["ev_share_pct"] < early_cutoff) & (y["evs_per_charger"] <= median), "tier"] = "Early - chargers ahead"
y.loc[(y["ev_share_pct"] < early_cutoff) & (y["evs_per_charger"] > median), "tier"] = "Early - chargers behind"

# warning: is any number behind this row an estimate?
y["uses_estimate"] = (
    (y["flag_points"] == "i") | (y["flag_ev"] == "i")
    | (y["flag_total"] == "i") | (y["flag_dc"] == "i")
)

print(y["tier"].value_counts())
print(y[["geo", "tier", "evs_per_charger", "ev_share_pct", "dc_share_pct", "uses_estimate"]].sort_values(["tier", "evs_per_charger"]).to_string(index=False))

# test the cut-off: how many countries are "Early" if I change it?
for cutoff in [0.5, 1, 2]:
    n_early = len(y[y["ev_share_pct"] < cutoff])
    print("EV share cut-off", cutoff, "->", n_early, "countries are Early")

y.to_csv("data/processed/tiers_2025.csv", index=False)
print("saved")