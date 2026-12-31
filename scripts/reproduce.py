#!/usr/bin/env python3
"""Recompute the statistical-reporting audit of three lifeguard research papers.

Usage:
  python3 scripts/reproduce.py
  python3 scripts/reproduce.py --figures

Checks pass when the recomputed results match the findings described in README.md,
including the presence of the reported inconsistencies.
"""
import argparse
import hashlib
import itertools
import json
import math
import re
import sqlite3
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "outputs"
FIG = ROOT / "figures"

checks = []


def check(name, condition):
    checks.append({"name": name, "passed": bool(condition)})
    if not condition:
        print(f"FAIL: {name}", file=sys.stderr)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iv(x):
    x = str(x)
    h = 0.5 * 10 ** (-len(x.split(".")[1])) if "." in x else 0.5
    return float(x) - h, float(x) + h


def overlap(a, b):
    return max(a[0], b[0]) <= min(a[1], b[1]) + 1e-10


def compatible(v, reported):
    a, b = iv(reported)
    return a - 1e-10 <= float(v) <= b + 1e-10


def eta(f, d1, d2):
    return f * d1 / (f * d1 + d2)


def fp(f, d1, d2):
    return float(stats.f.sf(f, d1, d2))


def tp(t, df):
    return float(2 * stats.t.sf(abs(t), df))


def rp(r, n):
    df = n - 2
    return tp(r * math.sqrt(df / (1 - r * r)), df)


def pcheck(lo, hi, rep):
    op, v = rep.split()
    if op == "<":
        return lo < float(v)
    if op == ">":
        return hi > float(v)
    if op == "=":
        a, b = iv(v)
        if float(v) == 0:
            a = 0
        return overlap((lo, hi), (a, b))
    raise ValueError(rep)


