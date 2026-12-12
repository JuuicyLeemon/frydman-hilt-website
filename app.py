import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ============ Settings you may want to change ============
TEAM = "Carlo Küttel, Naim Hug & Sven Volpez"
UPDATED = "December 2026"
REPO = "https://github.com/JuuicyLeemon/frydman-hilt-website"
PS3_REPO = "https://github.com/carlokuettel/ps3-replication"
PAPER = "https://doi.org/10.1257/aer.20150143"
# =========================================================

st.set_page_config(page_title="Bankers in the boardroom", layout="wide")

NAVY, GREY, ACCENT, INK = "#1f3a5f", "#9aa5b1", "#c8553d", "#1a1a1a"

st.markdown(f"""
<style>
.block-container {{max-width: 1100px; padding-top: 2rem;}}
h1 {{font-size: 2.4rem !important; line-height: 1.2 !important;}}
h2, h3 {{color: {NAVY};}}
.grid4 {{display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 8px 0 6px 0;}}
.grid3 {{display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin: 8px 0 12px 0;}}
@media (max-width: 800px) {{ .grid4 {{grid-template-columns: repeat(2, 1fr);}} .grid3 {{grid-template-columns: 1fr;}}
                             h1 {{font-size: 1.7rem !important;}} }}
.card, .box {{background: #f6f8fa; border-radius: 12px; padding: 18px 20px; color: {INK};}}
.card {{border-left: 5px solid {NAVY};}}
.card.weak {{border-left-color: {GREY};}}
.card .big {{font-size: 1.9rem; font-weight: 700; color: {NAVY}; line-height: 1.1;}}
.card.weak .big {{color: #6b7680;}}
.card .label {{font-weight: 600; margin-top: 6px;}}
.card .sub {{font-size: 0.85rem; color: #555;}}
.box h4 {{margin: 0 0 8px 0; padding: 0; color: {NAVY}; font-size: 1.1rem;}}
.box p {{margin: 0; line-height: 1.55;}}
.today {{background: #fff7f2; border-left: 5px solid {ACCENT}; border-radius: 12px; padding: 18px 22px; color: {INK}; margin: 8px 0 20px 0;}}
.today h4 {{margin: 0 0 8px 0; color: {ACCENT};}}
abbr {{text-decoration: underline dotted; cursor: help;}}
table.reg {{border-collapse: collapse; width: 100%; font-size: 0.92rem; color: {INK};}}
table.reg th {{background: {NAVY}; color: white; padding: 8px 10px; text-align: center; font-weight: 600;}}
table.reg th:first-child {{text-align: left;}}
table.reg td {{padding: 6px 10px; text-align: center; border-bottom: 1px solid #e5e7eb;}}
table.reg td:first-child {{text-align: left;}}
table.reg tr.key td {{background: #eef3f9; font-weight: 600;}}
table.reg td.sig {{color: {NAVY}; font-weight: 700;}}
table.reg tr.se td {{color: #777; font-size: 0.85rem; border-bottom: 1px solid #d0d5db;}}
.footer {{font-size: 0.85rem; color: #777; border-top: 1px solid #ddd; padding-top: 14px; margin-top: 40px; line-height: 1.6;}}
</style>
""", unsafe_allow_html=True)

NAMES = {"intrate": "Interest rate", "investment": "Investment", "bvlev": "Leverage", "q": "Firm value (q)"}
LONG = {"intrate": "Interest rate on debt", "investment": "Investment rate",
        "bvlev": "Leverage (debt / assets)", "q": "Firm value (Tobin's q)"}
PCT = {"intrate": True, "investment": True, "bvlev": True, "q": False}
TIP = {"q": "Tobin's q: market value of the firm divided by the value of its assets. Higher means investors value the firm more.",
       "pp": "Percentage points: the difference between two percentages, e.g. from 4.8% to 5.3% is +0.5 pp.",
       "event": "Event study: estimates the gap between the two groups separately for each year, relative to 1905.",
       "did": "Difference-in-differences: compares the change over time in one group with the change in another group."}

@st.cache_data
def load():
    return dict(
        avg=pd.read_csv("yearly_averages.csv"), ev=pd.read_csv("event_study.csv"),
        loo=pd.read_csv("leave_one_out_firms.csv"),
        e1=pd.read_csv("ext1_no_trend.csv", index_col=0), e2=pd.read_csv("ext2_placebo.csv", index_col=0),
        e6=pd.read_csv("ext6_treatment_groups.csv", index_col=0),
        t2=pd.read_csv("table2_summary_1913.csv", index_col=0),
        t4=pd.read_csv("table4_replication.csv", header=[0, 1], index_col=0))
