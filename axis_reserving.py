import streamlit as st
import pandas as pd
import numpy as np

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AXIS Loss Reserving Calculator",
    page_icon="📊",
    layout="wide",
)

# ─────────────────────────────────────────────
#  STYLING
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}
h1, h2, h3 {
    font-family: 'IBM Plex Mono', monospace;
}
.stApp {
    background-color: #0f1117;
    color: #e8e8e8;
}
.block-container {
    padding-top: 2rem;
    max-width: 1400px;
}
.metric-card {
    background: #1a1d27;
    border: 1px solid #2e3244;
    border-radius: 8px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 0.5rem;
}
.metric-label {
    font-size: 0.72rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #7a8099;
    margin-bottom: 0.3rem;
}
.metric-value {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.6rem;
    font-weight: 600;
    color: #f0c040;
}
.metric-value.blue { color: #5eb5f5; }
.metric-value.green { color: #4edb9e; }
.metric-value.red { color: #f56565; }
.scenario-badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
.badge-pessimistic { background:#4a1a1a; color:#f56565; }
.badge-baseline    { background:#1a3a4a; color:#5eb5f5; }
.badge-optimistic  { background:#1a3a2a; color:#4edb9e; }
.section-header {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.8rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #7a8099;
    border-bottom: 1px solid #2e3244;
    padding-bottom: 0.5rem;
    margin-bottom: 1rem;
    margin-top: 1.5rem;
}
div[data-testid="stSidebar"] {
    background-color: #141720;
    border-right: 1px solid #2e3244;
}
div[data-testid="stSidebar"] .stSelectbox label,
div[data-testid="stSidebar"] .stRadio label {
    color: #c0c4d8 !important;
    font-size: 0.82rem;
    letter-spacing: 0.05em;
}
.stDataFrame { font-family: 'IBM Plex Mono', monospace; font-size: 0.82rem; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  DATA
# ─────────────────────────────────────────────
ACCIDENT_YEARS = list(range(2008, 2018))
EARNED_PREMIUM = {
    2008: 2_687_181.31,
    2009: 2_791_763.98,
    2010: 2_947_409.99,
    2011: 3_314_960.67,
    2012: 3_415_462.79,
    2013: 3_707_064.54,
    2014: 3_870_999.07,
    2015: 3_686_417.24,
    2016: 3_705_624.95,
    2017: 3_933_367.69,
}
REPORTED_LOSSES = {
    2008: 1_780_398.99,
    2009: 1_557_207.78,
    2010: 1_590_022.32,
    2011: 2_539_689.27,
    2012: 1_817_926.71,
    2013: 1_771_596.90,
    2014: 1_890_415.80,
    2015: 1_696_685.30,
    2016: 1_631_186.05,
    2017: 1_379_538.85,
}
PAID_LOSSES = {
    2008: 1_649_054.19,
    2009: 1_431_296.81,
    2010: 1_465_883.41,
    2011: 2_362_762.38,
    2012: 1_586_474.77,
    2013: 1_566_716.77,
    2014: 1_579_053.47,
    2015: 1_292_853.34,
    2016: 1_102_677.30,
    2017:   657_586.33,
}

# Full triangles (row=AY index 0=2008, col=dev period index 0=12mo)
PAID_TRIANGLE = [
    [323050.54, 773460.88, 1016807.83, 1219382.35, 1352661.01, 1434816.06, 1504233.10, 1570010.76, 1614778.90, 1649054.19],
    [271246.34, 756225.20,  909234.23, 1034200.55, 1130172.80, 1225002.43, 1298639.54, 1404671.66, 1431296.81, None],
    [300292.71, 703476.26,  941891.27, 1102934.84, 1238343.28, 1341220.15, 1420466.66, 1465883.41, None,       None],
    [509075.94, 1160412.70, 1587467.42, 1871140.73, 2042970.82, 2253247.75, 2362762.38, None,       None,       None],
    [322837.40,  808655.74, 1106347.71, 1341174.17, 1485983.95, 1586474.77, None,       None,       None,       None],
    [318006.08,  894751.84, 1235374.90, 1423003.47, 1566716.77, None,       None,       None,       None,       None],
    [387196.49, 1016313.45, 1394974.21, 1579053.47, None,       None,       None,       None,       None,       None],
    [343062.83,  911526.06, 1292853.34, None,       None,       None,       None,       None,       None,       None],
    [428153.01, 1102677.30, None,       None,       None,       None,       None,       None,       None,       None],
    [657586.33, None,       None,       None,       None,       None,       None,       None,       None,       None],
]

REPORTED_TRIANGLE = [
    [889815.49, 1203102.49, 1393716.81, 1510831.95, 1553817.25, 1629741.18, 1688559.66, 1712401.11, 1760351.98, 1780398.99],
    [577419.02, 1000430.71, 1178197.64, 1277443.90, 1395226.60, 1424466.00, 1479217.87, 1542443.08, 1557207.78, None],
    [744518.76, 1125315.89, 1319472.01, 1420390.76, 1460306.34, 1501854.08, 1553581.44, 1590022.32, None,       None],
    [1513333.35, 2007405.77, 2224931.26, 2340122.94, 2421799.49, 2479163.87, 2539689.27, None,       None,       None],
    [909916.25, 1402171.29, 1559389.86, 1699959.97, 1771478.32, 1817926.71, None,       None,       None,       None],
    [845318.14, 1356933.89, 1560856.40, 1687194.67, 1771596.90, None,       None,       None,       None,       None],
    [877907.53, 1487914.67, 1758255.54, 1890415.80, None,       None,       None,       None,       None,       None],
    [851210.87, 1411099.77, 1696685.30, None,       None,       None,       None,       None,       None,       None],
    [971452.88, 1631186.05, None,       None,       None,       None,       None,       None,       None,       None],
    [1379538.85, None,      None,       None,       None,       None,       None,       None,       None,       None],
]

# AXIS reference ultimates and IBNR
AXIS_ULTIMATES = {
    2008: 1_847_337.02, 2009: 1_652_424.30, 2010: 1_748_063.95,
    2011: 2_778_011.68, 2012: 2_142_173.08, 2013: 2_180_050.12,
    2014: 2_450_788.25, 2015: 2_388_699.13, 2016: 2_572_603.82,
    2017: 3_337_213.23,
}
AXIS_IBNR = {ay: AXIS_ULTIMATES[ay] - REPORTED_LOSSES[ay] for ay in ACCIDENT_YEARS}

# ─────────────────────────────────────────────
#  LOSS DEVELOPMENT FUNCTIONS
# ─────────────────────────────────────────────
def compute_ata_factors(triangle, method):
    """Compute age-to-age factors from a triangle."""
    n = len(triangle)
    ncols = len(triangle[0])
    factors = []
    for col in range(ncols - 1):
        pairs = [(triangle[i][col], triangle[i][col+1])
                 for i in range(n)
                 if triangle[i][col] is not None and triangle[i][col+1] is not None]
        if not pairs:
            break
        older = [p[0] for p in pairs]
        newer = [p[1] for p in pairs]
        if method == "Volume Weighted":
            f = sum(newer) / sum(older)
        elif method == "Arithmetic":
            ratios = [n/o for o, n in zip(older, newer)]
            f = sum(ratios) / len(ratios)
        else:  # Geometric
            ratios = [n/o for o, n in zip(older, newer)]
            f = float(np.prod(ratios) ** (1 / len(ratios)))
        factors.append(f)
    return factors


def cdfs_to_ultimate(ata_factors, tail):
    """CDF from each age to ultimate (includes tail)."""
    # CDFs: position i = CDF from dev period i to ult
    # There are len(ata_factors) intermediate factors + tail
    all_factors = ata_factors + [tail]
    n = len(all_factors)
    cdfs = [1.0] * (n + 1)
    for i in range(n - 1, -1, -1):
        cdfs[i] = cdfs[i + 1] * all_factors[i]
    return cdfs  # cdfs[0] = 12mo CDF, cdfs[-1] = 1.0


def chain_ladder(triangle, accident_years, ata_factors, tail, use_paid=False):
    """Chain Ladder method."""
    losses_key = PAID_LOSSES if use_paid else REPORTED_LOSSES
    cdfs = cdfs_to_ultimate(ata_factors, tail)
    results = {}
    for i, ay in enumerate(accident_years):
        latest_dev = 9 - i  # dev period index (0-based) of latest diagonal
        current_loss = triangle[i][latest_dev]
        if current_loss is None:
            current_loss = 0
        cdf = cdfs[latest_dev + 1]  # CDF from *next* period to ult, times current
        # Actually: CDF from current age to ult
        cdf = cdfs[latest_dev]
        # Wait: latest_dev is the last *filled* column
        # For AY2008 (i=0): latest_dev=9, triangle[0][9] is filled -> age 120 months
        # CDF from age 120 = cdfs[9] which includes only tail
        # cdfs[9] = tail (since cdfs[9] = cdfs[10]*all_factors[9] and all_factors has 9 ATA + tail)
        # all_factors = ata_factors(len 9) + [tail] -> len 10
        # cdfs[9] = cdfs[10]*all_factors[9] = 1.0 * tail = tail
        # cdfs[0] = product of all 10 factors
        ultimate = current_loss * cdfs[latest_dev]
        results[ay] = {
            "reported_losses": REPORTED_LOSSES[ay],
            "paid_losses": PAID_LOSSES[ay],
            "current_losses": current_loss,
            "cdf": cdfs[latest_dev],
            "ultimate": ultimate,
            "ibnr": ultimate - REPORTED_LOSSES[ay],
        }
    return results


def elr_method(accident_years, elr_dict):
    """Expected Loss Ratio method."""
    results = {}
    for ay in accident_years:
        ep = EARNED_PREMIUM[ay]
        elr = elr_dict[ay]
        expected_ult = ep * elr
        ibnr = expected_ult - REPORTED_LOSSES[ay]
        results[ay] = {
            "reported_losses": REPORTED_LOSSES[ay],
            "paid_losses": PAID_LOSSES[ay],
            "elr": elr,
            "ultimate": expected_ult,
            "ibnr": ibnr,
        }
    return results


def bornhuetter_ferguson(triangle, accident_years, ata_factors, tail, elr_dict, use_paid=False):
    """Bornhuetter-Ferguson method."""
    cdfs = cdfs_to_ultimate(ata_factors, tail)
    results = {}
    for i, ay in enumerate(accident_years):
        latest_dev = 9 - i
        current_loss = triangle[i][latest_dev]
        if current_loss is None:
            current_loss = 0
        cdf = cdfs[latest_dev]
        ep = EARNED_PREMIUM[ay]
        elr = elr_dict[ay]
        expected_ult = ep * elr
        # % unreported = (1 - 1/CDF)
        pct_unreported = 1.0 - 1.0 / cdf
        ibnr = expected_ult * pct_unreported
        ultimate = REPORTED_LOSSES[ay] + ibnr
        results[ay] = {
            "reported_losses": REPORTED_LOSSES[ay],
            "paid_losses": PAID_LOSSES[ay],
            "cdf": cdf,
            "pct_unreported": pct_unreported,
            "elr": elr,
            "expected_ult": expected_ult,
            "ultimate": ultimate,
            "ibnr": ibnr,
        }
    return results


# ─────────────────────────────────────────────
#  SIDEBAR CONTROLS
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙ CONTROLS")
    st.markdown("---")

    st.markdown("**Reserving Method**")
    method = st.selectbox(
        "Select method",
        ["Chain Ladder", "Expected Loss Ratio (ELR)", "Bornhuetter-Ferguson (B-F)"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("**Loss Triangle**")
    triangle_type = st.radio(
        "Triangle type",
        ["Reported (Incurred)", "Paid"],
        label_visibility="collapsed",
    )

    if method in ["Chain Ladder", "Bornhuetter-Ferguson (B-F)"]:
        st.markdown("---")
        st.markdown("**ATA Factor Method**")
        avg_method = st.selectbox(
            "Averaging method",
            ["Volume Weighted", "Arithmetic", "Geometric"],
            label_visibility="collapsed",
        )
    else:
        avg_method = "Volume Weighted"

    st.markdown("---")
    st.markdown("**Tail Factor Scenario**")
    tail_scenario = st.radio(
        "Select scenario",
        ["Optimistic", "Baseline", "Pessimistic"],
        index=1,
        label_visibility="collapsed",
    )
    tail_values = {"Optimistic": 1.050, "Baseline": 1.075, "Pessimistic": 1.100}
    tail = tail_values[tail_scenario]

    scenario_colors = {
        "Optimistic": "badge-optimistic",
        "Baseline": "badge-baseline",
        "Pessimistic": "badge-pessimistic",
    }
    st.markdown(
        f'<span class="scenario-badge {scenario_colors[tail_scenario]}">{tail_scenario} · Tail = {tail:.3f}</span>',
        unsafe_allow_html=True,
    )

    if method in ["Expected Loss Ratio (ELR)", "Bornhuetter-Ferguson (B-F)"]:
        st.markdown("---")
        st.markdown("**Expected Loss Ratio**")
        elr_group = st.selectbox(
            "ELR assumption set",
            ["AXIS Baseline (65% / 75%)", "Conservative (70% / 80%)", "Optimistic (60% / 70%)", "Custom"],
        )
        if elr_group == "AXIS Baseline (65% / 75%)":
            elr_early, elr_late = 0.65, 0.75
        elif elr_group == "Conservative (70% / 80%)":
            elr_early, elr_late = 0.70, 0.80
        elif elr_group == "Optimistic (60% / 70%)":
            elr_early, elr_late = 0.60, 0.70
        else:
            col1, col2 = st.columns(2)
            with col1:
                elr_early = st.number_input("2008–2015", min_value=0.30, max_value=1.20, value=0.65, step=0.01, format="%.2f")
            with col2:
                elr_late = st.number_input("2016–2017", min_value=0.30, max_value=1.20, value=0.75, step=0.01, format="%.2f")

        elr_dict = {ay: elr_early if ay <= 2015 else elr_late for ay in ACCIDENT_YEARS}
        st.caption(f"ELR: {elr_early:.0%} (2008–2015) · {elr_late:.0%} (2016–2017)")
    else:
        elr_dict = {ay: 0.65 if ay <= 2015 else 0.75 for ay in ACCIDENT_YEARS}

    st.markdown("---")
    st.markdown("**Show AXIS Reference**")
    show_axis = st.checkbox("Compare with AXIS actuaries", value=True)

# ─────────────────────────────────────────────
#  COMPUTE
# ─────────────────────────────────────────────
triangle = PAID_TRIANGLE if triangle_type == "Paid" else REPORTED_TRIANGLE
ata_factors = compute_ata_factors(triangle, avg_method)

use_paid = triangle_type == "Paid"

if method == "Chain Ladder":
    results = chain_ladder(triangle, ACCIDENT_YEARS, ata_factors, tail, use_paid)
elif method == "Expected Loss Ratio (ELR)":
    results = elr_method(ACCIDENT_YEARS, elr_dict)
else:
    results = bornhuetter_ferguson(triangle, ACCIDENT_YEARS, ata_factors, tail, elr_dict, use_paid)

total_ult = sum(r["ultimate"] for r in results.values())
total_reported = sum(REPORTED_LOSSES[ay] for ay in ACCIDENT_YEARS)
total_ibnr = total_ult - total_reported
axis_total_ult = sum(AXIS_ULTIMATES.values())
axis_total_ibnr = sum(AXIS_IBNR.values())

# ─────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────
st.markdown("# AXIS Loss Reserving Calculator")
st.markdown(
    f"**Method:** {method} &nbsp;·&nbsp; **Triangle:** {triangle_type} &nbsp;·&nbsp; "
    f"**ATA Avg:** {avg_method} &nbsp;·&nbsp; **Tail:** {tail:.3f} ({tail_scenario})",
    unsafe_allow_html=False,
)
st.markdown("---")

# ─────────────────────────────────────────────
#  SUMMARY METRICS
# ─────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-label">Total Ultimate Losses</div>
        <div class="metric-value blue">${total_ult:,.0f}</div>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-label">Total IBNR</div>
        <div class="metric-value yellow">${total_ibnr:,.0f}</div>
    </div>""", unsafe_allow_html=True)
with col3:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-label">Total Reported Losses</div>
        <div class="metric-value">${total_reported:,.0f}</div>
    </div>""", unsafe_allow_html=True)
with col4:
    if show_axis:
        diff_ult = total_ult - axis_total_ult
        diff_pct = diff_ult / axis_total_ult * 100
        color_class = "red" if diff_ult > 0 else "green"
        sign = "+" if diff_ult > 0 else ""
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">vs AXIS Ultimate</div>
            <div class="metric-value {color_class}">{sign}${diff_ult:,.0f}</div>
            <div class="metric-label">{sign}{diff_pct:.1f}%</div>
        </div>""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  ATA FACTORS
# ─────────────────────────────────────────────
if method != "Expected Loss Ratio (ELR)":
    st.markdown('<div class="section-header">Age-to-Age Development Factors</div>', unsafe_allow_html=True)
    dev_periods = ["12→24", "24→36", "36→48", "48→60", "60→72", "72→84", "84→96", "96→108", "108→120", "120→Ult"]
    ata_display = [f"{f:.4f}" for f in ata_factors] + [f"{tail:.4f}"]
    cdfs = cdfs_to_ultimate(ata_factors, tail)
    cdf_display = [f"{cdfs[i]:.4f}" for i in range(len(ata_factors) + 1)]

    factor_df = pd.DataFrame({
        "Development Period": dev_periods[:len(ata_display)],
        "ATA Factor": ata_display,
        "CDF to Ultimate": cdf_display[:len(ata_display)],
    })
    st.dataframe(factor_df, use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────
#  RESULTS TABLE
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">Ultimate Losses & IBNR by Accident Year</div>', unsafe_allow_html=True)

rows = []
for ay in ACCIDENT_YEARS:
    r = results[ay]
    row = {
        "AY": ay,
        "Earned Premium": EARNED_PREMIUM[ay],
        "Reported Losses": r["reported_losses"],
        "Paid Losses": r["paid_losses"],
        "Ultimate Losses": r["ultimate"],
        "IBNR": r["ibnr"],
        "Ult Loss Ratio": r["ultimate"] / EARNED_PREMIUM[ay],
    }
    if show_axis:
        row["AXIS Ultimate"] = AXIS_ULTIMATES[ay]
        row["AXIS IBNR"] = AXIS_IBNR[ay]
        row["Diff vs AXIS"] = r["ultimate"] - AXIS_ULTIMATES[ay]
    rows.append(row)

# Totals row
total_row = {
    "AY": "TOTAL",
    "Earned Premium": sum(EARNED_PREMIUM[ay] for ay in ACCIDENT_YEARS),
    "Reported Losses": total_reported,
    "Paid Losses": sum(PAID_LOSSES[ay] for ay in ACCIDENT_YEARS),
    "Ultimate Losses": total_ult,
    "IBNR": total_ibnr,
    "Ult Loss Ratio": total_ult / sum(EARNED_PREMIUM[ay] for ay in ACCIDENT_YEARS),
}
if show_axis:
    total_row["AXIS Ultimate"] = axis_total_ult
    total_row["AXIS IBNR"] = axis_total_ibnr
    total_row["Diff vs AXIS"] = total_ult - axis_total_ult
rows.append(total_row)

df = pd.DataFrame(rows)
money_cols = ["Earned Premium", "Reported Losses", "Paid Losses", "Ultimate Losses", "IBNR"]
if show_axis:
    money_cols += ["AXIS Ultimate", "AXIS IBNR", "Diff vs AXIS"]

fmt = {c: "${:,.0f}" for c in money_cols if c in df.columns}
fmt["Ult Loss Ratio"] = "{:.1%}"

st.dataframe(
    df.style.format(fmt).apply(
        lambda col: ["background-color:#1f2235" if i == len(df)-1 else "" for i in range(len(df))],
        axis=0,
    ),
    use_container_width=True,
    hide_index=True,
    height=430,
)

# ─────────────────────────────────────────────
#  SCENARIO COMPARISON
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">Tail Factor Scenario Comparison</div>', unsafe_allow_html=True)

scenario_rows = []
for sc_name, sc_tail in [("Optimistic", 1.050), ("Baseline", 1.075), ("Pessimistic", 1.100)]:
    if method == "Chain Ladder":
        sc_res = chain_ladder(triangle, ACCIDENT_YEARS, ata_factors, sc_tail, use_paid)
    elif method == "Expected Loss Ratio (ELR)":
        sc_res = elr_method(ACCIDENT_YEARS, elr_dict)
    else:
        sc_res = bornhuetter_ferguson(triangle, ACCIDENT_YEARS, ata_factors, sc_tail, elr_dict, use_paid)

    sc_ult = sum(r["ultimate"] for r in sc_res.values())
    sc_ibnr = sc_ult - total_reported
    scenario_rows.append({
        "Scenario": sc_name,
        "Tail Factor": sc_tail,
        "Total Ultimate": sc_ult,
        "Total IBNR": sc_ibnr,
        "vs Baseline IBNR": sc_ibnr - (sum(r["ultimate"] for r in results.values()) - total_reported) if sc_name != tail_scenario else 0,
    })

sc_df = pd.DataFrame(scenario_rows)
sc_fmt = {
    "Tail Factor": "{:.3f}",
    "Total Ultimate": "${:,.0f}",
    "Total IBNR": "${:,.0f}",
    "vs Baseline IBNR": "${:+,.0f}",
}
st.dataframe(sc_df.style.format(sc_fmt), use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────
#  FOOTNOTES
# ─────────────────────────────────────────────
st.markdown("---")
st.caption(
    "**Tail Factor Notes:** Optimistic = 1.050 | Baseline = 1.075 (matches AXIS total within 0.03%) | Pessimistic = 1.100  "
    "| Tail applied after 120-month development age on Reported triangle.  "
    "**ELR Notes:** AXIS baseline assumptions: 65% (AY 2008–2015), 75% (AY 2016–2017), grounded in actual reported loss ratios by period.  "
    "**IBNR = Ultimate Losses − Reported Losses** (Case Reserves + Pure IBNR)."
)
