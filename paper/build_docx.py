"""Build the SSAC full paper as a .docx matching the official template.

Conference policy forbids LaTeX, so this renders the paper into Word with the
template's exact styling: Cambria throughout, 18pt bold centred title, 14pt
track/ID lines, 16pt bold sections, 12pt bold subsections, 11pt body single
spaced with 11pt after, 1.0in sides / 1.1in top / 1.2in bottom margins.

Equations are rendered to transparent PNGs via matplotlib mathtext and placed
in borderless 1x2 tables with right-aligned numbers, per the template's
convention. They can be replaced with native Word equations later if desired.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

FONT = "Cambria"
EQ_DIR = "eq"
os.makedirs(EQ_DIR, exist_ok=True)

matplotlib.rcParams["mathtext.fontset"] = "cm"


# ----------------------------------------------------------------- helpers
def _mathtext_safe(tex: str) -> str:
    """matplotlib's mathtext is a LaTeX subset: swap unsupported macros."""
    for bad, good in (
            (r"\tfrac", r"\frac"),
            (r"\!", ""),
            (r"\,", r"\ "),
            (r"\mathcal{S}", "S"),
    ):
        tex = tex.replace(bad, good)
    return tex


def render_eq(tex: str, name: str, fontsize: int = 15) -> str:
    """Render a LaTeX math string to a tight transparent PNG."""
    tex = _mathtext_safe(tex)
    path = os.path.join(EQ_DIR, f"{name}.png")
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, f"${tex}$", fontsize=fontsize, color="black")
    fig.savefig(path, dpi=400, transparent=True,
                bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    return path


def style_run(run, size=11, bold=False, italic=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), FONT)
    return run