D = load()

def pick(label, key, help=None, default="intrate"):
    return st.segmented_control(label, list(NAMES), format_func=NAMES.get, default=default,
                                key=key, help=help) or default

def style(fig, height, ytitle=None, xtitle=None, legend=False):
    fig.update_layout(height=height, template="plotly_white", paper_bgcolor="white", plot_bgcolor="white",
                      yaxis_title=ytitle, xaxis_title=xtitle, showlegend=legend,
                      margin=dict(t=30, l=10, r=10, b=10), font=dict(color=INK))
    return fig

def periods(fig):
    for x0, x1, txt, col in [(1904.5, 1914, "Before law", "rgba(31,58,95,0.04)"),
                             (1914, 1920.5, "Law passed", "rgba(0,0,0,0)"),
                             (1920.5, 1929.5, "Bankers gone", "rgba(31,58,95,0.10)")]:
        fig.add_vrect(x0=x0, x1=x1, fillcolor=col, line_width=0, annotation_text=txt,
                      annotation_position="top left", annotation_font=dict(size=12, color="#444"))
    fig.add_vrect(x0=1917.9, x1=1920.2, fillcolor="rgba(200,85,61,0.12)", line_width=0)
    fig.add_annotation(x=1919.05, y=0.02, yref="paper", yanchor="bottom", showarrow=False,
                       text="Government<br>runs railroads", font=dict(size=11, color=ACCENT))
    return fig

def raw_chart(outcome, height):
    a, k = D["avg"], (100 if PCT[outcome] else 1)
    fig, ends = go.Figure(), {}
    for g, name, color in [(0, "Other", GREY), (1, "Tied", NAVY)]:
        s = a[a.highundw13 == g].sort_values("year")
        fig.add_trace(go.Scatter(x=s.year, y=s[outcome] * k, mode="lines+markers", name=name,
                                 line=dict(color=color, width=3), marker=dict(size=5),
                                 hovertemplate=f"{name}: %{{y:.2f}}<extra>%{{x}}</extra>"))
        ends[g] = s[outcome].iloc[-1] * k
        fig.add_annotation(x=s.year.iloc[-1], y=ends[g], text=f"<b>{name}</b>", xanchor="left", xshift=8,
                           yshift=(9 if ends[g] >= ends.get(1 - g, -1e9) else -9) if g == 1 else 0,
                           showarrow=False, font=dict(color=color, size=13))
    tied_up = ends[1] >= ends[0]
    fig.layout.annotations[0].yshift = -9 if tied_up else 9
    periods(fig)
    fig.update_xaxes(range=[1904.5, 1931.5])
    return style(fig, height, LONG[outcome] + (" (%)" if PCT[outcome] else ""))

# ======================= HERO =======================
st.title("When bankers left the boardroom, railroads paid more for their debt and invested less")
st.markdown("In the 1910s, bankers sat on the boards of the railroads whose bonds they sold. "
            "A 1914 law pushed them out. What happened to the railroads that lost them?")
st.caption(f"A replication of Frydman & Hilt (2017), *American Economic Review* · by {TEAM} · "
           f"Empirical Methods, University of Zurich, HS 2026")

st.markdown("##### After 1921, a railroad whose bonds were all sold by its board bankers had …")
cards = [("", "+0.5 pp", "higher interest rate", "on its debt (average: 4.8%)"),
         ("", "−2.2 pp", "lower investment rate", "per year (average: 3.2%)"),
         ("", "−4.5 pp", "lower debt ratio", "debt / assets (average: 35%)"),
         ("weak", "−0.04", "lower firm value (q)", "average: 0.78 · least robust result")]
st.markdown('<div class="grid4">' + "".join(
    f'<div class="card {c}"><div class="big">{big}</div><div class="label">{label}</div><div class="sub">{sub}</div></div>'
    for c, big, label, sub in cards) + '</div>', unsafe_allow_html=True)
st.markdown(f'<span style="font-size:0.85rem;color:#666">Compared with a railroad without such ties. '
            f'20 of 71 railroads were fully tied (≥ 90% of bonds sold by board bankers). '
            f'<abbr title="{TIP["pp"]}">pp</abbr> = percentage points, '
            f'<abbr title="{TIP["q"]}">q</abbr> = Tobin\'s q. Hover for explanations.</span>',
            unsafe_allow_html=True)

