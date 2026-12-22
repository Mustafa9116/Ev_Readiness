import pandas as pd
df = pd.read_csv("data/raw/ev_charging_stations_and_power_by_country.csv")
print(df.shape)
print(df.head())

print(df.columns.tolist())
print(df["tra_infr"].value_counts())
print(df["geo"].nunique())
print(df["TIME_PERIOD"].min(), df["TIME_PERIOD"].max())

print(df["unit"].value_counts())
hu = df[df["geo"] == "Hungary"]
print(hu[["tra_infr", "unit", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG"]])