def para(doc, text="", size=11, bold=False, align=None, after=11, before=0,
         italic=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing = 1.0
    if align is not None:
        p.alignment = align
    if text:
        style_run(p.add_run(text), size, bold, italic)
    return p


def rich(doc, parts, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=11):
    """parts: list of (text, bold, italic)."""
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.0
    for t, b, i in parts:
        style_run(p.add_run(t), size, b, i)
    return p


def section(doc, text):
    return para(doc, text, size=16, bold=True, after=7, before=10)


def subsection(doc, text):
    return para(doc, text, size=12, bold=True, after=5, before=8)


def no_borders(table):
    tbl = table._tbl
    pr = tbl.tblPr
    cell_mar = OxmlElement("w:tblCellMar")
    for edge, w in (("top", 0), ("bottom", 0), ("left", 0), ("right", 0)):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:w"), str(w))
        el.set(qn("w:type"), "dxa")
        cell_mar.append(el)
    pr.append(cell_mar)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        borders.append(el)
    pr.append(borders)


EQ_UNICODE = {
    1: 'z(x_i )=(x_i-μ_Q (x))/(σ_Q (x)),    μ_Q (x)=1/|Q| ∑_(j∈Q)▒x_j',
    2: 'B_i="PTS"_i+0.7"REB"_i+1.4"AST"_i+2.2"STL"_i+2.0"BLK"_i-1.4"TOV"_i',
    3: 'z_i^"box" =1/2 z((36B_i)/m_i )+1/2 z(B_i )',
    4: 'z_i^"eff" =z[("TS"_i-¯"TS" )⋅"USG"_i ],    λ_i=m_i/(m_i+500)',
    5: 'z_i^"off" =z[(0.6(Ô_i-¯Ô )+0.4(O_i-¯O ))λ_i ],  z_i^"def" =z[(0.6(¯D̂-D̂_i )+0.4(¯D-D_i ))λ_i ]',
    6: '"CPI"_i=∑_(k=1)^5▒w_k z_i^((k) ),    "PS"_i=100Φ("CPI"_i )',
    7: '"WPS"_i="PS"_i (0.55+0.45A_i ),    A_i=√((min(m_i,2200))/2200)',
    8: 'T(P)=∑_(k≥1)▒r_k ⋅min(ω,max(0,P-τ-(k-1)ω) )',
    9: '"TE"=P+T(P),   κ="TE"/P≥1,   "CI"_i="clip"((κs_i)/(¯"TE" ),0.002,0.40)',
    10: 'R_i=100/¯ρ ⋅"WPS"_i ((¯"CI" )/("CI"_i ))^α,    ¯ρ=1/n ∑_j▒"WPS"_j ((¯"CI" )/("CI"_j ))^α',
    11: 'J(w)=1/(2|S|) ∑_s▒"recall@15"_s (w)+1/(2|S|) ∑_s▒ρ_s ("perf"(w),"wins")',
    12: '"TITLE"=z("perf")+a z("TOP2")+b z("ROT8")',
}

EQUATIONS = {}   # marker -> UnicodeMath, filled as the document is built


def equation(doc, umath, number, name, width=None, fontsize=15):
    """Equation in its own borderless 1x2 table, number right-aligned.

    A plain-text marker is written now; build_native_equations() later opens
    the file in Word and converts each marker into a real OMML equation.
    """
    marker = f"@@EQ{number}@@"
    EQUATIONS[marker] = umath
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    no_borders(t)
    t.columns[0].width = Inches(5.6)
    t.columns[1].width = Inches(0.5)
    c = t.cell(0, 0).paragraphs[0]
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    style_run(c.add_run(marker), 11)
    c.paragraph_format.space_after = Pt(3)
    c.paragraph_format.space_before = Pt(3)
    n = t.cell(0, 1).paragraphs[0]
    n.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    style_run(n.add_run(f"({number})"), 11)
    n.paragraph_format.space_after = Pt(3)
    n.paragraph_format.space_before = Pt(3)
    return t


def figure(doc, path, caption, width=6.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.add_run().add_picture(path, width=Inches(width))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    cap.paragraph_format.space_after = Pt(9)
    cap.paragraph_format.line_spacing = 1.0
    bits = caption.split("|", 1)
    style_run(cap.add_run(bits[0]), 10, bold=True)
    style_run(cap.add_run(bits[1]), 10)


def table_block(doc, headers, rows, caption, widths=None, bold_rows=()):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    cap.paragraph_format.space_before = Pt(10)
    cap.paragraph_format.space_after = Pt(4)
    bits = caption.split("|", 1)
    style_run(cap.add_run(bits[0]), 10, bold=True)
    style_run(cap.add_run(bits[1]), 10)

    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = t.rows[0].cells[j].paragraphs[0]
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER if j else WD_ALIGN_PARAGRAPH.LEFT
        c.paragraph_format.space_after = Pt(2)
        style_run(c.add_run(h), 10, bold=True)
    for r_i, row in enumerate(rows):
        cells = t.add_row().cells
        for j, v in enumerate(row):
            c = cells[j].paragraphs[0]
            c.alignment = WD_ALIGN_PARAGRAPH.CENTER if j else WD_ALIGN_PARAGRAPH.LEFT
            c.paragraph_format.space_after = Pt(2)
            style_run(c.add_run(str(v)), 10, bold=(r_i in bold_rows))
    if widths:
        for j, w in enumerate(widths):
            for row in t.rows:
                row.cells[j].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return t


# ----------------------------------------------------------------- document
doc = Document()

st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)

s = doc.sections[0]
s.page_width, s.page_height = Inches(8.5), Inches(11)
s.top_margin, s.bottom_margin = Inches(1.1), Inches(1.2)
s.left_margin = s.right_margin = Inches(1.0)

# --- title block
para(doc, "R-Value: Pricing NBA Production Against True Team Expenditure",
     size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=10)
para(doc, "Basketball", size=14, align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para(doc, "Paper ID: [insert ID from your full-paper invitation]", size=14,
     align=WD_ALIGN_PARAGRAPH.CENTER, after=14)

# --- abstract
section(doc, "Abstract")
rich(doc, [(
    "Public player-value metrics measure production but ignore its cost. "
    "Nominal salary understates that cost badly: under the NBA luxury tax, a "
    "dollar paid by a repeater taxpayer can cost its franchise several times a "
    "dollar paid by a team below the line. We introduce ", 0, 0),
    ("R-Value", 1, 0),
    (", which divides availability-weighted production by a player's share of "
     "his team's true expenditure — every salary grossed up by the team's "
     "realised tax multiplier under the collective bargaining agreement in "
     "force that season. Under leave-one-season-out cross-validation the "
     "performance core recovers 78.9% of All-NBA selections in its top "
     "fifteen, against 71.1% for the strongest unfitted public benchmark, and "
     "correlates with team wins at ρ = 0.914. The central finding is that "
     "", 0, 0),
    ("championships are not bought efficiently", 0, 1),
    (": across six champions, production-per-dollar ranked 16th, 29th, 14th, "
     "13th, 3rd and 14th of thirty. A spectral analysis puts the composite's "
     "effective dimensionality at 3.51 of 5, with defensive impact nearly "
     "orthogonal to every other pillar, and an ablation shows two of five "
     "pillars are largely redundant with the rest.", 0, 0)])

# --- 1 introduction
section(doc, "1. Introduction")
rich(doc, [(
    "Basketball player evaluation is a mature literature. Box-score "
    "composites, regularised plus-minus estimators and hybrid models all rank "
    "how much a player contributes. Few answer the question a front office "
    "faces, which is not who is best but who is best per dollar committed. The "
    "gap is not simply that metrics omit salary — it is that salary is "
    "the wrong denominator. The NBA luxury tax is steeply progressive and "
    "convex: under the 2023 CBA a team far past the line pays several dollars "
    "of tax per marginal payroll dollar, and a repeat offender pays more. A "
    "$40M contract below the tax line costs $40M; the same contract on a "
    "second-apron repeater can cost well over $100M in realised outlay. "
    "Treating those as equivalent misprices what teams actually spend.", 0, 0)])
rich(doc, [(
    "This matters now because the 2023 CBA's apron system was designed to "
    "constrain high-spending rosters, and whether it succeeds is an empirical "
    "question. We contribute four things: a CBA-correct cost model computing "
    "each season's tax from the bracket schedule then in force, including "
    "repeater rates, and grossing up every salary by its team's realised "
    "multiplier; a performance core that beats every unfitted public benchmark "
    "we tested at recovering All-NBA selections under cross-validation; the "
    "finding that championship teams are systematically inefficient purchasers "
    "of production; and a structural audit — a spectral decomposition and "
    "a pillar ablation — locating where the composite carries redundant "
    "information and where the calibration objective fails to identify a "
    "unique optimum.", 0, 0)])

# --- 2 related work
section(doc, "2. Related Work")
rich(doc, [(
    "Box-score composites date to Hollinger's Player Efficiency Rating [1], "
    "with Oliver [2] establishing the possession framework and Kubatko et al. "
    "[3] formalising the vocabulary our pillars assume. The plus-minus family "
    "captures what the box score misses; Sill [4] introduced regularised "
    "adjusted plus-minus with out-of-sample model selection, still the "
    "template for contemporary estimators, though such models need many "
    "possessions to stabilise — a problem we handle with explicit "
    "shrinkage. Cost-adjusted evaluation is less developed in basketball. "
    "Lewis [5] popularised market inefficiency in sport and surplus-value "
    "frameworks are standard in baseball, but basketball's steeply taxed "
    "environment makes naive salary adjustment misleading in ways baseball's "
    "softer market does not. Combining incommensurable criteria into one index "
    "is well studied outside sport: the OECD handbook [6] sets out the "
    "normalisation and robustness procedures we follow, and its critiques "
    "— weight arbitrariness, correlated components — motivate the "
    "audit in Section 6.", 0, 0)])

# --- 3 methodology
section(doc, "3. Methodology")
subsection(doc, "3.1 The performance core")
rich(doc, [(
    "For player i, let mᵢ be total minutes. Five standardised pillars are "
    "built. Standardisation z(·) uses the qualified pool "
    "Q = {i : mᵢ ≥ 500} and is then applied to everyone, so the "
    "reference point is an average rotation player rather than an average of "
    "all who appeared.", 0, 0)])
equation(doc, EQ_UNICODE[1], 1, "eq1")
rich(doc, [(
    "Box production is a weighted event count, entered as an equal blend of "
    "rate and volume so that neither efficient low-minute nor inefficient "
    "high-minute players dominate.", 0, 0)])
equation(doc, EQ_UNICODE[2], 2, "eq2")
equation(doc, EQ_UNICODE[3], 3, "eq3")
rich(doc, [(
    "Scoring efficiency is true shooting against the minutes-weighted league "
    "mean, scaled by usage so efficiency counts in proportion to the load "
    "sustaining it. The impact pillars blend observed and estimated ratings "
    "under a shrinkage factor λᵢ pulling low-minute estimates toward "
    "the mean; the 500-minute constant sets λ = 0.5 at the qualification "
    "threshold and about 0.8 for a full-season starter. Player Impact Estimate "
    "enters directly as the fifth pillar.", 0, 0)])
equation(doc, EQ_UNICODE[4], 4, "eq4")
equation(doc, EQ_UNICODE[5], 5, "eq5")
rich(doc, [(
    "The pillars combine linearly on the simplex. Because CPI is a weighted "
    "sum of standardised variables it is approximately normal, and the "
    "standard normal CDF Φ maps it to a bounded scale. This is the core's "
    "only nonlinearity, and it does two jobs: it renders the score as a "
    "percentile, and it compresses the tails — CPI 3.0 to 3.5 moves PS by "
    "0.11, while 0.0 to 0.5 moves it by 19.2. Without that, one outlier season "
    "would dominate the minutes-weighted team aggregates of Section 7. "
    "Production is then discounted for games missed by an availability factor "
    "concave in minutes, with a floor so an injured star is dampened rather "
    "than erased.", 0, 0)])
equation(doc, EQ_UNICODE[6], 6, "eq6")
equation(doc, EQ_UNICODE[7], 7, "eq7")

subsection(doc, "3.2 The cost model")
rich(doc, [(
    "Let P be payroll, τ the season's tax threshold, ω the bracket "
    "width and (r₁, r₂, …) the marginal rates. The tax is "
    "piecewise-linear and convex in payroll:", 0, 0)])
equation(doc, EQ_UNICODE[8], 8, "eq8")
rich(doc, [(
    "Under the 2017 CBA (through 2022–23) ω = $5M with r = (1.50, "
    "1.75, 2.50, 3.25) and a flat +1.00 repeater surcharge; under the 2023 CBA "
    "(from 2025–26, ω indexed to cap growth) r = (1.00, 1.25, 3.50, "
    "4.75) standard and (3.00, 3.25, 5.50, 6.75) repeater, each bracket past "
    "the fourth adding 0.50. Equation (8) is convex and strictly increasing on "
    "P > τ, which is exactly what makes marginal payroll dollars unequal "
    "across teams. Total expenditure, the multiplier κ and each player's "
    "cost index follow; the index is clipped to prevent degenerate ratios.",
    0, 0)])
equation(doc, EQ_UNICODE[9], 9, "eq9")

subsection(doc, "3.3 R-Value")
rich(doc, [(
    "Player R-Value divides availability-weighted production by a dampened "
    "function of the cost index, normalised so the league mean is exactly 100. "
    "It is an index: unbounded above, bounded below by zero. The team analogue "
    "divides minute-weighted production by total expenditure, also normalised "
    "to a league mean of 100.", 0, 0)])
equation(doc, EQ_UNICODE[10], 10, "eq10")

subsection(doc, "3.4 Choice of the cost exponent")
rich(doc, [(
    "The exponent α sets how sharply thrift is rewarded and is the "
    "model's most consequential free parameter. At α = 0, R-Value "
    "collapses to WPS: a production ranking correlating positively with salary "
    "(ρ = +0.525). At α = 1 — naive division by cost share "
    "— it loses essentially all production signal "
    "(ρ(R, WPS) = −0.03) and becomes a salary inverse "
    "(ρ(R, salary) = −0.843); there the league's highest R-Value "
    "belongs to a player with 51 WPS in 1,100 minutes.", 0, 0)])
rich(doc, [(
    "Figure 1 traces the trade-off. The curves cross zero at different points: "
    "residual salary dependence vanishes near α ≈ 0.25, while "
    "production signal is substantially retained at α = 0.35 "
    "(ρ = +0.68). We adopt 0.35, just past salary neutrality, leaning "
    "modestly toward bargains while keeping roughly two-thirds of the "
    "production ordering. Any choice in [0.25, 0.40] is defensible; we report "
    "sensitivity rather than claim a uniquely correct value.", 0, 0)])
figure(doc, "figures/fig3_alpha.png",
       "Figure 1. |Sensitivity of R-Value to the cost exponent α, "
       "2025–26 qualified players. Increasing α monotonically trades "
       "production signal for salary neutrality. The shaded band marks the "
       "defensible range; residual salary dependence crosses zero near "
       "α ≈ 0.25.", width=3.9)

# --- 4 data
section(doc, "4. Data")
rich(doc, [(
    "Player statistics come from the NBA Stats API. Salary and contract "
    "records are reconstructed from public salary archives, supplemented by "
    "individual player-page histories where re-signings purged earlier rows, "
    "and validated against independently published per-team payroll aggregates "
    "for all thirty teams in every season.", 0, 0)])
rich(doc, [(
    "The sample covers six seasons: 2018–19 and 2021–22 through "
    "2025–26. The 2019–20 and 2020–21 seasons are excluded by "
    "construction — the former resumed in a bubble with teams playing "
    "unequal numbers of games, breaking the availability factor; the latter "
    "ran 72 games with tax obligations pro-rated at settlement, breaking "
    "Equation (8). Both would need season-specific corrections to each half of "
    "the model, and exclusion is cleaner than adjustment. Pooled, the "
    "qualified pool holds 2,216 player-seasons; the most recent season holds "
    "582 players.", 0, 0)])

# --- 5 calibration
section(doc, "5. Calibration and Identifiability")
rich(doc, [(
    "Weights maximise an equally weighted blend of two outcome criteria "
    "averaged over seasons: recall@15, the share of a season's fifteen "
    "All-NBA selections appearing in the top fifteen eligible players by WPS; "
    "and the Spearman correlation between minutes-weighted team performance "
    "and regular-season wins.", 0, 0)])
equation(doc, EQ_UNICODE[11], 11, "eq11")
rich(doc, [(
    "J is optimised by grid search over the simplex. A two-stage search "
    "(coarse 0.10, refinement 0.05) returns w = (0.25, 0.15, 0.15, 0.15, 0.30) "
    "with J = 0.8694; an exhaustive uniform 0.05 grid returns "
    "w′ = (0.40, 0.05, 0.15, 0.20, 0.20) with J = 0.8699. They differ "
    "substantially in composition — box production and PIE swap about "
    "0.15 of weight — yet by 5 × 10⁻⁴ in objective. The "
    "surface is flat along the box–PIE direction and the weights are not "
    "uniquely identified. Section 6.3 shows why: those pillars correlate at "
    "0.88, so trading weight between them barely moves the composite. We "
    "report the two-stage solution for continuity with the submitted abstract, "
    "treating w as one point in a near-level set rather than a unique "
    "optimum.", 0, 0)])

# --- 6 validation
section(doc, "6. Validation")
subsection(doc, "6.1 Leave-one-season-out cross-validation")
rich(doc, [(
    "Every parameter here — five pillar weights and two title premiums "
    "— is fitted. Reporting accuracy on the seasons used to fit them "
    "would overstate performance, especially against benchmarks with no free "
    "parameters. We refit everything on five seasons and score the held-out "
    "sixth, rotating through all six.", 0, 0)])
table_block(doc,
    ["Held-out season", "recall@15", "ρ with wins", "Champion title rank"],
    [["2018–19", "0.800", "0.935", "1"],
     ["2021–22", "0.800", "0.882", "3"],
     ["2022–23", "0.733", "0.880", "6"],
     ["2023–24", "0.800", "0.926", "1"],
     ["2024–25", "0.800", "0.932", "3"],
     ["2025–26", "0.800", "0.927", "3"],
     ["Mean (out-of-sample)", "0.789", "0.914", "2.83 of 30"]],
    "Table 1. |Leave-one-season-out cross-validation. Every parameter is refit "
    "on the other five seasons before scoring the held-out one.",
    widths=[2.0, 1.4, 1.4, 1.7], bold_rows=(6,))
rich(doc, [(
    "Degradation is small. Against in-sample figures of 0.822 recall, "
    "ρ = 0.917 and a mean champion rank of 2.50, recall falls by 0.033 "
    "and the wins correlation by 0.003. Weight selection is stable — four "
    "of six folds pick an identical vector, and the offensive-impact weight is "
    "identical in all six.", 0, 0)])

subsection(doc, "6.2 Benchmark comparison")
table_block(doc,
    ["Metric", "recall@15", "ρ with wins"],
    [["R-Value performance core (cross-validated)", "0.789", "0.914"],
     ["PIE × minutes", "0.711", "—"],
     ["Raw plus-minus", "0.344", "—"],
     ["Estimated net rating", "0.233", "—"],
     ["Team net rating", "—", "0.952"],
     ["Payroll", "—", "0.417"]],
    "Table 2. |All-NBA recall@15 and team-win rank correlation, six-season "
    "means. R-Value is cross-validated; the benchmarks carry no fitted "
    "parameters, so their in-sample and out-of-sample figures coincide.",
    widths=[3.4, 1.5, 1.6], bold_rows=(0,))
rich(doc, [(
    "Team net rating predicts wins better than the performance core (0.952 "
    "against 0.914). That is expected, not a defeat: net rating is point "
    "differential, which is near-definitionally wins. It cannot rank "
    "individual players, price a contract, or be projected forward from signed "
    "contracts. R-Value does all three in one framework for 0.038 of rank "
    "correlation. Payroll alone predicts wins at ρ = 0.417 — the "
    "inefficiency the rest of this paper quantifies.", 0, 0)])

subsection(doc, "6.3 Spectral structure of the composite")
rich(doc, [(
    "Because the pillars are standardised, their correlation matrix C is real "
    "and symmetric, so the spectral theorem guarantees an orthonormal "
    "eigenbasis C = QΛQᵀ with real eigenvalues. This asks directly "
    "how much independent information the five carry. The eigenvalues are "
    "Λ = (2.586, 1.059, 0.736, 0.543, 0.076), explaining 51.7, 21.2, "
    "14.7, 10.9 and 1.5 percent of variance.", 0, 0)])
figure(doc, "figures/fig2_spectral.png",
       "Figure 2. |(a) Pillar correlation matrix, n = 2,216 qualified "
       "player-seasons pooled across six seasons. (b) Eigenvalue spectrum. The "
       "first component explains 51.7% of variance — well short of the "
       "collapse to a single dimension a redundant composite would show — "
       "but the fifth eigenvalue of 0.076 indicates a near-linear dependency "
       "among the five.", width=4.4)
rich(doc, [(
    "Three observations follow. The composite is genuinely multidimensional: a "
    "metric repackaging one underlying factor would put 80–90% of "
    "variance on PC1, and we observe 51.7%. Defensive impact is the orthogonal "
    "pillar — correlating 0.02 with box production, 0.09 with efficiency "
    "and 0.12 with PIE, and dominating PC2 at −0.87 — so defence "
    "occupies an axis the other four do not span, which justifies its weight "
    "despite unimpressive standalone predictive power. Less comfortably, box "
    "production and PIE correlate at 0.88 while jointly carrying 55% of the "
    "weight, and the small fifth eigenvalue confirms the resulting "
    "near-collinearity; by participation ratio the effective dimensionality is "
    "3.51 of 5.", 0, 0)])
rich(doc, [(
    "One result corroborates the fit independently. Writing v₁ for the "
    "leading eigenvector, cos ∠(w, v₁) = 0.966, or 15.0 degrees. The "
    "grid search of Section 5 optimised an outcome-based objective knowing "
    "nothing of the covariance structure, yet landed within fifteen degrees of "
    "the direction of maximum variance.", 0, 0)])

subsection(doc, "6.4 Pillar ablation")
table_block(doc,
    ["Pillar removed", "recall@15", "Δ recall", "ρ with wins",
     "Δ ρ"],
    [["— (all five)", "0.833", "—", "0.906", "—"],
     ["Box production", "0.778", "−0.056", "0.930", "+0.024"],
     ["Scoring efficiency", "0.833", "±0.000", "0.900", "−0.006"],
     ["Offensive impact", "0.844", "+0.011", "0.857", "−0.049"],
     ["Defensive impact", "0.833", "−0.000", "0.832", "−0.074"],
     ["PIE", "0.844", "+0.011", "0.885", "−0.021"]],
    "Table 3. |Pillar ablation. Each row refits the weights over the remaining "
    "four pillars, all six seasons. Deltas are relative to the full "
    "five-pillar model.",
    widths=[1.7, 1.2, 1.1, 1.3, 1.1])
rich(doc, [(
    "The pillars divide by function. Box production drives award prediction: "
    "removing it costs 0.056 of recall, the largest single loss. Defensive "
    "impact drives win prediction: removing it costs 0.074 of rank "
    "correlation, again the largest, consistent with its orthogonality above. "
    "Offensive impact contributes moderately to wins.", 0, 0)])
rich(doc, [(
    "Two results deserve emphasis because they are unflattering. Scoring "
    "efficiency contributes essentially nothing — dropping it changes "
    "recall by zero and the wins correlation by 0.006, despite a fitted weight "
    "of 0.15. And dropping PIE improves recall by 0.011 at a cost of 0.021 in "
    "correlation. With the 0.88 box–PIE correlation, this says the "
    "five-pillar specification is over-parameterised: a three- or four-pillar "
    "model on box production, defensive impact and offensive impact would "
    "likely perform comparably with fewer degrees of freedom. We report five "
    "pillars because that is what was pre-registered and cross-validated, and "
    "flag the reduction as the clearest direction for future work.", 0, 0)])

# --- 7 findings
section(doc, "7. Findings")
subsection(doc, "7.1 Championships are not bought efficiently")
figure(doc, "figures/fig1_champions.png",
       "Figure 3. |Team R-Value for all thirty teams across six seasons, "
       "champion highlighted. Five of six champions sit at or below the league "
       "average of 100. The 2021–22 Warriors won at an R-Value of 49 "
       "— the least efficient championship in the sample — while the "
       "2024–25 Thunder are the sole champion to win from near the top of "
       "the value distribution.", width=4.4)
rich(doc, [(
    "Figure 3 is the paper's central result. Across six seasons champions "
    "ranked 16th, 29th, 14th, 13th, 3rd and 14th of thirty in production per "
    "dollar. This is not noise about the mean: five of six sit at or below "
    "league-average efficiency, and the most efficient team in a given season "
    "is consistently not the one that wins.", 0, 0)])
rich(doc, [(
    "The 2021–22 Warriors are the limiting case, winning at a Team "
    "R-Value of 49 — under half the league average — on a $179M "
    "payroll carrying a $191M repeater tax: a $370M outlay, or $2.07 spent per "
    "$1.00 of payroll. The exception, the 2024–25 Thunder, won at 150.7 "
    "and a value rank of 3rd. The mechanism is instructive rather than "
    "contradictory: that roster ran on rookie-scale contracts whose extensions "
    "had not begun. Projecting the same franchise forward on signed contracts "
    "to 2026–27 gives a Team R-Value of 69.4, 29th of thirty, on a $234M "
    "payroll carrying $108M of tax. The value window is a transient state, not "
    "a strategy.", 0, 0)])

subsection(doc, "7.2 Rotation depth dominates star concentration")
rich(doc, [(
    "We define a title score combining team quality with two roster-shape "
    "terms, where TOP2 is the mean WPS of a team's two best players and ROT8 "
    "the minutes-weighted WPS of its eight most-played — the rotation "
    "playoff basketball compresses to.", 0, 0)])
equation(doc, EQ_UNICODE[12], 12, "eq12")
rich(doc, [(
    "Fitting (a, b) to minimise the champions' mean rank gives a = 0.2, "
    "b = 1.8: rotation quality is weighted roughly nine times star "
    "concentration. Under cross-validation the rotation premium falls in "
    "[1.8, 2.4] in every fold while the star premium is at or below 0.2 in "
    "five of six, so the ordering is robust even where the magnitudes are "
    "not.", 0, 0)])

subsection(doc, "7.3 The distribution of value")
rich(doc, [(
    "Across 2025–26's 582 players, R-Value is right-skewed at +1.04, with "
    "a median of 94.9 against a mean fixed at 100 by construction. Most "
    "contracts return below-average value per dollar while a minority of "
    "rookie-scale deals return multiples of it. We caution against reading "
    "this as market inefficiency: the asymmetry is partly structural, since "
    "the cost multiplier in Equation (10) is bounded below by 0.49 but reaches "
    "3.12 above, and the far right tail holds very low-minute players whose "
    "WPS is itself unstable. Reported player rankings therefore apply a "
    "minutes floor.", 0, 0)])

# --- 8 limitations
section(doc, "8. Limitations")
for head, body in [
    ("Exclusion of two seasons.",
     " The window spans eight years but six seasons, and inference about the "
     "2023 CBA rests on fewer still, since its tax schedule binds only from "
     "2025–26."),
    ("Small champion sample.",
     " The title premiums (a, b) are fitted to six champions; "
     "cross-validation supports the direction but not the magnitudes."),
    ("Over-parameterisation.",
     " Section 6.4 shows two of five pillars contribute little beyond the "
     "others, and Section 5 shows the objective does not uniquely identify w."),
    ("Population-relative normalisation.",
     " Because the z-scores, the cost index and the final index are computed "
     "against league aggregates, the relative ranking of two players depends "
     "on the rest of the league. R-Value violates independence of irrelevant "
     "alternatives [7], and cross-season comparisons are made against each "
     "season's own population."),
    ("Salary reconstruction.",
     " Historical contract archives purge superseded deals. Coverage is "
     "restored via player-page histories and validated against team "
     "aggregates, but a few departed role players carry imputed "
     "minimum-scale salaries.")]:
    rich(doc, [(head, 1, 0), (body, 0, 0)], after=7)

# --- 9 conclusion
section(doc, "9. Conclusion")
rich(doc, [(
    "R-Value prices production against what it actually costs a franchise, "
    "using the luxury-tax schedule in force each season rather than nominal "
    "salary. Cross-validated, its performance core beats the strongest public "
    "benchmark we tested at recovering All-NBA selections while staying "
    "competitive at predicting wins.", 0, 0)])
rich(doc, [(
    "The empirical finding is that cost-efficiency and contention are largely "
    "separate axes. The rosters extracting the most production per dollar are "
    "rarely the ones that win titles; teams instead convert brief windows of "
    "rookie-scale surplus into contention by spending through them, accepting "
    "severe inefficiency in the process. For a league whose newest CBA was "
    "written to make that strategy harder, the relevant question is not "
    "whether efficient teams win, but how long a front office can hold a value "
    "window open before it must choose to close it.", 0, 0)])

# --- references
section(doc, "References")
refs = [
    "[1] Hollinger, J. (2004). Pro Basketball Forecast: 2004–05. "
    "Washington, DC: Potomac Books.",
    "[2] Oliver, D. (2004). Basketball on Paper: Rules and Tools for "
    "Performance Analysis. Washington, DC: Potomac Books.",
    "[3] Kubatko, J., Oliver, D., Pelton, K., & Rosenbaum, D. T. (2007). A "
    "Starting Point for Analyzing Basketball Statistics. Journal of "
    "Quantitative Analysis in Sports, 3(3).",
    "[4] Sill, J. (2010). Improved NBA Adjusted +/− Using Regularization "
    "and Out-of-Sample Testing. MIT Sloan Sports Analytics Conference.",
    "[5] Lewis, M. (2003). Moneyball: The Art of Winning an Unfair Game. New "
    "York: W. W. Norton.",
    "[6] OECD & European Commission Joint Research Centre (2008). Handbook on "
    "Constructing Composite Indicators: Methodology and User Guide. Paris: "
    "OECD Publishing.",
    "[7] Arrow, K. J. (1951). Social Choice and Individual Values. New York: "
    "John Wiley & Sons.",
]
for r in refs:
    rich(doc, [(r, 0, 0)], after=5)

# --- appendix
section(doc, "Appendix: Reproducibility")
rich(doc, [(
    "All code, derived data and figure-generating scripts are available at "
    "https://github.com/Shreyas23x/r-value under an MIT license. The analysis "
    "dataset — per-player pillar scores, composite indices, salaries, "
    "cost indices and R-Values for every season — is committed in "
    "output/. Raw upstream pages are not redistributed but regenerate "
    "automatically on first run. Entry points: backtest.py (calibration and "
    "backtest), crossval.py (Table 1), paper_analysis.py (Table 3 and Figures "
    "1–2), predict.py (forward projections).", 0, 0)])

OUT = os.environ.get("RV_OUT", "R-Value_SSAC_full_paper.docx")
doc.save(OUT)
print(f"saved paper/{OUT}")

# ---------------------------------------------------- native Word equations
def build_native_equations(path):
    """Replace each @@EQn@@ marker with a real OMML equation via Word."""
    import win32com.client as win32
    # DispatchEx forces a private instance: Dispatch would attach to any Word
    # already running, and a modal dialog there blocks every COM call.
    word = win32.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0          # wdAlertsNone - never block on a dialog
    word.AutomationSecurity = 3     # msoAutomationSecurityForceDisable
    doc = word.Documents.Open(os.path.abspath(path))
    made = 0
    try:
        for marker, umath in EQUATIONS.items():
            rng = doc.Content
            f = rng.Find
            f.ClearFormatting()
            f.Text = marker
            f.Forward = True
            f.Wrap = 0           # wdFindStop
            f.MatchCase = True
            if f.Execute():
                rng.Text = umath
                doc.OMaths.Add(rng)
                doc.OMaths(doc.OMaths.Count).BuildUp()
                made += 1
            else:
                print(f"  WARNING: marker {marker} not found")
        doc.Save()
    finally:
        doc.Close(False)
        word.Quit()
    print(f"converted {made}/{len(EQUATIONS)} equations to native OMML")


if __name__ == "__main__":
    build_native_equations(OUT)

