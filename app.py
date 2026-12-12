import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Bankers on the Board", layout="wide")

NAMES = {"q": "Firm value (Tobin's q)", "investment": "Investment rate",
         "intrate": "Interest rate on debt", "bvlev": "Leverage (debt share)"}

# ---------- Title and summary ----------
st.title("Were bankers on the board good for railroads?")
st.caption("An interactive summary of Frydman & Hilt (2017), American Economic Review. "
           "Replication for Empirical Methods, UZH, HS 2026.")

st.info("""
**The question.** Around 1910, investment bankers often sat on the boards of the railroads
they raised money for. Did they watch over management and make firms better? Or did they
use their seat to earn fees at the firm's expense?

**The experiment.** A 1914 law (Clayton Act, Section 10), in force from 1921, made it very
costly for a railroad to use a banker from its own board. Many bankers left. The authors
compare railroads that relied heavily on board bankers in 1913 with those that did not,
before and after 1921.

**The answer.** After the bankers left, the more dependent railroads were worth less,
invested less, paid higher interest and borrowed less. So the bankers were mostly
**monitors that helped firms**, not rent seekers.
""")

# ---------- Chart ----------
st.header("What happened after the bankers left?")
st.write("Each dot is the estimated effect of losing board bankers. The line around it is "
         "the 95% range. If the line crosses zero, we can't rule out that there was no effect.")

col1, col2 = st.columns([1, 2])
with col1:
    outcome = st.radio("Outcome", list(NAMES), format_func=NAMES.get)
    specs = st.multiselect(
        "Compare with",
        ["Without the trend control", "Placebo (fake date)", "Partially vs. fully dependent"],
        default=["Without the trend control"])

ext1 = pd.read_csv("data/ext1_no_trend.csv", index_col=0)
ext2 = pd.read_csv("data/ext2_placebo.csv", index_col=0)
ext6 = pd.read_csv("data/ext6_treatment_groups.csv", index_col=0)

rows = [("Main result (paper)", ext1.loc[outcome].iloc[0], ext1.loc[outcome].iloc[1])]
if "Without the trend control" in specs:
    rows.append(("Without trend control", ext1.loc[outcome].iloc[2], ext1.loc[outcome].iloc[3]))
if "Placebo (fake date)" in specs:
    rows.append(("Placebo", ext2.loc[outcome].iloc[0], ext2.loc[outcome].iloc[1]))
if "Partially vs. fully dependent" in specs:
    rows.append(("Partially dependent", ext6.loc[outcome].iloc[0], ext6.loc[outcome].iloc[1]))
    rows.append(("Fully dependent", ext6.loc[outcome].iloc[2], ext6.loc[outcome].iloc[3]))

labels = [r[0] for r in rows]
est = [r[1] for r in rows]
ci = [1.96 * r[2] for r in rows]

fig = go.Figure(go.Scatter(x=est, y=labels, mode="markers",
                           error_x=dict(type="data", array=ci), marker=dict(size=12)))
fig.add_vline(x=0, line_dash="dash", line_color="grey")
fig.update_layout(xaxis_title=f"Effect on {NAMES[outcome].lower()}",
                  yaxis=dict(autorange="reversed"), height=350, margin=dict(l=10, r=10, t=10, b=10))
with col2:
    st.plotly_chart(fig, width='stretch')

# ---------- Table ----------
st.header("The main regression table")
sample = st.radio("Sample", ["Railroads", "Industrials and utilities (falsification test)"],
                  horizontal=True)
t4 = pd.read_csv("data/table4_replication.csv", header=[0, 1], index_col=0)
t4.index = [i if str(i).strip() else "" for i in t4.index]
key = "Railroads" if sample == "Railroads" else "Industrials and utilities"
show = t4[key]
show.columns.name = None
st.dataframe(show, width='stretch')
st.caption("Standard errors in brackets. ** and *** mean significant at 5% and 1%. "
           "Industrials and utilities were not hit by the law, so we expect no effect there. "
           "That is what the table shows.")

# ---------- Descriptives ----------
st.header("Were the two groups of railroads similar before?")
t2 = pd.read_csv("data/table2_summary_1913.csv", index_col=0)
var = st.selectbox("Characteristic in 1913", t2.index)
r = t2.loc[var]
c1, c2, c3 = st.columns(3)
c1.metric("Heavy users of board bankers", f"{r.iloc[0]:.3f}")
c2.metric("Other railroads", f"{r.iloc[1]:.3f}")
c3.metric("Difference", str(r.iloc[2]), help=f"Standard error {r.iloc[3]}")
st.caption("Heavy users were bigger and paid lower interest. Firm fixed effects absorb such "
           "fixed differences, but they show the groups were not identical.")

# ---------- Questions ----------
st.header("Test yourself")
with st.expander("1. Why do the authors include firm and year fixed effects?"):
    st.write("Firm effects remove fixed differences between railroads, like size or route. "
             "Year effects remove shocks that hit all railroads at once, like the 1920–21 "
             "recession. What is left is the change in dependent firms relative to others.")
with st.expander("2. What does the falsification test on industrials and utilities show, and why does it matter?"):
    st.write("The law did not bind these firms, so the estimates should be close to zero, and "
             "they are. If they were large, it would point to a general post-1920 shock that "
             "hits bank-connected firms, not to the law.")
with st.expander("3. The q effect loses significance when the trend control is dropped. What does that tell you?"):
    st.write("The parallel trends assumption may not hold for q. Dependent railroads may "
             "already have been on a different path before 1921. With the trend, the effect "
             "comes partly from the modelled trend rather than a clean break at 1921, so the "
             "q result is less robust than the investment and interest rate results.")
