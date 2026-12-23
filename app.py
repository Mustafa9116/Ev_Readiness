import math
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="EV Charging Readiness", layout="wide")

# ---------- load the data ----------
HERE = Path(__file__).resolve().parent
ROOT = HERE if (HERE / "data").exists() else HERE.parent
PROCESSED = ROOT / "data" / "processed"


@st.cache_data
def load_data():
    mart = pd.read_csv(PROCESSED / "mart_final.csv")
    tiers = pd.read_csv(PROCESSED / "tiers_2025.csv")
    audit = pd.read_csv(PROCESSED / "audit_charging_points.csv")
    return mart, tiers, audit


mart, tiers, audit = load_data()

# a row "includes an estimate" if any of its source numbers is flagged "i"
flag_cols = ["flag_points", "flag_ev", "flag_total", "flag_dc"]
mart["uses_estimate"] = (mart[flag_cols] == "i").any(axis=1)

# ---------- themes ----------
TIER_ORDER = ["Ready", "Catching up", "Early - chargers ahead", "Early - chargers behind"]

THEMES = {
    "Gold Night": {"bg": "#15120C", "panel": "#1F1B12", "line": "#3B3322", "text": "#F2ECDC",
                   "muted": "#A9A08A", "accent": "#D4AF37", "focus": "#FF7A59",
                   "tiers": ["#D4AF37", "#6FB5A3", "#8F8A78", "#B5651D"]},
    "Audi Red": {"bg": "#160E10", "panel": "#211418", "line": "#42262D", "text": "#F4ECEC",
                 "muted": "#B09CA0", "accent": "#D4163C", "focus": "#F2C14E",
                 "tiers": ["#D4163C", "#E3A5AE", "#8E7F83", "#F2C14E"]},
    "Deep Teal": {"bg": "#0B1A1E", "panel": "#122830", "line": "#244650", "text": "#E6F2F2",
                  "muted": "#8FB0B5", "accent": "#2EC4B6", "focus": "#FFB454",
                  "tiers": ["#2EC4B6", "#7FA8E8", "#7D9499", "#E07A5F"]},
    "Graphite Silver": {"bg": "#17181B", "panel": "#222428", "line": "#3A3D43", "text": "#ECEDEF",
                        "muted": "#9A9EA6", "accent": "#B8C0CC", "focus": "#FF8A3D",
                        "tiers": ["#B8C0CC", "#6C8EBF", "#7C828C", "#D9704A"]},
    "Emerald": {"bg": "#0C1812", "panel": "#13231A", "line": "#26412F", "text": "#E8F3EA",
                "muted": "#8DAA96", "accent": "#3DDC97", "focus": "#F7C948",
                "tiers": ["#3DDC97", "#6EC1E4", "#86A08E", "#E88D67"]},
    "Royal Violet": {"bg": "#14101F", "panel": "#1D1830", "line": "#3A3059", "text": "#EFEAF8",
                     "muted": "#A59BC4", "accent": "#9B7BFF", "focus": "#FFC857",
                     "tiers": ["#9B7BFF", "#5CC8C0", "#8E88A6", "#F28482"]},
}

PAGES = ["Overview", "Best-supplied markets", "Growth gap", "Readiness tiers",
         "Hungary spotlight", "Data quality", "Method"]

# ---------- sidebar ----------
with st.sidebar:
    st.markdown("### EV charging readiness")
    theme_name = st.selectbox("Theme", list(THEMES.keys()))
    page = st.radio("Go to", PAGES)
    st.markdown("---")
    years = sorted(mart.loc[mart["evs_per_charger"].notna(), "year"].unique())
    year = st.selectbox("Year", years, index=len(years) - 1)
    hide_est = st.checkbox("Hide values that include estimates")
    st.caption("Year and the estimates switch apply to Overview, Best-supplied markets and Growth gap.")

t = THEMES[theme_name]