boxes = [("The question", "Did bankers on company boards <b>help</b> firms by watching over managers, "
          "or did they <b>exploit</b> their seat to earn fees, as critics of the “Money Trust” claimed?"),
         ("The natural experiment", "The 1914 Clayton Act made bankers choose: sell a railroad's bonds "
          "or sit on its board. From 1921, most left. Railroads that relied on them lost them. Others did not."),
         ("The answer", "The affected railroads paid <b>more for debt</b> and <b>invested less</b>. "
          "So the bankers were mostly useful monitors. Our checks: the result holds, "
          "but it comes from the fully tied railroads.")]
st.markdown('<div class="grid3">' + "".join(
    f'<div class="box"><h4>{h}</h4><p>{t}</p></div>' for h, t in boxes) + '</div>', unsafe_allow_html=True)

# ======================= KEY CHART =======================
st.subheader("The key picture: a cheap-credit advantage that vanished")
st.plotly_chart(raw_chart("intrate", 380), width="stretch", config={"displayModeBar": False}, key="key_chart")
st.caption("Average interest rate on debt. Tied railroads borrowed about half a percentage point cheaper "
           "while bankers sat on their boards. After the bankers left, the gap closed.")

st.markdown(f"""<div class="today"><h4>Why this still matters</h4>
Investors still sit on the boards of the companies they finance. Private equity firms control the boards
of the firms they buy, and venture capitalists sit on the boards of start-ups. The same trade-off applies:
a financier on the board knows the firm well and can watch management, but also has their own interests.
This paper is one of the cleanest tests of which side wins, because a law removed the bankers
for reasons that had nothing to do with each firm.</div>""", unsafe_allow_html=True)

tabs = st.tabs(["Results", "Test it yourself", "How we know", "Caveats", "Quiz"])

# ======================= RESULTS =======================
with tabs[0]:
    c1, c2 = st.columns([3, 2])
    with c1:
        outcome = pick("Outcome", "o1", help=TIP["q"], default="investment")
    with c2:
        view = st.segmented_control("View", ["Raw averages", "Gap after controls"], default="Raw averages",
                                    key="view", help=TIP["event"]) or "Raw averages"
    if view == "Raw averages":
        fig = raw_chart(outcome, 440)
        note = ("Raw yearly averages. Tied: the 20 railroads that sold at least 90% of their bonds through "
                "bankers on their 1913 board. Other: all remaining railroads.")
    else:
        e = D["ev"][D["ev"].outcome == outcome]
        fig = go.Figure([
            go.Scatter(x=list(e.year) + list(e.year[::-1]), y=list(e.hi) + list(e.lo[::-1]), fill="toself",
                       fillcolor="rgba(31,58,95,0.15)", line=dict(width=0), hoverinfo="skip"),
            go.Scatter(x=e.year, y=e.coef, mode="lines+markers", line=dict(color=NAVY, width=3),
                       hovertemplate="Gap: %{y:.3f}<extra>%{x}</extra>")])
        fig.add_hline(y=0, line_color="black", line_width=1)
        periods(fig)
        style(fig, 440, "Gap vs. 1905 (tied minus other)")
        note = ("Each point is the gap between tied and other railroads in that year, relative to 1905, after "
                "removing firm and year effects and controlling for size. The band is the 95% range: "
                "if it covers zero, the gap could be zero.")
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.caption(note)

    with st.expander("The regression table: one number for the whole period after 1920"):
        sample = st.segmented_control("Sample", ["Railroads", "Industrials and utilities"], default="Railroads",
                                      help="Industrials and utilities were not covered by the law. They are a falsification test.") or "Railroads"
        t = D["t4"][sample]
        heads = "".join(f"<th>{c.split(') ')[1]}</th>" for c in t.columns)
        body = ""
        for idx, row in t.iterrows():
            lab = str(idx).strip()
            is_se = lab == ""
            if lab.startswith("θ2") or lab.startswith("Outcome-specific"):
                pass
            cls = "se" if is_se else ("key" if lab.startswith("θ1") else "")
            cells = "".join(f'<td class="{"sig" if "*" in str(v) else ""}">{v}</td>' for v in row)
            name = {"θ1: % board underwriting 1913 × post-1920": "Effect after 1920 (θ1)",
                    "θ2: % board underwriting 1913 × trend": "Differential trend (θ2)",
                    "log(lagged assets)": "Firm size (log assets)"}.get(lab, lab)
            body += f'<tr class="{cls}"><td>{"" if is_se else name}</td>{cells}</tr>'
        st.markdown(f'<table class="reg"><tr><th></th>{heads}</tr>{body}</table>', unsafe_allow_html=True)
        st.caption("Standard errors in brackets, clustered by firm. * p<0.10, ** p<0.05, *** p<0.01. "
                   "θ1 is the effect of going from no ties to full ties after 1920. Bold blue = significant.")

