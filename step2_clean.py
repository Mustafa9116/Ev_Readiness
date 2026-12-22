import os
import pandas as pd

# read the raw charging file
df = pd.read_csv("data/raw/ev_charging_stations_and_power_by_country.csv")

# CONF_STATUS: check it is empty before dropping it
print("empty CONF_STATUS cells:", df["CONF_STATUS"].isna().sum())

# drop that column, give the others shorter names, tidy the country names
df = df.drop(columns=["CONF_STATUS"])
df = df.rename(columns={"TIME_PERIOD": "year", "OBS_VALUE": "value", "OBS_FLAG": "flag"})
df["geo"] = df["geo"].str.strip()

# keep only charging point counts (not kilowatts, not stations)
points = df[(df["tra_infr"] == "Recharging point") & (df["unit"] == "Number")]
print("rows and columns:", points.shape)
print("countries with data per year:")
print(points.groupby("year").size())

# look at the flags
print("flag counts:")
print(points["flag"].value_counts(dropna=False))
flagged = points.dropna(subset=["flag"])
print(flagged[["geo", "year", "value", "flag"]])
print("empty values:", points["value"].isna().sum())

# audit table: one row per country
rows = []
for country in points["geo"].unique():
    c = points[points["geo"] == country]
    first_year = c["year"].min()
    last_year = c["year"].max()
    n_years = len(c)
    n_imputed = len(c[c["flag"] == "i"])
    n_break = len(c[c["flag"] == "b"])
    gap_years = (last_year - first_year + 1) - n_years
    rows.append([country, first_year, last_year, n_years, n_imputed, n_break, gap_years])

audit = pd.DataFrame(rows, columns=["geo", "first_year", "last_year", "n_years", "n_imputed", "n_break", "gap_years"])
print(audit)

# make the output folder if it isn't there, then save
os.makedirs("data/processed", exist_ok=True)
points[["geo", "year", "value", "flag"]].to_csv("data/processed/charging_points_clean.csv", index=False)
audit.to_csv("data/processed/audit_charging_points.csv", index=False)
print("audit rows and columns:", audit.shape)