# ---------- look and feel ----------
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;800&display=swap');
html, body, .stApp {{ font-family: 'Archivo', sans-serif; }}
.stApp {{ background: {t['bg']}; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ background: {t['panel']}; border-right: 1px solid {t['line']}; }}
.block-container {{ max-width: 1200px; padding-top: 2.5rem; }}
h1, h2, h3 {{ color: {t['text']}; letter-spacing: -0.01em; }}
.hero {{ background: {t['panel']}; border-left: 4px solid {t['accent']}; padding: 1.4rem 1.6rem; margin-bottom: 1rem; border-radius: 4px; }}
.hero-title {{ font-size: 2.1rem; font-weight: 800; line-height: 1.15; color: {t['text']}; }}
.hero-sub {{ color: {t['muted']}; margin-top: 0.6rem; font-size: 1.02rem; }}
.strip {{ display: flex; flex-wrap: wrap; border-top: 1px solid {t['line']}; border-bottom: 1px solid {t['line']}; margin: 1rem 0 1.5rem 0; }}
.stat {{ flex: 1; min-width: 150px; padding: 0.8rem 1rem; border-left: 1px solid {t['line']}; }}
.stat:first-child {{ border-left: none; padding-left: 0; }}
.stat-label {{ color: {t['muted']}; font-size: 0.85rem; }}
.stat-value {{ color: {t['text']}; font-size: 1.6rem; font-weight: 800; }}
.note {{ color: {t['muted']}; font-size: 0.95rem; }}
.stTabs [data-baseweb="tab-list"] {{ border-bottom: 1px solid {t['line']}; }}
.stTabs [aria-selected="true"] {{ color: {t['accent']}; }}
.stTabs [data-baseweb="tab-highlight"] {{ background-color: {t['accent']}; }}
</style>
""", unsafe_allow_html=True)


# ---------- small helpers ----------
def stat_strip(items):
    cells = ""
    for label, value in items:
        cells += f'<div class="stat"><div class="stat-label">{label}</div><div class="stat-value">{value}</div></div>'
    st.markdown(f'<div class="strip">{cells}</div>', unsafe_allow_html=True)


def page_heading(title, sub):
    st.markdown(f"## {title}")
    st.markdown(f'<div class="note">{sub}</div>', unsafe_allow_html=True)


def show(fig, height=420):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=t["text"], family="Archivo, sans-serif"),
        height=height, margin=dict(l=20, r=20, t=60, b=20),
        legend=dict(bgcolor="rgba(0,0,0,0)", title_text=""),
    )
    # automargin makes room for long labels, standoff keeps titles off the numbers
    fig.update_xaxes(gridcolor=t["line"], zerolinecolor=t["line"], automargin=True, title_standoff=15)
    fig.update_yaxes(gridcolor=t["line"], zerolinecolor=t["line"], automargin=True, title_standoff=15)
    st.plotly_chart(fig, theme=None)


def label_kind(row, flag_col):
    if row["geo"] == "Hungary":
        return "Hungary"
    if row[flag_col]:
        return "Includes estimates"
    return "Reported"


def kind_colors():
    return {"Hungary": t["focus"], "Includes estimates": t["muted"], "Reported": t["accent"]}


def tidy(df):
    out = df[["geo", "evs_per_charger", "ev_share_pct", "dc_share_pct", "uses_estimate"]].copy()
    out.columns = ["Country", "EVs per charger", "EV share (%)", "Fast charger share (%)", "Includes estimate"]
    for c in ["EVs per charger", "EV share (%)", "Fast charger share (%)"]:
        out[c] = out[c].round(1)
    return out


# the rows for the year picked in the sidebar
year_rows = mart[mart["year"] == year].dropna(subset=["evs_per_charger"]).copy()
if hide_est:
    year_rows = year_rows[~year_rows["uses_estimate"]]


# ---------- page: Overview ----------
def page_overview():
    n = len(year_rows)
    st.markdown(f"""
    <div class="hero">
      <div class="hero-title">Which European markets can take a full electric car?</div>
      <div class="hero-sub">{n} countries compared on how many electric cars share each public charging point, and how many cars on the road are electric. Year shown: {year}.</div>
    </div>""", unsafe_allow_html=True)

    median = year_rows["evs_per_charger"].median()
    hu = year_rows[year_rows["geo"] == "Hungary"]
    hu_text = f"{hu['evs_per_charger'].iloc[0]:.1f}" if len(hu) else "no data"
    n_est = int(year_rows["uses_estimate"].sum())
    stat_strip([
        ("Countries compared", n),
        ("Median EVs per charger", f"{median:.1f}"),
        ("Hungary, EVs per charger", hu_text),
        ("Countries with estimated values", f"{n_est} of {n}"),
    ])

    plot = year_rows.copy()
    plot["Group"] = plot["geo"].apply(lambda g: "Hungary" if g == "Hungary" else "Other countries")
    plot["Data"] = plot["uses_estimate"].apply(lambda e: "Includes estimates" if e else "Reported")
    labelled = ["Hungary", "Norway", "Netherlands", "Greece", "Cyprus", "Poland", "Ireland"]
    plot["label"] = plot["geo"].apply(lambda g: g if g in labelled else "")

    fig = px.scatter(
        plot, x="evs_per_charger", y="ev_share_pct", color="Group", symbol="Data", text="label",
        hover_name="geo", log_y=True,
        color_discrete_map={"Hungary": t["focus"], "Other countries": t["accent"]},
        symbol_map={"Reported": "circle", "Includes estimates": "diamond-open"},
        labels={"evs_per_charger": "Electric cars per public charging point",
                "ev_share_pct": "Electric cars as % of all cars (log scale)"},
        title="Chargers against adoption: the four groups behind the readiness tiers",
    )
    fig.update_traces(textposition="top center", marker=dict(size=11))
    low_y = math.log10(plot["ev_share_pct"].min()) - 0.25
    high_y = math.log10(plot["ev_share_pct"].max()) + 0.35
    fig.update_yaxes(range=[low_y, high_y],
                     tickvals=[0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50],
                     ticktext=["0.1", "0.2", "0.5", "1", "2", "5", "10", "20", "50"],
                     minor=dict(showgrid=False))
    fig.add_vline(x=median, line_dash="dot", line_color=t["muted"])
    fig.add_hline(y=1, line_dash="dot", line_color=t["muted"])
    fig.add_annotation(xref="paper", yref="paper", x=0.01, y=0.99, showarrow=False, xanchor="left", yanchor="top",
                       text="Ready", font=dict(color=t["muted"]))
    fig.add_annotation(xref="paper", yref="paper", x=0.99, y=0.99, showarrow=False, xanchor="right", yanchor="top",
                       text="Catching up", font=dict(color=t["muted"]))
    fig.add_annotation(xref="paper", yref="paper", x=0.01, y=0.01, showarrow=False, xanchor="left", yanchor="bottom",
                       text="Early, chargers ahead", font=dict(color=t["muted"]))
    fig.add_annotation(xref="paper", yref="paper", x=0.99, y=0.01, showarrow=False, xanchor="right", yanchor="bottom",
                       text="Early, chargers behind", font=dict(color=t["muted"]))
    show(fig, height=520)

    st.markdown(
        '<div class="note">How to read it: the dotted vertical line is the median country. '
        'Left of it, each charger is shared by fewer cars. The dotted horizontal line is 1% electric cars. '
        'Hollow diamonds are countries where Eurostat estimated at least one of the numbers. '
        'Public chargers only: home charging is not counted, which is why Norway looks crowded.</div>',
        unsafe_allow_html=True)


# ---------- page: Best-supplied markets ----------
def page_supply():
    page_heading("Best-supplied markets",
                 f"Fewer electric cars per public charging point is better supplied. Year: {year}.")
    data = year_rows.sort_values("evs_per_charger").copy()
    data["Data"] = data.apply(label_kind, axis=1, flag_col="uses_estimate")
    height = max(420, 24 * len(data))

    fig = px.bar(data, x="evs_per_charger", y="geo", orientation="h", color="Data",
                 color_discrete_map=kind_colors(),
                 labels={"evs_per_charger": "Electric cars per charging point", "geo": ""},
                 title="EVs per charger, best supplied at the top")
    fig.update_yaxes(autorange="reversed")
    show(fig, height=height)

    fig2 = px.bar(data, x="dc_share_pct", y="geo", orientation="h", color="Data",
                  color_discrete_map=kind_colors(),
                  labels={"dc_share_pct": "Fast (DC) chargers, % of all charging points", "geo": ""},
                  title="Network quality: share of fast chargers, same order")
    fig2.update_yaxes(autorange="reversed")
    show(fig2, height=height)

    st.markdown(
        '<div class="note">A good ratio is not the whole story. A country can have few cars per charger '
        'because it has very few electric cars (Greece), or mostly slow chargers (the Netherlands). '
        'Read this page together with the fast-charger share and the Overview chart.</div>',
        unsafe_allow_html=True)


# ---------- page: Growth gap ----------
def page_growth():
    page_heading("Growth gap",
                 f"Electric cars growing faster than charging points means the network is falling behind. Year: {year}.")
    rows = mart[mart["year"] == year].dropna(subset=["growth_gap_pp"]).copy()
    if hide_est:
        rows = rows[~rows["growth_uses_estimate"]]

    if len(rows) == 0:
        st.info("No growth figures for this year, because growth needs a previous year. Pick a later year in the sidebar.")
    else:
        rows["Data"] = rows.apply(label_kind, axis=1, flag_col="growth_uses_estimate")
        rows = rows.sort_values("growth_gap_pp", ascending=False)
        stat_strip([
            ("Countries with a growth figure", len(rows)),
            ("EVs outrunning chargers", int((rows["growth_gap_pp"] > 0).sum())),
            ("Chargers keeping up", int((rows["growth_gap_pp"] <= 0).sum())),
        ])
        fig = px.bar(rows, x="geo", y="growth_gap_pp", color="Data", color_discrete_map=kind_colors(),
                     labels={"growth_gap_pp": "EV growth minus charger growth (percentage points)", "geo": ""},
                     title="Above zero: electric cars growing faster than charging points")
        show(fig, height=460)

        low = min(rows["ev_growth_pct"].min(), rows["charger_growth_pct"].min())
        high = max(rows["ev_growth_pct"].max(), rows["charger_growth_pct"].max())
        fig2 = px.scatter(rows, x="charger_growth_pct", y="ev_growth_pct", color="Data", hover_name="geo",
                          color_discrete_map=kind_colors(),
                          labels={"charger_growth_pct": "Charging points growth (%)", "ev_growth_pct": "Electric car growth (%)"},
                          title="Countries above the line: EVs growing faster than chargers")
        fig2.update_traces(marker=dict(size=11))
        fig2.add_shape(type="line", x0=low, y0=low, x1=high, y1=high, line=dict(color=t["muted"], dash="dot"))
        show(fig2, height=460)

    # Hungary waterfall: how the ratio built up year by year
    hu = mart[(mart["geo"] == "Hungary")].dropna(subset=["evs_per_charger"]).sort_values("year")
    values = list(hu["evs_per_charger"])
    hu_years = list(hu["year"])
    x = [str(hu_years[0])]
    y = [values[0]]
    text = [f"{values[0]:.1f}"]
    measure = ["absolute"]
    for i in range(1, len(values)):
        step = values[i] - values[i - 1]
        x.append(f"{hu_years[i]} change")
        y.append(step)
        text.append(f"{step:+.1f}")
        measure.append("relative")
    x.append(f"{hu_years[-1]} total")
    y.append(0)
    text.append(f"{values[-1]:.1f}")
    measure.append("total")

    wf = go.Figure(go.Waterfall(
        x=x, y=y, measure=measure, text=text, textposition="outside",
        increasing=dict(marker=dict(color=t["focus"])),
        decreasing=dict(marker=dict(color=t["accent"])),
        totals=dict(marker=dict(color=t["accent"])),
        connector=dict(line=dict(color=t["muted"], dash="dot")),
    ))
    wf.update_layout(title=f"Hungary: how EVs per charger built up from {hu_years[0]} to {hu_years[-1]}",
                     yaxis_title="Electric cars per charging point", showlegend=False)
    show(wf, height=460)


# ---------- page: Readiness tiers ----------
TIER_TEXT = {
    "Ready": "Fewer electric cars per charger than the median, and at least 1% of cars are electric. The network looks able to take more full electric cars.",
    "Catching up": "More electric cars per charger than the median, and at least 1% of cars are electric. Charging points are under pressure, so plug-in hybrids may be the easier product for now.",
    "Early - chargers ahead": "Under 1% electric cars, but the network is better supplied than the median. Demand still has to arrive.",
    "Early - chargers behind": "Under 1% electric cars and a crowded network. Both demand and charging points are still developing.",
}


def page_tiers():
    page_heading("Readiness tiers", "2025 only. Every country sits in exactly one group.")
    median = tiers["evs_per_charger"].median()
    st.markdown(
        f'<div class="note">The rule: a country is crowded if it has more electric cars per charger than the median '
        f'of {median:.1f}, and early if under 1% of its cars are electric.</div>', unsafe_allow_html=True)

    counts = tiers["tier"].value_counts()
    stat_strip([(name, int(counts.get(name, 0))) for name in TIER_ORDER])

    tabs = st.tabs(TIER_ORDER)
    for i, name in enumerate(TIER_ORDER):
        with tabs[i]:
            st.write(TIER_TEXT[name])
            group = tiers[tiers["tier"] == name].sort_values("evs_per_charger")
            st.markdown("**Top 5, best supplied first**")
            st.dataframe(tidy(group.head(5)), hide_index=True)
            if len(group) > 5:
                with st.expander(f"All {len(group)} countries in this group"):
                    st.dataframe(tidy(group), hide_index=True)

    st.markdown("#### How sensitive are the groups to the 1% line?")
    rows = []
    for cutoff in [0.5, 1, 2]:
        n_early = int((tiers["ev_share_pct"] < cutoff).sum())
        rows.append({"Cut-off for early (% electric cars)": cutoff, "Countries counted as early": n_early})
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.markdown(
        '<div class="note">Moving the cut-off changes who counts as early, so treat the labels as a guide. '
        'Countries close to a line, including Hungary, are better described in words than by their label.</div>',
        unsafe_allow_html=True)


# ---------- page: Hungary spotlight ----------
def page_hungary():
    page_heading("Hungary spotlight", "Everything about Hungary in one place.")
    hu = mart[mart["geo"] == "Hungary"].sort_values("year")
    last = hu.iloc[-1]
    hu_tier = tiers[tiers["geo"] == "Hungary"]
    median = tiers["evs_per_charger"].median()
    rank = int((tiers["evs_per_charger"] < last["evs_per_charger"]).sum()) + 1
    tier_name = hu_tier["tier"].iloc[0] if len(hu_tier) else "n/a"

    stat_strip([
        ("Readiness group", tier_name),
        ("Supply rank (1 = best)", f"{rank} of {len(tiers)}"),
        ("EVs per charger", f"{last['evs_per_charger']:.1f}"),
        ("Electric cars, % of fleet", f"{last['ev_share_pct']:.1f}%"),
        ("Fast chargers, % of points", f"{last['dc_share_pct']:.0f}%"),
    ])

    # index both series to the first year = 100
    base_ev = hu["ev_stock"].iloc[0]
    base_ch = hu["charging_points"].iloc[0]
    idx = pd.DataFrame({"year": hu["year"],
                        "Electric cars": hu["ev_stock"] / base_ev * 100,
                        "Charging points": hu["charging_points"] / base_ch * 100})
    idx = idx.melt(id_vars="year", var_name="Series", value_name="Index")
    fig = px.line(idx, x="year", y="Index", color="Series", markers=True,
                  color_discrete_map={"Electric cars": t["focus"], "Charging points": t["accent"]},
                  labels={"Index": f"Index ({int(hu['year'].iloc[0])} = 100)", "year": ""},
                  title="Electric cars have grown faster than charging points")
    show(fig, height=420)

    fig2 = px.line(hu, x="year", y="evs_per_charger", markers=True,
                   labels={"evs_per_charger": "Electric cars per charging point", "year": ""},
                   title="EVs per charger, every year")
    fig2.update_traces(line_color=t["focus"])
    show(fig2, height=360)

    neighbours = ["Hungary", "Austria", "Slovakia", "Slovenia", "Czechia", "Romania", "Croatia"]
    near = tiers[tiers["geo"].isin(neighbours)].copy()
    near["Group"] = near["geo"].apply(lambda g: "Hungary" if g == "Hungary" else "Neighbours")
    col1, col2 = st.columns(2)
    with col1:
        fig3 = px.bar(near.sort_values("evs_per_charger"), x="geo", y="evs_per_charger", color="Group",
                      color_discrete_map={"Hungary": t["focus"], "Neighbours": t["accent"]},
                      labels={"evs_per_charger": "EVs per charger", "geo": ""}, title="EVs per charger, 2025")
        show(fig3, height=360)
    with col2:
        fig4 = px.bar(near.sort_values("ev_share_pct"), x="geo", y="ev_share_pct", color="Group",
                      color_discrete_map={"Hungary": t["focus"], "Neighbours": t["accent"]},
                      labels={"ev_share_pct": "Electric cars, % of fleet", "geo": ""}, title="Electric share of cars, 2025")
        show(fig4, height=360)

    ev_g = last["ev_growth_pct"]
    ch_g = last["charger_growth_pct"]
    st.markdown("#### What the data says")
    st.write(
        f"In {int(last['year'])}, Hungary has {last['evs_per_charger']:.1f} electric cars for every public charging point, "
        f"against a median of {median:.1f} across {len(tiers)} countries. Electric cars are {last['ev_share_pct']:.1f}% of its fleet. "
        f"That year the number of electric cars grew {ev_g:.0f}% while charging points grew {ch_g:.0f}%.")
    if last["ev_share_pct"] < 2:
        st.write("Hungary sits close to a group boundary: a 2% cut-off for early markets would move it into an early group.")
    if len(hu_tier) and hu_tier["uses_estimate"].iloc[0]:
        st.write("Some of Hungary's numbers are Eurostat estimates.")
    else:
        st.write("None of Hungary's numbers are Eurostat estimates.")
    st.markdown(
        '<div class="note">Public chargers only. Home charging is not counted, so crowding is overstated where most people charge at home. '
        'This describes the charging market, not what any carmaker should sell.</div>', unsafe_allow_html=True)


# ---------- page: Data quality ----------
def page_quality():
    page_heading("Data quality", "What is missing, estimated or broken, shown instead of hidden.")
    stat_strip([
        ("Countries with charger data", len(audit)),
        ("Countries with estimated values", int((audit["n_imputed"] > 0).sum())),
        ("Series breaks", int(audit["n_break"].sum())),
        ("Countries that stop before 2025", int((audit["last_year"] < 2025).sum())),
    ])

    cov = mart[["geo", "year", "flag_points"]].copy()
    cov["code"] = 1
    cov.loc[cov["flag_points"] == "i", "code"] = 2
    grid = cov.pivot(index="geo", columns="year", values="code").fillna(0)
    fig = px.imshow(grid, aspect="auto", zmin=0, zmax=2,
                    color_continuous_scale=[[0, t["line"]], [0.5, t["accent"]], [1, t["muted"]]],
                    labels={"x": "", "y": ""}, title="Charging point data by country and year")
    fig.update_layout(coloraxis_showscale=False)
    fig.update_xaxes(side="top", dtick=1)
    fig.update_yaxes(dtick=1)
    show(fig, height=max(500, 20 * len(grid)))
    st.markdown(
        '<div class="note">Coloured = reported by the country. Grey = estimated by Eurostat. Dark = no data for that year.</div>',
        unsafe_allow_html=True)

    problems = audit[(audit["n_imputed"] > 0) | (audit["n_break"] > 0) | (audit["gap_years"] > 0) | (audit["last_year"] < 2025)]
    st.markdown("#### Countries with something to know")
    st.dataframe(problems, hide_index=True)
    with st.expander("All countries"):
        st.dataframe(audit, hide_index=True)

    st.markdown("#### Caveats")
    st.markdown("""