# ======================= TEST IT =======================
with tabs[1]:
    st.subheader("Does the result survive if we change the analysis?")
    o2 = pick("Outcome", "o2")
    e1, e2, e6 = D["e1"].loc[o2], D["e2"].loc[o2], D["e6"].loc[o2]
    rows = [("Main result (paper)", e1.iloc[0], e1.iloc[1], NAVY),
            ("Without the trend control", e1.iloc[2], e1.iloc[3], GREY),
            ("Placebo: fake law in 1910", e2.iloc[0], e2.iloc[1], GREY),
            ("Only partially tied", e6.iloc[0], e6.iloc[1], ACCENT),
            ("Only fully tied", e6.iloc[2], e6.iloc[3], ACCENT)]
    fig = go.Figure(go.Scatter(x=[r[1] for r in rows], y=[r[0] for r in rows], mode="markers",
                               error_x=dict(type="data", array=[1.96 * r[2] for r in rows], color="#555"),
                               marker=dict(size=14, color=[r[3] for r in rows]),
                               hovertemplate="%{y}: %{x:.3f}<extra></extra>"))
    fig.add_vline(x=0, line_dash="dash", line_color="grey")
    style(fig, 320, xtitle=f"Estimated effect on {LONG[o2].lower()}")
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.caption("Dots are estimates, lines are 95% ranges. A line crossing zero means we can't rule out no effect. "
               "The placebo should be zero. The partial vs. full split shows where the effect comes from.")

    st.subheader("Is one railroad driving everything?")
    st.write("Drop any single railroad and re-run the main regression.")
    lo = D["loo"][D["loo"].outcome == o2].sort_values("name")
    base = e1.iloc[0]
    name = st.selectbox("Railroad to drop", lo["name"])
    row = lo[lo.name == name].iloc[0]
    m1, m2, m3 = st.columns(3)
    m1.metric("Main estimate", f"{base:.3f}")
    m2.metric(f"Without {name}", f"{row.coef:.3f}", delta=f"{row.coef - base:+.3f}", delta_color="off")
    m3.metric("p-value", f"{row.p:.3f}", help="Below 0.05 means significant at the 5% level.")
    fig = go.Figure(go.Histogram(x=lo.coef, nbinsx=25, marker_color=GREY))
    fig.add_vline(x=row.coef, line_color=ACCENT, line_width=3)
    fig.add_vline(x=0, line_dash="dash", line_color="black")
    style(fig, 240, "Count", "Estimate after dropping one railroad (all 71 versions)")
    fig.update_layout(bargap=0.05)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    st.caption("Red line: your choice. All 71 versions stay on the same side of zero, "
               "so no single railroad drives the result.")

# ======================= HOW WE KNOW =======================
with tabs[2]:
    st.subheader("Comparing like with like")
    st.markdown(f"""
We can't just compare railroads with and without bankers on the board. They differ in many ways.
So the authors use a <abbr title="{TIP['did']}">difference-in-differences</abbr> design:

1. Take the railroads that relied heavily on their board bankers in 1913, before the law was in force.
2. Compare how they changed **after 1920** with how the other railroads changed over the same years.
3. Remove fixed differences between railroads (firm fixed effects) and shocks that hit everyone in a year (year fixed effects).

If the two groups would have moved in parallel without the law, the extra change in the tied group is the effect of losing the bankers.
""", unsafe_allow_html=True)
    st.subheader("Were the two groups similar in 1913?")
    t2 = D["t2"]
    var = st.selectbox("Characteristic", t2.index)
    r_ = t2.loc[var]
    k1, k2, k3 = st.columns(3)
    k1.metric("Tied railroads", f"{r_.iloc[0]:.3f}")
    k2.metric("Other railroads", f"{r_.iloc[1]:.3f}")
    k3.metric("Difference", str(r_.iloc[2]), help=f"Standard error {r_.iloc[3]}. Stars mean significant.")
    st.caption("Tied railroads were bigger and paid lower interest. Fixed effects absorb such level differences. "
               "The design only needs the groups to move in parallel, not to be identical.")
    with st.expander("Glossary"):
        for k, v in [("Tobin's q", TIP["q"]), ("Percentage points (pp)", TIP["pp"]),
                     ("Difference-in-differences", TIP["did"]), ("Event study", TIP["event"]),
                     ("Fixed effects", "Controls that remove everything constant about a firm, or common to all firms in a year."),
                     ("95% range", "The range in which the true effect lies with 95% confidence. If it includes zero, the effect is not statistically significant.")]:
            st.markdown(f"**{k}:** {v}")

