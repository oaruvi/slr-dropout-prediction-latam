"""Recompute the results reported in the review from the coded data.

Usage:  python reproduce_results.py
Reads   ../04_Coded_Dataset/coded_dataset.csv, problem_definition.csv and reported_performance.csv
Writes  outputs/frequencies.csv, by_period.csv, sensitivity_recomputed.csv, performance_summary.csv,
        dropout_share.csv and by_country.csv
Only the Python standard library (3.9 or later) is required.
"""
import csv
import statistics as st
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "04_Coded_Dataset"
OUT = HERE / "outputs"
OUT.mkdir(exist_ok=True)


def read(name):
    with open(DATA / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def rnd(x, d=1):
    """Round half up, as in the article."""
    return str(Decimal(str(round(x, 9))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))


def pct(k, n):
    return rnd(100 * k / n)


def mid(text):
    """Number, or midpoint of a range such as 88.4-93.7. '>99' counts as 99. Empty: None."""
    if not text:
        return None
    return st.mean(float(x) for x in text.replace(">", "").split("-"))


rows = read("coded_dataset.csv")
DEF = {r["Study ID"]: r for r in read("problem_definition.csv")}
PERF = {r["Study ID"]: r for r in read("reported_performance.csv")}
assert {r["Study ID"] for r in rows} == set(DEF) == set(PERF)
TRAINING_ONLY = {"ART143_SCP"}  # reports only training accuracy; left out of the performance summary
MEASURES = ["Accuracy (%)", "AUC-ROC", "F1-score", "Recall"]
for r in rows:
    i = r["Study ID"]
    r["metrics"] = {m.strip() for m in r["Metrics reported"].split(",")}
    r["period"] = "2020-2022" if int(r["Year"]) <= 2022 else "2023-2026"
    r["Dropout definition"] = DEF[i]["Dropout definition"]
    r["Prediction moment"] = DEF[i]["Prediction moment"]
    share = PERF[i]["Dropouts in the dataset (%)"]
    r["share"] = None if share == "Not reported" else float(share)
    r["perf"] = {m: None if i in TRAINING_ONLY else mid(PERF[i][m]) for m in MEASURES}
n = len(rows)


def write(name, lines):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(lines)


# ---------------------------------------------------------------- 1. frequencies of every coded variable
SINGLE = ["Year", "Country of the dataset", "Publication type (from bibliographic record)", "Dropout definition",
          "Prediction moment", "Data source", "Leading predictor dimension (verified)", "Best-performing model",
          "Sequential model", "Validation strategy", "Probability calibration", "Class imbalance treatment",
          "Generative balancing", "Explanation method", "Fairness analysis", "Early warning system",
          "Dashboard or platform", "Operational deployment", "Evaluation of an intervention", "Delivery mode",
          "Ethics review", "Informed consent", "Anonymization", "Data-protection regulation cited",
          "Data availability", "Code availability"]
lines = [["variable", "category", "studies", "percent"]]
for v in SINGLE:
    for cat, k in sorted(Counter(r[v] for r in rows).items(), key=lambda x: (-x[1], x[0])):
        lines.append([v, cat, k, pct(k, n)])
for m, k in sorted(Counter(m for r in rows for m in r["metrics"]).items(), key=lambda x: (-x[1], x[0])):
    lines.append(["Metrics reported (multiple per study)", m, k, pct(k, n)])
write("frequencies.csv", lines)

# ---------------------------------------------------------------- 2. indicators used in the text
def stated(r):
    return r["Dropout definition"] not in ("Not found", "General definition only")


def moment(r):
    return r["Prediction moment"] not in ("Not found", "Partly described")


def treated(r):
    return r["Class imbalance treatment"] != "None reported"


INDICATORS = {
    "SIS only": lambda r: r["Data source"] == "Student information system only",
    "Several data sources": lambda r: r["Data source"] == "Multiple sources",
    "Dropout rule stated": stated,
    "Prediction moment stated": moment,
    "Dropout rule and prediction moment stated": lambda r: stated(r) and moment(r),
    "Random forest best": lambda r: r["Best-performing model"] == "Random forest",
    "Boosting best": lambda r: r["Best-performing model"] == "Gradient boosting",
    "Random forest or boosting best": lambda r: r["Best-performing model"] in ("Random forest", "Gradient boosting"),
    "Decision tree best": lambda r: r["Best-performing model"] == "Decision tree",
    "No imbalance treatment": lambda r: not treated(r),
    "Imbalance treatment": treated,
    "Accuracy": lambda r: "Accuracy" in r["metrics"],
    "Accuracy only": lambda r: r["metrics"] == {"Accuracy"},
    "Recall": lambda r: "Recall" in r["metrics"],
    "Precision": lambda r: "Precision" in r["metrics"],
    "F1-score": lambda r: "F1" in r["metrics"],
    "AUC-ROC": lambda r: "AUC-ROC" in r["metrics"],
    "PR-AUC": lambda r: "PR-AUC" in r["metrics"],
    "Neither AUC-ROC nor PR-AUC": lambda r: not r["metrics"] & {"AUC-ROC", "PR-AUC"},
    "Calibration": lambda r: r["Probability calibration"] == "Yes",
    "Later or held-out cohorts": lambda r: r["Validation strategy"] == "Temporal",
    "SHAP or LIME": lambda r: r["Explanation method"] in ("SHAP", "LIME"),
    "Fairness analysis (yes)": lambda r: r["Fairness analysis"] == "Yes",
    "Early warning system, dashboard or platform": lambda r: "Yes" in (r["Early warning system"], r["Dashboard or platform"]),
    "Operational deployment": lambda r: r["Operational deployment"] == "Yes",
    "Intervention evaluated": lambda r: r["Evaluation of an intervention"] == "Yes",
    "Ethics approval or exemption": lambda r: r["Ethics review"] != "Not reported",
    "Informed consent": lambda r: r["Informed consent"] == "Yes",
    "Anonymization": lambda r: r["Anonymization"] == "Reported",
    "Regulation cited": lambda r: r["Data-protection regulation cited"] != "Not reported",
    "Public data source": lambda r: r["Data availability"] == "Public source",
    "Public code": lambda r: r["Code availability"] == "Public",
}


def median_accuracy(group):
    v = [r["perf"]["Accuracy (%)"] for r in group if r["perf"]["Accuracy (%)"] is not None]
    return f"{rnd(st.median(v))} ({len(v)} studies)"


def table(groups, name):
    lines = [["indicator"] + [f"{g_name} (n = {len(g)})" for g_name, g in groups]]
    for ind, fn in INDICATORS.items():
        lines.append([ind] + [f"{sum(map(fn, g))} ({pct(sum(map(fn, g)), len(g))}%)" for _, g in groups])
    lines.append(["Median accuracy, % (not pooled)"] + [median_accuracy(g) for _, g in groups])
    write(name, lines)


# ---------------------------------------------------------------- 3. comparison by period
table([("All", rows)] + [(p, [r for r in rows if r["period"] == p]) for p in ("2020-2022", "2023-2026")], "by_period.csv")

# ---------------------------------------------------------------- 4. sensitivity analyses S1-S3
TEAM = {"ART67_SCP", "ART226_SCP"}                     # co-authored by the review team
DISCUSSED = {"ART64_SCP", "ART323_WOS", "ART251_SCP"}  # book chapter, dropout intention, case discussed during verification
table([("Main analysis", rows),
       ("S1: without team co-authored studies", [r for r in rows if r["Study ID"] not in TEAM]),
       ("S2: without studies whose eligibility required discussion", [r for r in rows if r["Study ID"] not in DISCUSSED]),
       ("S3: journal articles only", [r for r in rows if r["Publication type (from bibliographic record)"] == "Journal article"])],
      "sensitivity_recomputed.csv")

# ---------------------------------------------------------------- 5. reported performance (descriptive, not pooled)
lines = [["measure", "studies", "median", "first quartile", "third quartile", "minimum", "maximum"]]
for m in MEASURES:
    v = [r["perf"][m] for r in rows if r["perf"][m] is not None]
    q = st.quantiles(v, n=4, method="inclusive")
    lines.append([m, len(v)] + [rnd(x, 1 if "%" in m else 2) for x in (st.median(v), q[0], q[2], min(v), max(v))])
write("performance_summary.csv", lines)

# ---------------------------------------------------------------- 6. proportion of dropouts and imbalance treatment
lines = [["dropouts in the dataset", "studies", "with treatment"]]
for label, lo, hi in (("Below 10%", 0, 10), ("10-20%", 10, 20), ("20-40%", 20, 40), ("Above 50%", 50, 101)):
    g = [r for r in rows if r["share"] is not None and lo <= r["share"] < hi]
    lines.append([label, len(g), sum(map(treated, g))])
g = [r for r in rows if r["share"] is None]
lines += [["Not reported", len(g), sum(map(treated, g))], ["All studies", n, sum(map(treated, rows))]]
assert sum(x[1] for x in lines[1:-1]) == n
write("dropout_share.csv", lines)

# ---------------------------------------------------------------- 7. characteristics by country
COLUMNS = ["Several data sources", "Dropout rule stated", "Prediction moment stated", "Imbalance treatment", "AUC-ROC",
           "Later or held-out cohorts", "Ethics approval or exemption"]
MAIN = ["Brazil", "Peru", "Mexico", "Chile", "Ecuador", "Colombia"]
groups = [(c, [r for r in rows if r["Country of the dataset"] == c]) for c in MAIN]
groups += [("Other or several", [r for r in rows if r["Country of the dataset"] not in MAIN]), ("All studies", rows)]
write("by_country.csv", [["country", "studies"] + COLUMNS + ["Median accuracy, % (not pooled)"]] +
      [[c, len(g)] + [sum(map(INDICATORS[k], g)) for k in COLUMNS] + [median_accuracy(g)] for c, g in groups])

print(f"{n} studies; results written to {OUT}")