- Public chargers only. Home charging is not counted, so crowding is overstated where most people charge at home.
- Electric cars here means battery-electric cars. Plug-in hybrids are counted separately by Eurostat and are not included.
- Fleet counts show cars on the road, not what is being sold today.
- Coverage grows from 9 countries in 2019 to 32 in 2025, so totals across countries are not compared over time.
- Germany stops after 2024, so it is missing from 2025 rankings.
- Charging points of different speeds count the same. Fast-charger share is shown to compensate.
- The group labels depend on two cut-offs. They are a guide, not a measurement.
- This is market data with no brand in it. It does not say what any carmaker should sell.
""")


# ---------- page: Method ----------
def page_method():
    page_heading("Method", "Where the numbers come from and how they were built.")
    st.markdown("""
**Question.** Which European markets have the public charging network to take full electric cars, and where do plug-in hybrids look like the easier product?

**Data (Eurostat, public).**
- Public charging points and installed power: `road_if_rchev`
- Charging speed, AC and DC: `road_if_rchevpow`
- Passenger car fleet by fuel type: `road_eqs_carpda`

**Cleaning.** Empty columns dropped. Hidden non-breaking spaces removed from country and fuel labels. Only the all-owners rows kept, so no car is counted twice. Eurostat flags are kept and shown: `i` estimated, `b` break in the series.

