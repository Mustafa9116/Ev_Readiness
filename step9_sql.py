import sqlite3
import pandas as pd

# read the tiers table and put it into a small database
tiers = pd.read_csv("data/processed/tiers_2025.csv")
con = sqlite3.connect(":memory:")
tiers.to_sql("tiers", con, index=False)

# query 1: all countries, best supplied first
q1 = """
SELECT geo, tier, evs_per_charger, ev_share_pct
FROM tiers
ORDER BY evs_per_charger
"""
print("query 1 - best supplied first:")
print(pd.read_sql_query(q1, con).head(10))

# query 2: one summary line per tier
q2 = """
SELECT tier,
       COUNT(*) AS n_countries,
       ROUND(AVG(evs_per_charger), 1) AS avg_evs_per_charger,
       ROUND(AVG(ev_share_pct), 1) AS avg_ev_share
FROM tiers
GROUP BY tier
ORDER BY avg_evs_per_charger
"""
print("query 2 - summary per tier:")
print(pd.read_sql_query(q2, con))

# query 3: top 5 in each tier (best supplied first)
q3 = """
SELECT geo, tier, evs_per_charger, rank_in_tier
FROM (
    SELECT geo, tier, evs_per_charger,
           ROW_NUMBER() OVER (PARTITION BY tier ORDER BY evs_per_charger) AS rank_in_tier
    FROM tiers
)
WHERE rank_in_tier <= 5
ORDER BY tier, rank_in_tier
"""
print("query 3 - top 5 per tier:")
print(pd.read_sql_query(q3, con))

# query 4: where does Hungary rank? (1 = best supplied)
q4 = """
SELECT COUNT(*) + 1 AS hungary_rank
FROM tiers
WHERE evs_per_charger < (SELECT evs_per_charger FROM tiers WHERE geo = 'Hungary')
"""
print("query 4 - Hungary's rank:")
print(pd.read_sql_query(q4, con))

con.close()