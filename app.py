import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="Bankers in the boardroom", page_icon="🏦", layout="wide")

# ---------- Style ----------
NAVY, GREY, ACCENT = "#1f3a5f", "#9aa5b1", "#c8553d"
st.markdown(f"""
<style>
.block-container {{max-width: 1100px; padding-top: 2rem;}}
h1 {{font-size: 2.4rem !important; line-height: 1.2 !important;}}
.card {{background: #f6f8fa; border-radius: 12px; padding: 18px 20px; height: 100%;
        border-left: 5px solid {NAVY};}}
.card .big {{font-size: 2rem; font-weight: 700; color: {NAVY}; line-height: 1.1;}}
.card .label {{font-weight: 600; margin-top: 4px;}}
.card .sub {{font-size: 0.85rem; color: #666;}}
.box {{background: #f6f8fa; border-radius: 12px; padding: 18px 20px; height: 100%;}}
.box h4 {{margin-top: 0;}}
.footer {{font-size: 0.85rem; color: #666; border-top: 1px solid #ddd; padding-top: 12px; margin-top: 40px;}}
</style>
""", unsafe_allow_html=True)

NAMES = {"intrate": "Interest rate on debt", "investment": "Investment rate",
         "bvlev": "Leverage (debt / assets)", "q": "Firm value (Tobin's q)"}
PCT = {"intrate": True, "investment": True, "bvlev": True, "q": False}

@st.cache_data
def load():
    return dict(
        avg=pd.read_csv("yearly_averages.csv"),
        ev=pd.read_csv("event_study.csv"),
        loo=pd.read_csv("leave_one_out_firms.csv"),
        e1=pd.read_csv("ext1_no_trend.csv", index_col=0),
        e2=pd.read_csv("ext2_placebo.csv", index_col=0),
        e6=pd.read_csv("ext6_treatment_groups.csv", index_col=0),
        t2=pd.read_csv("table2_summary_1913.csv", index_col=0),
        t4=pd.read_csv("table4_replication.csv", header=[0, 1], index_col=0),
    )
D = load()

def periods(fig):
    for x0, x1, txt, col in [(1904.5, 1914, "Before the law", "rgba(31,58,95,0.04)"),
                             (1914, 1920.5, "Law passed, bankers still on boards", "rgba(200,85,61,0.07)"),
                             (1920.5, 1929.5, "Bankers gone", "rgba(31,58,95,0.10)")]:
        fig.add_vrect(x0=x0, x1=x1, fillcolor=col, line_width=0, annotation_text=txt,
                      annotation_position="top left", annotation_font_size=11)
    return fig

# ---------- Hero ----------
st.title("When bankers left the boardroom, railroads paid more for their debt and invested less")
st.markdown("In the 1910s, bankers sat on the boards of the railroads whose bonds they sold. "
            "A 1914 law pushed them out. What happened to the railroads that lost them?")
st.caption("A replication of Frydman & Hilt (2017), *American Economic Review*. "
           "Empirical Methods, University of Zurich, HS 2026.")

st.markdown("##### After 1921, a railroad that had sold all its bonds through its board bankers had …")
c = st.columns(4)
cards = [("+0.5 pp", "higher interest rate", "on its debt (average: 4.8%)"),
         ("−2.2 pp", "lower investment rate", "per year (average: 3.2%)"),
         ("−4.5 pp", "lower debt ratio", "debt / assets (average: 35%)"),
         ("20 of 71", "railroads fully tied", "≥ 90% of bonds sold by board bankers")]
for col, (big, label, sub) in zip(c, cards):
    col.markdown(f'<div class="card"><div class="big">{big}</div>'
                 f'<div class="label">{label}</div><div class="sub">{sub}</div></div>',
                 unsafe_allow_html=True)
st.caption("Compared with a railroad without such ties, holding fixed differences between firms and years, "
           "firm size and each railroad's own trend.")

st.write("")
b = st.columns(3)
boxes = [("❓ The question", "Did bankers on company boards <b>help</b> firms by watching over managers, "
          "or did they <b>exploit</b> their seat to earn fees, as critics of the “Money Trust” claimed?"),
         ("🔍 The natural experiment", "The 1914 Clayton Act made bankers choose: sell a railroad's bonds "
          "or sit on its board. From 1921, most left. Railroads that relied on them lost them. Others did not."),
         ("💡 The answer", "The affected railroads paid <b>more for debt</b>, <b>invested less</b> and were "
          "valued lower. So the bankers were mostly useful monitors. Our checks: the result holds, "
          "but it comes from the fully tied railroads.")]
for col, (h, t) in zip(b, boxes):
    col.markdown(f'<div class="box"><h4>{h}</h4>{t}</div>', unsafe_allow_html=True)

st.write("")
tabs = st.tabs(["📈 Results", "🧪 Test it yourself", "🔍 How we know", "⚠️ Caveats", "🎓 Quiz"])

