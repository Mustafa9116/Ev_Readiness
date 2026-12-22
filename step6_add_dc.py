import pandas as pd

# read the main table and the DC table
df = pd.read_csv("data/processed/mart_ev_readiness.csv")
dc = pd.read_csv("data/processed/dc_clean.csv")

# keep every row of the main table, add DC where country and year match
df = df.merge(dc, on=["geo", "year"], how="left")
df["dc_share_pct"] = df["dc_points"] / df["charging_points"] * 100

print("rows and columns:", df.shape)
print("rows with no DC number:")
print(df[df["dc_points"].isna()][["geo", "year", "charging_points"]])

# check: DC can never be more than all chargers
print("impossible rows:", len(df[df["dc_points"] > df["charging_points"]]))

print(df[df["geo"] == "Hungary"][["year", "dc_share_pct"]])

df.to_csv("data/processed/mart_final.csv", index=False)
print("saved")