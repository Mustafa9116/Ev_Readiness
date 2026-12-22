import os
import pandas as pd

# read the raw fleet file
df = pd.read_csv("data/raw/car_fleet_by_fuel_type_and_country.csv")
print("rows and columns:", df.shape)
print("owner types:")
print(df["leg_form"].value_counts())

# fuel labels BEFORE cleaning (repr shows hidden characters like \xa0)
print("fuel labels before cleaning:")
for label in df["mot_nrg"].unique():
    print(repr(label))

# remove hidden spaces from the labels and country names
df["mot_nrg"] = df["mot_nrg"].str.strip()
df["geo"] = df["geo"].str.strip()

print("fuel labels after cleaning:")
for label in df["mot_nrg"].unique():
    print(repr(label))

# keep only the all-owners rows, so cars aren't counted twice
df = df[df["leg_form"] == "Total"]
print("rows after keeping Total owners:", df.shape)

# shorter column names
df = df.rename(columns={"TIME_PERIOD": "year", "OBS_VALUE": "value", "OBS_FLAG": "flag"})

# split into the three slices I need
ev = df[df["mot_nrg"] == "Electricity"]
total = df[df["mot_nrg"] == "Total"]
phev = df[df["mot_nrg"].str.startswith("Plug-in")]
print("ev, total, phev sizes:", ev.shape, total.shape, phev.shape)

# check Hungary: electric cars and total cars
hu = df[(df["geo"] == "Hungary") & ((df["mot_nrg"] == "Electricity") | (df["mot_nrg"] == "Total"))]
print(hu[["mot_nrg", "year", "value", "flag"]].sort_values(["mot_nrg", "year"]))

# audit the electric slice
print("EV flag counts:")
print(ev["flag"].value_counts(dropna=False))
print("countries in ev and total:", ev["geo"].nunique(), total["geo"].nunique())

print("countries in total but never in ev:")
for country in total["geo"].unique():
    if country not in ev["geo"].unique():
        print(country)

print("countries with EV data per year:")
print(ev.groupby("year").size())

# series breaks
print("EV rows flagged as a break:")
print(ev[ev["flag"] == "b"][["geo", "year", "value"]])

# who had EV data in 2024 but not in 2025
ev_2024 = ev[ev["year"] == 2024]["geo"].unique()
ev_2025 = ev[ev["year"] == 2025]["geo"].unique()
print("in 2024 but not 2025:")
for country in ev_2024:
    if country not in ev_2025:
        print(country)

# save the clean tables
os.makedirs("data/processed", exist_ok=True)
ev[["geo", "year", "value", "flag"]].to_csv("data/processed/ev_clean.csv", index=False)
total[["geo", "year", "value", "flag"]].to_csv("data/processed/total_cars_clean.csv", index=False)
print("saved")