def rnd(x, k=10):
    if isinstance(x, dict):
        return {str(a): rnd(b, k) for a, b in x.items()}
    if isinstance(x, (list, tuple)):
        return [rnd(a, k) for a in x]
    if isinstance(x, (float, np.floating)):
        return round(float(x), k)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def verify_sources():
    sources = json.loads((DATA / "sources.json").read_text())
    for name, meta in sources.items():
        path = DATA / name
        if not path.exists():
            req = urllib.request.Request(meta["url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                path.write_bytes(r.read())
        check(f"source SHA-256: {name}", sha(path) == meta["sha256"])
    if not all(c["passed"] for c in checks):
        sys.exit(1)


def normalize(s):
    s = s.replace("\u2212", "-").replace("\u2013", "-").replace("\u00ad", "")
    s = re.sub(r"-\s*\n\s*", "", s)
    return re.sub(r"[\s\u200b]+", "", s).lower()


def pdf_text(name, page):
    s = subprocess.run(
        ["pdftotext", "-f", str(page), "-l", str(page), str(DATA / name), "-"],
        check=True, stdout=subprocess.PIPE, text=True, stderr=subprocess.DEVNULL,
    ).stdout
    return normalize(s)


def verify_printed_values():
    snippets = {
        ("acp_accepted.pdf", 6): ["111", "reasoning ability (r = .133, p > .05)", "reasoning ability (r = .133, p < .05)"],
        ("acp_accepted.pdf", 9): [
            "covariate for all analyses",
            "F(1, 25) = 56.278",
            "M overall performance = 15.21, SD = 1.76",
            "M = 10.143, SD = 1.43; p < .001, d = 1.418",
            "F(10, 250) = 12.605", "F(2, 50) = 763.231",
        ],
        ("acp_accepted.pdf", 10): [
            "F(10, 260) = 3.806", "F(2, 52) = 26.774",
            "F(20, 520) = 5.516", "cant three-way WMC", "= 2.390, p < .001",
            "d = 0.339", "F(1, 25) = 6.005",
            "(2, 50) = 2.527", "(10, 250) = 1.666, p > .05",
            "(20, 500) = 1.510",
        ],
        ("ejop.pdf", 7): [
            "3795 (540)", "(M = 3781",
        ],
        ("ejop.pdf", 6): [
            "F(2, 48) = 3.295, p = .046",
            "12 hazards", "11 hazards", "15 hazards",
        ],
        ("ejop.pdf", 9): [".986", ".197"],
        ("ssci.pdf", 4): ["MATLAB", "permutation", "10,000 permutations"],
        ("ssci.pdf", 5): ["t(15) = − 1.99, pFDR = 0.02", "t(15) = 2.88"],
        ("ssci.pdf", 6): ["3.72, pFDR = 0.003", "2.79, pFDR = 0.047",
                         "2.07, pFDR = 0.026", "1.75, pFDR = 0.046", "1.74, pFDR = 0.044"],
        ("ssci.pdf", 7): ["2.48", "2.19"],
    }
    cache = {}
    for key, items in snippets.items():
        cache[key] = pdf_text(*key)
        for item in items:
            check(f"printed value {key[0]} PDF p{key[1]}: {item}", normalize(item) in cache[key])


def cohen(m1, s1, m2, s2, n1=14, n2=14):
    def calc(a, b, c, d):
        return abs(a - c) / math.sqrt(((n1 - 1) * b * b + (n2 - 1) * d * d) / (n1 + n2 - 2))
    vals = [calc(*v) for v in itertools.product(iv(m1), iv(s1), iv(m2), iv(s2))]
    return calc(*map(float, (m1, s1, m2, s2))), [min(vals), max(vals)]


def acp():
    n = 111
    tests = []
    correlations = [
        ("detection-experience", ".804", "< .001"),
        ("detection-WMC", ".532", "< .001"),
        ("detection-planning", ".258", "< .01"),
        ("detection-reasoning", ".133", "> .05"),
        ("experience-WMC", ".485", "< .001"),
        ("experience-planning", ".234", "< .05"),
        ("experience-reasoning", ".133", "< .05"),
    ]
    for label, r, p in correlations:
        a, b = iv(r)
        lo, hi = rp(b, n), rp(a, n)
        tests.append(dict(label=label, test=f"r={r}, n={n}", reported_p=p,
                          p=rp(float(r), n), p_range=[lo, hi], p_ok=pcheck(lo, hi, p)))
    regression_f = [
        ("regression step 1", 1, 109, "199.632", "= .000", None),
        ("regression change", 3, 106, "3.942", "= .010", None),
    ]
    regression_t = [
        ("step 1 experience", "14.129", 109, "= .000"),
        ("step 2 experience", "10.250", 106, "= .000"),
        ("WMC", "3.108", 106, "= .002"),
        ("planning", "1.707", 106, "= .091"),
        ("reasoning", ".250", 106, "= .803"),
    ]
    for label, t, df, p in regression_t:
        a, b = iv(t)
        lo, hi = tp(b, df), tp(a, df)
        tests.append(dict(label=label, test=f"t({df})={t}", reported_p=p, p=tp(float(t), df),
                          p_range=[lo, hi], p_ok=pcheck(lo, hi, p)))

    exp2 = [
        ("WMC main", 1, 25, "56.278", "< .001", ".692"),
        ("time main", 10, 250, "12.605", "< .001", ".335"),
        ("bather main", 2, 50, "763.231", "< .001", ".968"),
        ("WMC x time", 10, 260, "3.806", "< .001", ".128"),
        ("WMC x bather", 2, 52, "26.774", "< .001", ".507"),
        ("time x bather", 20, 520, "5.516", "< .001", ".175"),
        ("three-way", 20, 520, "2.390", "< .001", ".084"),
        ("covariate between", 1, 25, "6.005", "< .05", ".194"),
        ("covariate x bather", 2, 50, "2.527", "> .05", ".092"),
        ("covariate x time", 10, 250, "1.666", "> .05", ".031"),
        ("covariate x three-way", 20, 500, "1.510", "> .05", ".057"),
    ]
    exp_rows = []
    participants = 14 + 14
    for group, rows in (("regression", regression_f), ("experiment 2", exp2)):
        for label, d1, d2, f, p, e in rows:
            a, b = iv(f)
            lo, hi = fp(b, d1, d2), fp(a, d1, d2)
            row = dict(label=label, test=f"F({d1},{d2})={f}", df1=d1, df2=d2,
                       F=float(f), reported_p=p, p=fp(float(f), d1, d2),
                       p_range=[lo, hi], p_ok=pcheck(lo, hi, p))
            if e is not None:
                adjusted = d1 * (participants - 2 - 1)
                row.update(
                    reported_eta=e, eta=eta(float(f), d1, d2),
                    eta_range=[eta(a, d1, d2), eta(b, d1, d2)],
                    eta_ok=overlap((eta(a, d1, d2), eta(b, d1, d2)), iv(e)),
                    residual_df_per_numerator_df=d2 / d1,
                    covariate_adjusted_df2=adjusted,
                    eta_with_covariate_adjusted_df=eta(float(f), d1, adjusted),
                    p_with_covariate_adjusted_df=fp(float(f), d1, adjusted),
                )
                exp_rows.append(row)
            tests.append(row.copy())

    r = .133
    tc = float(stats.t.ppf(.975, n - 2))
    required_n = next(k for k in range(3, 10000) if rp(r, k) < .05)
    a1 = dict(
        r=r, n=n, df=n - 2, reported="p < .05",
        two_tailed=rp(r, n), one_tailed=rp(r, n) / 2,
        rounding_range=[rp(iv(".133")[1], n), rp(iv(".133")[0], n)],
        critical_r_two_tailed=tc / math.sqrt(tc * tc + n - 2),
        minimum_n_for_two_tailed_significance=required_n,
    )

    d, dr = cohen("15.21", "1.76", "10.143", "1.43")
    d16, d16r = cohen("9.29", ".83", "9.00", ".88")
    conv = 2 * math.sqrt(56.278 / participants)
    a2 = dict(
        high_mean=15.21, high_sd=1.76, low_mean=10.143, low_sd=1.43,
        group_sizes=[14, 14], reported_d=1.418,
        pooled_sd=math.sqrt((1.76 ** 2 + 1.43 ** 2) / 2),
        d_from_means_sds=d, d_rounding_range=dr,
        d_from_F=conv, half_d_from_F=conv / 2,
        half_d_from_means_sds=d / 2,
        ratio_to_d_from_F=1.418 / conv,
        other_between_group_d=dict(condition="16 bathers", reported=.339,
                                   calculated=d16, rounding_range=d16r),
    )

    e3 = next(x for x in exp_rows if x["label"] == "covariate x time")
    sphericity = [eta(1.666, 10 * eps, 250 * eps) for eps in (1, .9, .75, .5)]
    a3 = dict(
        reported_f="F(10,250)=1.666", reported_eta=.031, calculated_eta=e3["eta"],
        eta_rounding_range=e3["eta_range"], half_calculated_eta=e3["eta"] / 2,
        calculated_p=e3["p"], sphericity_invariance=sphericity,
    )

    unexpected = [x for x in exp_rows if x["df2"] != x["covariate_adjusted_df2"]]
    within = []
    for label, m2, s2, rep in [
        ("16 vs 32 bathers", "2.32", "1.72", "6.772"),
        ("16 vs 48 bathers", "1.21", "1.13", "7.87"),
    ]:
        v, vr = cohen("9.14", ".85", m2, s2, 28, 28)
        within.append(dict(label=label, reported_d=float(rep), d_average_variance=v,
                           rounding_range=vr, implied_denominator=(9.14 - float(m2)) / float(rep)))

    summary = dict(
        tests=len(tests), correlations=len(correlations), regression_t=len(regression_t),
        regression_f=len(regression_f), experiment2_f=len(exp2),
        inconsistent_p=[x["label"] for x in tests if not x["p_ok"]],
        experiment2_eta_consistent=sum(x["eta_ok"] for x in exp_rows),
    )
    check("ACP: 25 tests, only experience-reasoning p inconsistent",
          len(tests) == 25 and summary["inconsistent_p"] == ["experience-reasoning"])
    check("ACP A1: one- and two-tailed p remain above .05 under rounding",
          a1["rounding_range"][0] / 2 > .05 and compatible(a1["two_tailed"], ".16405")
          and compatible(a1["one_tailed"], ".08203"))
    check("ACP A2: descriptive and F-based d differ from reported d",
          not overlap(dr, iv("1.418")) and compatible(d, "3.15994")
          and compatible(conv, "2.83544") and compatible(conv / 2, "1.418")
          and overlap(d16r, iv(".339")))
    check("ACP A3: partial eta squared is approximately reported twice over",
          not overlap(e3["eta_range"], iv(".031")) and compatible(e3["eta"], ".062477")
          and all(abs(v - e3["eta"]) < 1e-12 for v in sphericity))
    check("ACP: ten of eleven Experiment 2 partial eta-squared values agree",
          summary["experiment2_eta_consistent"] == 10)
    check("ACP A4: four interactions use N-2 and seven tests use N-3",
          len(unexpected) == 4
          and all(x["residual_df_per_numerator_df"] == participants - 2 for x in unexpected)
          and all(x["p_with_covariate_adjusted_df"] < .001 for x in unexpected))
    check("ACP participant counts", 36 + 75 == n and sum([45, 4, 6, 23, 21, 12]) == n)

    return dict(
        summary=summary, A1_correlation=a1, A2_cohens_d=a2, A3_partial_eta=a3,
        A4_degrees_of_freedom=dict(participants=participants, unadjusted_residual_df=participants - 2,
                                  adjusted_residual_df=participants - 3,
                                  interactions=unexpected,
                                  adjusted_test_count=len(exp_rows) - len(unexpected)),
        within_participant_d=within, tests=tests, experiment2=exp_rows,
    )


def rm1(y):
    y = np.asarray(y, dtype=float)
    n, k = y.shape
    ss = n * np.sum((y.mean(0) - y.mean()) ** 2)
    se = np.sum((y - y.mean(0) - y.mean(1, keepdims=True) + y.mean()) ** 2)
    d1, d2 = k - 1, (n - 1) * (k - 1)
    f = (ss / d1) / (se / d2)
    err = se / d2
    t = (y[:, 1].mean() - y[:, 2].mean()) / math.sqrt(2 * err / n)
    return dict(F=float(f), df=[d1, d2], p=fp(f, d1, d2), eta=float(ss / (ss + se)),
                pooled_posthoc_t=float(t),
                pooled_posthoc_bonferroni_p=float(min(1, 3 * tp(t, d2))))


def load_jasp():
    with zipfile.ZipFile(DATA / "osf_data_0.jasp") as z, tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "internal.sqlite"
        path.write_bytes(z.read("internal.sqlite"))
        c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            cols = pd.read_sql("select * from Columns", c)
            raw = pd.read_sql("select * from DataSet_1", c)
        finally:
            c.close()
        saved = json.loads(z.read("resources/13/jaspResults.json"))
    j = pd.DataFrame(index=raw.index)
    for _, r in cols.iterrows():
        keys = []
        for prefix in (f"Column_{int(r['id'])}_", f"Column_{int(r['colIdx']) + 1}_"):
            keys = [k for k in raw.columns if k.startswith(prefix)]
            if keys:
                break
        if keys:
            s = raw[keys[0]].copy()
            for k in keys[1:]:
                s = s.fillna(raw[k])
            j[r["name"]] = s
    return j, saved


def find_tables(o, title):
    found = []
    if isinstance(o, dict):
        if o.get("data") is not None and o.get("title") == title:
            found.append(o)
        for k, v in o.items():
            if k != "data" or isinstance(v, dict):
                found.extend(find_tables(v, title))
    elif isinstance(o, list):
        for v in o:
            found.extend(find_tables(v, title))
    return found


def decode(vals, denoms):
    out = []
    for v, den in zip(vals, denoms):
        k = [q for q in range(den + 1) if abs(100 * q / den - v) <= .050001]
        out.append(k[0] if len(k) == 1 else None)
    return out


def ejop():
    d = pd.read_excel(DATA / "osf_codebook_0.xlsx", sheet_name="Data summary sheet")
    j, saved = load_jasp()
    segments = {35: [12, 12, 11], 45: [15, 15, 15]}
    records = []
    for i, row in d.iterrows():
        rec = dict(excel_row=i + 2, id=str(row.iloc[0]))
        for cond, ci, pi, si in [("10:20", 39, 41, 43), ("natural", 40, 42, 46)]:
            count = int(row.iloc[ci])
            pct = float(row.iloc[pi])
            dens = [v for v in (35, 45) if abs(100 * count / v - pct) < .050001]
            check(f"EJOP overall percentage {rec['id']} {cond}", len(dens) == 1)
            den = dens[0]
            other = 45 if den == 35 else 35
            seg = row.iloc[si:si + 3].astype(float).tolist()
            dec = decode(seg, segments[den])
            alt = decode(seg, segments[other])
            total = None if None in dec else sum(dec)
            rec[cond] = dict(count=count, percentage=pct, video_hazards=den,
                             segment_percentages=seg, reconstructed_segment_counts=dec,
                             reconstructed_sum=total, consistent=total == count,
                             other_video_hazards=other, reconstructed_with_other_video=alt,
                             sum_with_other_video=None if None in alt else sum(alt))
        records.append(rec)

    mismatched = [r for r in records if not (r["10:20"]["consistent"] and r["natural"]["consistent"])]
    nbad = sum(not r[c]["consistent"] for r in records for c in ("10:20", "natural"))
    by_id = {r["id"]: r for r in records}

    y = d.iloc[:, 43:46].to_numpy(float)
    swapped = d.copy()
    swap_ids = []
    for r in mismatched:
        a, b = r["10:20"], r["natural"]
        if a["sum_with_other_video"] == b["count"] and b["sum_with_other_video"] == a["count"]:
            i = r["excel_row"] - 2
            swapped.iloc[i, 43:46] = d.iloc[i, 46:49].to_numpy()
            swapped.iloc[i, 46:49] = d.iloc[i, 43:46].to_numpy()
            swap_ids.append(r["id"])

    original = rm1(y)
    sensitivity = rm1(swapped.iloc[:, 43:46].to_numpy(float))

    fr = stats.ttest_rel(pd.to_numeric(j["10:20 frustration"]), pd.to_numeric(j["NAT frustration"]))
    tables = find_tables(saved, "Paired Samples T-Test")
    saved_fr = None
    if tables:
        table = tables[0]["data"]
        if isinstance(table, list) and len(table) > 4 and isinstance(table[4], list):
            saved_fr = float(table[7][2])

    lo, hi = iv(".986")
    frustration = dict(
        reported_t=.986, df=24, reported_p=.197, reported_d=.197,
        two_tailed_from_reported_t=tp(.986, 24),
        one_tailed_from_reported_t=tp(.986, 24) / 2,
        rounding_range=[tp(hi, 24), tp(lo, 24)],
        t_from_jasp_data=float(abs(fr.statistic)), p_from_jasp_data=float(fr.pvalue),
        p_saved_in_jasp=saved_fr,
    )

    differences = []
    for k in range(1, len(d.columns)):
        name = d.columns[k]
        if name not in j or not np.allclose(d[name].to_numpy(float),
                                            pd.to_numeric(j[name], errors="coerce").to_numpy(float),
                                            equal_nan=True):
            differences.append(str(name))

    fix = d.iloc[:, 19].to_numpy(float)
    dataset = dict(participants=len(d), columns=len(d.columns), missing_values=int(d.isna().sum().sum()),
                   unique_ids=int(d.iloc[:, 0].nunique()),
                   duplicate_rows_excluding_ids=int(d.iloc[:, 1:].duplicated().sum()),
                   workbook_vs_jasp_differing_columns=differences)
    summary = dict(condition_records=2 * len(d), inconsistent_condition_records=nbad,
                   inconsistent_participants=len(mismatched),
                   consistent_participants=len(d) - len(mismatched),
                   inconsistent_ids=[r["id"] for r in mismatched])

    check("EJOP dataset dimensions and JASP agreement",
          dataset == dict(participants=25, columns=49, missing_values=0, unique_ids=25,
                          duplicate_rows_excluding_ids=0, workbook_vs_jasp_differing_columns=[]))
    check("EJOP E1-E2: 12 of 50 records across 7 participants disagree",
          nbad == 12 and summary["inconsistent_ids"] == ["P4", "P5", "P9", "P13", "P21", "P30", "P32"])
    check("EJOP E1: other-video denominators explain six records",
          all(by_id[p][c]["sum_with_other_video"] == by_id[p][c]["count"]
              for p in ("P4", "P5", "P21") for c in ("10:20", "natural")))
    check("EJOP original time effect reproduces",
          compatible(original["F"], "3.295") and compatible(original["p"], ".046")
          and compatible(original["pooled_posthoc_t"], "2.54")
          and compatible(original["pooled_posthoc_bonferroni_p"], ".043"))
    check("EJOP E4: hypothetical P30 swap",
          swap_ids == ["P30"] and compatible(sensitivity["p"], ".06848")
          and compatible(sensitivity["pooled_posthoc_bonferroni_p"], ".06388"))
    check("EJOP E5: frustration p",
          not overlap(frustration["rounding_range"], iv(".197"))
          and not overlap([v / 2 for v in frustration["rounding_range"]], iv(".197"))
          and compatible(frustration["two_tailed_from_reported_t"], ".33397")
          and compatible(fr.pvalue, ".33373") and saved_fr is not None
          and abs(saved_fr - float(fr.pvalue)) < 1e-6)
    check("EJOP E6: Table 2 mean equals median",
          compatible(fix.mean(), "3780.64") and float(np.median(fix)) == 3795
          and not compatible(fix.mean(), "3795"))
    return dict(dataset=dataset, summary=summary, segment_sizes=segments,
                mismatched_records=mismatched,
                time_effect_original=original,
                sensitivity=dict(swapped_participants=swap_ids, result=sensitivity),
                frustration=frustration,
                natural_fixations=dict(mean=float(fix.mean()), median=float(np.median(fix)),
                                       text_mean=3781, table2_mean=3795, table2_median=3795)
)


def ssci():
    tests = [
        ("p. 5", "Correct detections, pre/post", "-1.99", ".02"),
        ("p. 5", "Effort, pre/post", "2.88", ".02"),
        ("p. 6", "D6 pre/post", "3.72", ".003"),
        ("p. 6", "D6 pre/lifeguards", "2.79", ".047"),
        ("p. 6", "R1 pre/post", "-2.07", ".026"),
        ("p. 6", "R2 pre/post", "1.75", ".046"),
        ("p. 6", "R2 pre/lifeguards", "1.74", ".044"),
        ("p. 7", "R6 pre/post", "-2.48", ".009"),
        ("p. 7", "R6 pre/lifeguards", "-2.19", ".021"),
    ]
    rows = []
    for loc, label, t, q in tests:
        a, b = iv(str(abs(float(t))))
        pmax = iv(q)[1]
        rows.append(dict(location=loc, label=label, t=float(t), df=15, reported_fdr=float(q),
                         two_tailed=tp(float(t), 15), one_tailed=tp(float(t), 15) / 2,
                         minimum_one_tailed_under_rounding=tp(b, 15) / 2,
                         compatible_with_two_tailed_adjustment=tp(b, 15) <= pmax,
                         compatible_with_one_tailed_adjustment=tp(b, 15) / 2 <= pmax))
    pages = {n: pdf_text("ssci.pdf", n) for n in (6, 7)}
    for loc, label, t, q in tests:
        page = int(loc.split()[1])
        if page in pages:
            check(f"Safety Science printed FDR {label}",
                  normalize("pFDR = 0" + q) in pages[page])
    network = []
    for state, r in [("D1", .23), ("D1", .25)]:
        threshold = .01 / 12
        network.append(dict(state=state, r=r, assumed_n=105, p=rp(r, 105), threshold=threshold))
    imaging = dict(lifeguards=18, controls=16, printed_df=15,
                   paired_df=16 - 1, independent_equal_variance_df=18 + 16 - 2)
    bad = [r["label"] for r in rows if not r["compatible_with_two_tailed_adjustment"]]
    check("Safety Science: six of nine FDR values below parametric p",
          len(rows) == 9 and len(bad) == 6
          and sum(not r["compatible_with_one_tailed_adjustment"] for r in rows) == 6)
    check("Safety Science: consistent comparisons are effort and D6",
          [r["label"] for r in rows if r["compatible_with_two_tailed_adjustment"]]
          == ["Effort, pre/post", "D6 pre/post", "D6 pre/lifeguards"])
    return dict(tests=rows, discrepant_count=len(bad), network_correlations_conditional=network,
                imaging_degrees_of_freedom=imaging)


def save_fig(fig, name):
    fig.savefig(FIG / name, dpi=160, metadata={"Software": None})
    import matplotlib.pyplot as plt
    plt.close(fig)


def make_figures(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                         "font.family": "DejaVu Sans", "axes.titleweight": "bold"})
    FIG.mkdir(exist_ok=True)
    reported, calc, alt = "#b45309", "#1d4ed8", "#6b7280"

    a = res["acp"]
    fig, axes = plt.subplots(3, 1, figsize=(11, 11.5), constrained_layout=True)
    fig.suptitle("Applied Cognitive Psychology 2023: reported and recalculated values", fontsize=15, fontweight="bold")

    a1 = a["A1_correlation"]
    panels = [
        (axes[0], "A. Experience and reasoning ability: r = .133, n = 111",
         ["Recalculated, two-tailed", "Recalculated, one-tailed"],
         [a1["two_tailed"], a1["one_tailed"]], [calc, alt], (0, 1), "p-value",
         [f'{a1["two_tailed"]:.5f}', f'{a1["one_tailed"]:.5f}']),
    ]
    a2 = a["A2_cohens_d"]
    a3 = a["A3_partial_eta"]
    panels += [
        (axes[1], "B. Overall difference between high and low working-memory groups",
         ["Reported Cohen's d", "From means and SDs", "From F(1,25) = 56.278"],
         [a2["reported_d"], a2["d_from_means_sds"], a2["d_from_F"]],
         [reported, calc, "#0f766e"], (0, 4), "Cohen's d",
         [f'{a2["reported_d"]:.3f}', f'{a2["d_from_means_sds"]:.3f}', f'{a2["d_from_F"]:.3f}']),
        (axes[2], "C. Covariate × time: F(10,250) = 1.666",
         ["Reported partial η²", "From F and degrees of freedom"],
         [a3["reported_eta"], a3["calculated_eta"]], [reported, calc], (0, .1), "Partial η²",
         [f'{a3["reported_eta"]:.3f}', f'{a3["calculated_eta"]:.5f}']),
    ]
    for ax, title, labels, vals, colors, lim, xlabel, notes in panels:
        yy = np.arange(len(vals))
        ax.barh(yy, vals, color=colors, height=.55)
        ax.set_yticks(yy, labels)
        ax.invert_yaxis()
        ax.set_xlim(*lim)
        ax.set_title(title, loc="left", fontsize=12)
        ax.set_xlabel(xlabel)
        ax.grid(axis="x", alpha=.2)
        ax.set_axisbelow(True)
        for i, (v, note) in enumerate(zip(vals, notes)):
            ax.text(v + lim[1] * .012, i, note, va="center", ha="left", fontsize=11,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1), zorder=5)
    axes[0].axvline(.05, color=reported, linestyle="--", linewidth=1.8,
                    label="Reported threshold: p < .05 (significance level α = .05)")
    axes[0].legend(loc="lower right", frameon=True)
    save_fig(fig, "fig1_acp_reported_vs_recalculated.png")

    e = res["ejop"]
    rows = []
    for r in e["mismatched_records"]:
        for c in ("10:20", "natural"):
            x = r[c]
            rows.append((r, c, x))
    fig = plt.figure(figsize=(13, 8.5))
    ax = fig.add_axes([.02, .06, .96, .82])
    ax.axis("off")
    cells = []
    def fmt(v):
        return " + ".join("?" if q is None else str(q) for q in v)
    for r, c, x in rows:
        cells.append([
            f'{r["id"]} (row {r["excel_row"]})', "10:20" if c == "10:20" else "Natural",
            str(x["video_hazards"]), str(x["count"]),
            fmt(x["reconstructed_segment_counts"]),
            "?" if x["reconstructed_sum"] is None else str(x["reconstructed_sum"]),
            str(x["other_video_hazards"]),
            "?" if x["sum_with_other_video"] is None else str(x["sum_with_other_video"]),
            "Yes" if x["consistent"] else "No",
        ])
    headers = ["Participant", "Condition", "Video\nhazards", "Overall\ncount",
               "Reconstructed segment counts", "Segment\nsum", "Other video\nhazards",
               "Sum using\nother video", "Agrees"]
    table = ax.table(cellText=cells, colLabels=headers, cellLoc="center", bbox=[0, 0, 1, 1],
                     colWidths=[.13, .09, .075, .075, .22, .08, .09, .10, .075])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    for (i, k), cell in table.get_celld().items():
        cell.set_edgecolor("#d1d5db")
        if i == 0:
            cell.set_facecolor("#e5e7eb")
            cell.set_text_props(weight="bold")
        elif not rows[i - 1][2]["consistent"]:
            cell.set_facecolor("#fff4e5")
        else:
            cell.set_facecolor("#ffffff")
    fig.suptitle("Europe's Journal of Psychology 2025: segmented and overall hazard records",
                 fontsize=15, fontweight="bold", y=.97)
    s = e["summary"]
    fig.text(.5, .915, f'{s["inconsistent_condition_records"]} of {s["condition_records"]} participant-condition records disagree; '
             "both conditions are shown for each affected participant.", ha="center", fontsize=11)
    fig.text(.5, .025, "? = segment percentage incompatible with any integer count under that video's segment sizes. "
             "Rows refer to the public OSF workbook.", ha="center", fontsize=10)
    save_fig(fig, "fig2_ejop_hazard_records.png")

    rows = res["ssci"]["tests"]
    fig, ax = plt.subplots(figsize=(11, 6.8), constrained_layout=True)
    yy = np.arange(len(rows))
    for i, r in enumerate(rows):
        ax.plot([r["reported_fdr"], r["two_tailed"]], [i, i], color="#d1d5db", zorder=1, linewidth=2)
    ax.scatter([r["reported_fdr"] for r in rows], yy, marker="D", s=65, color=reported,
               label="Reported FDR-adjusted p", zorder=4)
    ax.scatter([r["one_tailed"] for r in rows], yy, marker="s", s=65, facecolors="white",
               edgecolors="#0f766e", linewidths=1.8, label="Parametric p, one-tailed", zorder=3)
    ax.scatter([r["two_tailed"] for r in rows], yy, marker="o", s=65, color=calc,
               label="Parametric p, two-tailed", zorder=2)
    ax.set_yticks(yy, [f'{r["label"]}  [{r["location"]}]' for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, .12)
    ax.set_xticks(np.arange(0, .121, .02))
    ax.set_xlabel("p-value (axis shown from 0 to .12; all values are within this range)")
    ax.set_title("Safety Science 2025: FDR-adjusted p-values and parametric t-test p-values",
                 loc="left", fontsize=13)
    ax.grid(axis="x", alpha=.25)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=True)
    save_fig(fig, "fig3_ssci_fdr.png")