# ======================= CAVEATS =======================
with tabs[3]:
    st.subheader("What to be skeptical about")
    st.markdown("""
- **1918–1920 was not a normal period.** The US government ran the railroads during and after World War I and handed them back in 1920. If this hit large, bank-tied railroads differently, it could look like an effect of the law.
- **The firm value result is fragile.** The effect on Tobin's q depends on the authors' trend control. Without it, the estimate shrinks to almost zero (see *Test it yourself*).
- **The effect comes from the fully tied railroads.** Railroads with partial ties show little change. The result rests on about 20 firms.
- **The tied railroads were different.** They were bigger and more levered in 1913. Fixed effects handle level differences, but not different reactions to later shocks.
- **The interest rate result is the most robust.** It gets stronger without the trend control and survives dropping any single railroad. The investment result is close behind (p = 0.06 without the trend).
""")

# ======================= QUIZ =======================
with tabs[4]:
    st.subheader("Test yourself")
    st.caption("Three exam-style questions, from easy to hard. Pick an answer to see if you're right.")
    quiz = [
        ("1. Why do the authors include firm and year fixed effects?",
         ["To increase the number of observations",
          "To remove fixed differences between railroads and shocks common to all railroads in a year",
          "To control for the share of debt sold by board bankers",
          "To make the standard errors smaller"], 1,
         "Firm effects remove what is constant about each railroad, like size or route. Year effects remove shocks "
         "that hit all railroads at once, like the 1920–21 recession. What is left is how tied railroads changed "
         "relative to the others."),
        ("2. The same regression on industrials and utilities shows no effect. Why is that reassuring?",
         ["It shows the railroad sample is large enough",
          "It shows bankers had no influence on industrial firms",
          "The law did not bind these firms, so a zero effect suggests the railroad result is not a general post-1920 shock",
          "It proves the parallel trends assumption holds for railroads"], 2,
         "It is a falsification test. If firms not covered by the law showed the same pattern, something else "
         "happening after 1920 would be the likely cause. Note that it supports the design but cannot prove "
         "parallel trends for railroads."),
        ("3. The effect on Tobin's q disappears without the differential trend. What does this tell you?",
         ["The q result is the most robust finding of the paper",
          "Tied railroads may already have been on a different path before 1921, so parallel trends is doubtful for q",
          "The trend control causes omitted variable bias",
          "The placebo test must be wrong"], 1,
         "With the trend, part of the effect comes from the modelled trend rather than a clean break in 1921. "
         "If the result depends on how we model pre-existing trends, it is less credible than the interest rate "
         "result, which holds either way."),
    ]
    for i, (q, opts, right, expl) in enumerate(quiz):
        st.markdown(f"**{q}**")
        ans = st.radio(q, opts, index=None, key=f"quiz{i}", label_visibility="collapsed")
        if ans is not None:
            if opts.index(ans) == right:
                st.success("Correct. " + expl)
            else:
                st.error("Not quite. " + expl)
        st.write("")

# ======================= FOOTER =======================
st.markdown(f"""<div class="footer">
Built by {TEAM} for the course Empirical Methods (University of Zurich, HS 2026). Last updated {UPDATED}.<br>
Paper: Frydman, C. & Hilt, E. (2017), <a href="{PAPER}">Investment Banks as Corporate Monitors in the Early
Twentieth Century United States</a>, <i>American Economic Review</i> 107(7). Data from the authors' replication package.<br>
Full replication report and code: <a href="{PS3_REPO}">PS3 replication package</a> · Website code: <a href="{REPO}">GitHub</a>
</div>""", unsafe_allow_html=True)
