import pandas as pd

mart = pd.read_csv("data/processed/mart_final.csv")
tiers = pd.read_csv("data/processed/tiers_2025.csv")
raw_chargers = pd.read_csv("data/raw/ev_charging_stations_and_power_by_country.csv")
raw_speed = pd.read_csv("data/raw/ev_charging_speed_ac_dc_by_country.csv")

# check 1: no country-year appears twice
print("check 1 - duplicate rows (want 0):", mart.duplicated(["geo", "year"]).sum())

# check 2: fast chargers can't be more than all chargers
print("check 2 - DC more than total (want 0):", len(mart[mart["dc_points"] > mart["charging_points"]]))

# check 3: EVs can't be more than all cars
print("check 3 - EVs more than total cars (want 0):", len(mart[mart["ev_stock"] > mart["total_cars"]]))

# check 4: Hungary 2025 charging points should match the raw file
raw_hu = raw_chargers[(raw_chargers["geo"] == "Hungary") & (raw_chargers["tra_infr"] == "Recharging point") & (raw_chargers["unit"] == "Number") & (raw_chargers["TIME_PERIOD"] == 2025)]
mart_hu = mart[(mart["geo"] == "Hungary") & (mart["year"] == 2025)]
print("check 4 - raw:", raw_hu["OBS_VALUE"].iloc[0], "| mart:", mart_hu["charging_points"].iloc[0])

# check 5: the speed file's Total should equal my charging points
speed_total = raw_speed[(raw_speed["power"].str.strip() == "Total") & (raw_speed["unit"] == "Number")]
speed_total = speed_total[["geo", "TIME_PERIOD", "OBS_VALUE"]]
speed_total = speed_total.rename(columns={"TIME_PERIOD": "year", "OBS_VALUE": "speed_total"})
both = mart.merge(speed_total, on=["geo", "year"], how="inner")
different = both[both["charging_points"] != both["speed_total"]]
print("check 5 - rows compared:", len(both), "| rows that differ (want 0):", len(different))

# check 6: every country in the tiers file has a tier, once
print("check 6 - countries with a tier:", tiers["tier"].notna().sum(), "of", len(tiers))
print("check 6 - countries listed twice (want 0):", tiers.duplicated("geo").sum())