# ---------- Tab 1: Results ----------
with tabs[0]:
    l, r = st.columns([1, 1])
    outcome = l.radio("Outcome", list(NAMES), format_func=NAMES.get, horizontal=True)
    view = r.radio("View", ["Raw averages", "Gap after controls (event study)"], horizontal=True)

    if view == "Raw averages":
        a = D["avg"]
        k = 100 if PCT[outcome] else 1
        fig = go.Figure()
        for g, name, color in [(0, "Other railroads", GREY), (1, "Tied railroads (≥ 90% via board bankers)", NAVY)]:
            s = a[a.highundw13 == g]
            fig.add_trace(go.Scatter(x=s.year, y=s[outcome] * k, name=name, mode="lines+markers",
                                     line=dict(color=color, width=3), marker=dict(size=5)))
        ytitle = NAMES[outcome] + (" (%)" if PCT[outcome] else "")
        note = "Raw yearly averages. Blue: the 20 railroads that sold at least 90% of their bonds through bankers on their 1913 board. Grey: all others."
    else:
        e = D["ev"][D["ev"].outcome == outcome]
        fig = go.Figure([
            go.Scatter(x=list(e.year) + list(e.year[::-1]), y=list(e.hi) + list(e.lo[::-1]),
                       fill="toself", fillcolor="rgba(31,58,95,0.15)", line=dict(width=0),
                       name="95% range", hoverinfo="skip"),
            go.Scatter(x=e.year, y=e.coef, mode="lines+markers", name="Gap: tied minus other",
                       line=dict(color=NAVY, width=3))])
        fig.add_hline(y=0, line_color="black", line_width=1)
        ytitle = "Gap vs. 1905"
        note = ("Each point is the gap between tied and other railroads in that year, relative to 1905, "
                "after removing firm and year effects and controlling for size. If the shaded band covers zero, "
                "the gap could be zero.")
    periods(fig)
    fig.add_annotation(x=1919, y=1, yref="paper", yanchor="bottom", showarrow=False,
                       text="1918–20: government runs the railroads", font=dict(size=10, color=ACCENT))
    fig.update_layout(height=460, yaxis_title=ytitle, xaxis_title=None, plot_bgcolor="white",
                      legend=dict(orientation="h", y=-0.12), margin=dict(t=40, l=10, r=10, b=10))
    st.plotly_chart(fig, width="stretch")
    st.caption(note)

    with st.expander("📊 The regression table: one number for the whole period after 1920"):
        sample = st.radio("Sample", ["Railroads", "Industrials and utilities"], horizontal=True,
                          help="Industrials and utilities were not covered by the law. They are a falsification test.")
        t = D["t4"][sample].copy()
        t.columns.name = None
        st.dataframe(t, width="stretch")
        st.caption("Standard errors in brackets. * p<0.10, ** p<0.05, *** p<0.01. "
                   "θ1 is the effect of going from no ties to full ties after 1920. "
                   "For industrials and utilities, nothing is significant, as expected.")

# ---------- Tab 2: Test it yourself ----------
with tabs[1]:
    st.subheader("Does the result survive if we change the analysis?")
    o2 = st.radio("Outcome ", list(NAMES), format_func=NAMES.get, horizontal=True, key="o2")
    e1, e2, e6 = D["e1"].loc[o2], D["e2"].loc[o2], D["e6"].loc[o2]
    rows = [("Main result (paper)", e1.iloc[0], e1.iloc[1], NAVY),
            ("Without the trend control", e1.iloc[2], e1.iloc[3], GREY),
            ("Placebo: fake law in 1910", e2.iloc[0], e2.iloc[1], GREY),
            ("Only partially tied", e6.iloc[0], e6.iloc[1], ACCENT),
            ("Only fully tied", e6.iloc[2], e6.iloc[3], ACCENT)]
    fig = go.Figure(go.Scatter(x=[r[1] for r in rows], y=[r[0] for r in rows], mode="markers",
                               error_x=dict(type="data", array=[1.96 * r[2] for r in rows]),
                               marker=dict(size=14, color=[r[3] for r in rows])))
    fig.add_vline(x=0, line_dash="dash", line_color="grey")
    fig.update_layout(height=330, yaxis=dict(autorange="reversed"), plot_bgcolor="white",
                      xaxis_title=f"Estimated effect on {NAMES[o2].lower()}", margin=dict(t=10, l=10, r=10, b=10))
    st.plotly_chart(fig, width="stretch")
    st.caption("Dots are estimates, lines are 95% ranges. A line crossing the dashed zero line means we can't rule out no effect. "
               "The placebo should be zero. The partial vs. full split shows where the effect comes from.")

    st.subheader("Is one railroad driving everything?")
    st.write("Drop any single railroad and re-run the main regression.")
    lo = D["loo"][D["loo"].outcome == o2].sort_values("name")
    base = e1.iloc[0]
    pick = st.selectbox("Railroad to drop", lo["name"])
    row = lo[lo.name == pick].iloc[0]
    m1, m2, m3 = st.columns(3)
    m1.metric("Main estimate", f"{base:.3f}")
    m2.metric(f"Without {pick}", f"{row.coef:.3f}", delta=f"{row.coef - base:+.3f}", delta_color="off")
    m3.metric("p-value", f"{row.p:.3f}", help="Below 0.05 means significant at 5%.")
    fig = go.Figure(go.Histogram(x=lo.coef, nbinsx=25, marker_color=GREY))
    fig.add_vline(x=row.coef, line_color=ACCENT, line_width=3, annotation_text=f"without {pick}")
    fig.add_vline(x=0, line_dash="dash", line_color="black")
    fig.update_layout(height=260, plot_bgcolor="white", xaxis_title="Estimate after dropping one railroad (all 71 versions)",
                      yaxis_title="Count", margin=dict(t=30, l=10, r=10, b=10), bargap=0.05)
    st.plotly_chart(fig, width="stretch")
    st.caption("All 71 versions stay on the same side of zero. No single railroad drives the result.")

