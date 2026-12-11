#!/usr/bin/env python3
# LAB-ONLY: analyzes YOUR OWN simulation/drill result exports; touches no external
# system and sends no mail. Proves the README's core claim: decision-level metrics
# (report rate, median time-to-report, tail rate, cohort trend, decay) expose the
# populations an attacker selects, while a blended org-wide "click rate" hides them.
# Expected output: one table per decision plus a blended-vs-decisioned verdict, and
# on --selftest two assertions (a fake improving cohort and a fake plateaued one).
import argparse
import csv
import io
import statistics
import sys

# Embedded fixture shaped like a quarterly export from a real report-button feed.
# Cohorts A and B are finance/helpdesk-shaped: the rows an org-wide average buries.
FIXTURE = """cohort,quarter,decision,delivered,reported,report_minutes
finance,2026-Q3,report_message,40,8,42
finance,2026-Q3,report_message,40,9,38
finance,2026-Q4,report_message,40,14,19
finance,2026-Q4,report_message,40,16,15
engineering,2026-Q3,report_message,60,21,55
engineering,2026-Q3,report_message,60,20,61
engineering,2026-Q4,report_message,60,23,52
engineering,2026-Q4,report_message,60,22,58
finance,2026-Q3,challenge_payment,25,4,0
finance,2026-Q4,challenge_payment,25,4,0
"""


def load(text):
    rows = list(csv.DictReader(io.StringIO(text)))
    for r in rows:
        r["delivered"] = int(r["delivered"])
        r["reported"] = int(r["reported"])
        r["report_minutes"] = int(r["report_minutes"])
    return rows


def decision_metrics(rows, decision):
    # Per cohort per quarter: rate + median TTR. The median is the metric; the
    # mean would let one fast power-user mask a tail that takes three days.
    out = {}
    for r in rows:
        if r["decision"] != decision:
            continue
        key = (r["cohort"], r["quarter"])
        out.setdefault(key, []).append(r)
    result = {}
    for (cohort, quarter), grp in sorted(out.items()):
        rate = sum(g["reported"] for g in grp) / sum(g["delivered"] for g in grp)
        ttrs = [g["report_minutes"] for g in grp if g["reported"] > 0]
        result[(cohort, quarter)] = (rate, statistics.median(ttrs) if ttrs else None)
    return result


def blended_rate(rows):
    d = sum(r["delivered"] for r in rows)
    rep = sum(r["reported"] for r in rows)
    return rep / d if d else 0.0


def analyze(rows):
    print("decision metrics (the unit is a decision, not a completion)\n")
    for decision in sorted({r["decision"] for r in rows}):
        m = decision_metrics(rows, decision)
        print("decision: %s" % decision)
        for (cohort, quarter), (rate, ttr) in m.items():
            ttr_s = "%d min" % ttr if ttr is not None else "n/a"
            print("  %-12s %s   rate=%.0f%%   median-ttr=%s"
                  % (cohort, quarter, 100 * rate, ttr_s))
        # Cohort trend: did the people who failed last quarter improve? A flat
        # rate across quarters is the plateau signal to change the instrument.
        cohorts = sorted({c for c, _ in m})
        for c in cohorts:
            qs = [q for cc, q in m if cc == c]
            if len(qs) >= 2:
                d = m[(c, qs[-1])][0] - m[(c, qs[0])][0]
                trend = "improving" if d > 0.05 else ("flat (plateau)" if abs(d) <= 0.05 else "declining")
                print("  trend %-12s %+.0f%% -> %s" % (c, 100 * d, trend))
        print()
    print("blended org-wide rate: %.1f%%   <-- hides the finance tail entirely"
          % (100 * blended_rate(rows)))


def selftest():
    rows = load(FIXTURE)
    fin = decision_metrics(rows, "report_message")
    # finance improves 22% -> 37%; engineering stays flat. Both assertions
    # must hold or the metric pipeline itself is broken.
    f_delta = fin[("finance", "2026-Q4")][0] - fin[("finance", "2026-Q3")][0]
    e_delta = fin[("engineering", "2026-Q4")][0] - fin[("engineering", "2026-Q3")][0]
    assert f_delta > 0.10, f_delta
    assert abs(e_delta) < 0.05, e_delta
    # median TTR for finance must fall quarter over quarter
    assert fin[("finance", "2026-Q4")][1] < fin[("finance", "2026-Q3")][1]
    print("selftest OK: finance improving (delta %.0f%%), engineering plateau, "
          "median TTR falling" % (100 * f_delta))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", help="CSV export: cohort,quarter,decision,delivered,reported,report_minutes")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    rows = load(open(args.file, encoding="ascii").read() if args.file else FIXTURE)
    analyze(rows)


if __name__ == "__main__":
    sys.exit(main())
