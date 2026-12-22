import pandas as pd

# read the speed file
df = pd.read_csv("data/raw/ev_charging_speed_ac_dc_by_country.csv")
print("rows and columns:", df.shape)

# look at every charger-speed label, with hidden characters showing
print("power labels:")
for label in df["power"].unique():
    print(repr(label))

# look at Hungary 2025
hu = df[(df["geo"] == "Hungary") & (df["TIME_PERIOD"] == 2025)]
print(hu[["power", "unit", "OBS_VALUE", "OBS_FLAG"]])

# remove hidden spaces
df["power"] = df["power"].str.strip()
df["geo"] = df["geo"].str.strip()

# keep only the DC counts
dc = df[(df["power"] == "Direct current") & (df["unit"] == "Number")]
dc = dc[["geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG"]]
dc = dc.rename(columns={"TIME_PERIOD": "year", "OBS_VALUE": "dc_points", "OBS_FLAG": "flag_dc"})

print("dc rows and columns:", dc.shape)
print(dc[dc["geo"] == "Hungary"])

# save it
dc.to_csv("data/processed/dc_clean.csv", index=False)
print("saved")