**Join.** Charging points, fast chargers, electric cars and total cars are joined on country and year. Each source is reduced to one row per country and year first, and the joined row count was checked against the charger table. Missing values stay empty.

**Measures.**
- EVs per charger = electric cars divided by public charging points
- EV share = electric cars as a percentage of all cars
- Fast-charger share = DC charging points as a percentage of all charging points
- Growth gap = growth in electric cars minus growth in charging points, in percentage points. Left empty where the series has a break.

**Groups.** Crowded means more EVs per charger than the median country. Early means under 1% electric cars. Together they give four groups. A sensitivity check on the Readiness tiers page shows how the groups move with the 1% line.

**Checks.** No duplicate country-years, no fast-charger count above the total, no EV count above the fleet, Hungary matches the raw file, and the charger counts agree with a second Eurostat table on every row. SQL was used for the rankings and the top five per group.

**Limits.** See the caveats on the Data quality page.
""")


# ---------- show the chosen page ----------
if page == "Overview":
    page_overview()
elif page == "Best-supplied markets":
    page_supply()
elif page == "Growth gap":
    page_growth()
elif page == "Readiness tiers":
    page_tiers()
elif page == "Hungary spotlight":
    page_hungary()
elif page == "Data quality":
    page_quality()
else:
    page_method()