# ---------- Tab 3: How we know ----------
with tabs[2]:
    st.subheader("Comparing like with like")
    st.markdown("""
We can't just compare railroads with and without bankers on the board. They differ in many ways.
So the authors use a **difference-in-differences** design:

1. Take the railroads that relied heavily on their board bankers in 1913, before anyone knew the law would bite.
2. Compare how they changed **after 1920** with how the other railroads changed over the same years.
3. Remove fixed differences between railroads (firm fixed effects) and shocks that hit everyone in a year (year fixed effects).

If the two groups would have moved in parallel without the law, the extra change in the tied group is the effect of losing the bankers.
""")
    st.subheader("Were the two groups similar in 1913?")
    t2 = D["t2"]
    var = st.selectbox("Characteristic", t2.index)
    rr_ = t2.loc[var]
    k1, k2, k3 = st.columns(3)
    k1.metric("Tied railroads", f"{rr_.iloc[0]:.3f}")
    k2.metric("Other railroads", f"{rr_.iloc[1]:.3f}")
    k3.metric("Difference", str(rr_.iloc[2]), help=f"Standard error {rr_.iloc[3]}. Stars mean significant.")
    st.caption("Tied railroads were bigger and paid lower interest. Fixed effects absorb such level differences. "
               "The design only needs the groups to move in parallel, not to be identical.")

# ---------- Tab 4: Caveats ----------
with tabs[3]:
    st.subheader("What to be skeptical about")
    st.markdown("""
- **1918–1920 was not a normal period.** The US government ran the railroads during and after World War I and handed them back in 1920. If this hit large, bank-tied railroads differently, it could look like an effect of the law.
- **The firm value result is fragile.** The effect on Tobin's q depends on the authors' trend control. Without it, the estimate shrinks to almost zero (see *Test it yourself*).
- **The effect comes from the fully tied railroads.** Railroads with partial ties show little change. The result rests on about 20 firms.
- **The tied railroads were different.** They were bigger and more levered in 1913. Fixed effects handle level differences, but not different reactions to later shocks.
- **The interest rate result is the most robust.** It gets stronger without the trend control and survives dropping any single railroad. The investment result is close behind (p = 0.06 without the trend).
""")

# ---------- Tab 5: Quiz ----------
with tabs[4]:
    st.subheader("Test yourself")
    qs = [
        ("1. Why do the authors include firm and year fixed effects?",
         "Firm effects remove fixed differences between railroads, like size or route. Year effects remove "
         "shocks that hit all railroads at once, like the 1920–21 recession. What is left is how tied railroads "
         "changed relative to the others."),
        ("2. What does the test on industrials and utilities show, and why does it matter?",
         "The law did not bind these firms, so the estimates should be near zero, and they are. Large effects "
         "there would point to a general post-1920 shock for bank-connected firms, not to the law."),
        ("3. The q effect disappears without the trend control. What does that say about the identifying assumption?",
         "Parallel trends may fail for q. Tied railroads may already have been on a different path before 1921. "
         "With the trend, part of the effect comes from the modelled trend rather than a clean break in 1921, "
         "so the q result is less credible than the interest rate and investment results."),
    ]
    for qtext, ans in qs:
        with st.expander(qtext):
            st.write(ans)

# ---------- Footer ----------
st.markdown("""<div class="footer">
Built for the course Empirical Methods (University of Zurich, HS 2026). Paper: Frydman, C. & Hilt, E. (2017),
<a href="https://doi.org/10.1257/aer.20150143">Investment Banks as Corporate Monitors in the Early Twentieth Century United States</a>,
<i>American Economic Review</i> 107(7). Data from the authors' replication package.
Code: <a href="https://github.com/JuuicyLeemon/frydman-hilt-website">GitHub</a>.
</div>""", unsafe_allow_html=True)