def output_files():
    files = [OUT / "results.json"]
    files += sorted(FIG.glob("*.png"))
    return files


def read_sums(path):
    result = {}
    for line in path.read_text().splitlines():
        if line.strip():
            h, name = line.split(None, 1)
            result[name.strip()] = h
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--figures", action="store_true", help="regenerate and verify figures")
    ap.add_argument("--update-checksums", action="store_true",
                    help=argparse.SUPPRESS)
    args = ap.parse_args()

    verify_sources()
    verify_printed_values()
    res = rnd(dict(acp=acp(), ejop=ejop(), ssci=ssci()))
    OUT.mkdir(exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
    if args.figures:
        make_figures(res)

    sums_path = ROOT / "SHA256SUMS"
    if args.update_checksums:
        if not args.figures:
            sys.exit("--update-checksums requires --figures")
        files = sorted(p for p in DATA.iterdir() if p.is_file() and p.name != "SHA256SUMS")
        files += output_files()
        sums_path.write_text("".join(f"{sha(p)}  {p.relative_to(ROOT).as_posix()}\n" for p in files))
    else:
        expected = read_sums(sums_path)
        required = [p.relative_to(ROOT).as_posix() for p in output_files()]
        check("checksum manifest covers all outputs and figures",
              set(required) <= set(expected))
        for name, h in expected.items():
            p = ROOT / name
            check(f"SHA-256: {name}", p.is_file() and sha(p) == h)

    passed = sum(c["passed"] for c in checks)
    print(f"{passed}/{len(checks)} checks passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
