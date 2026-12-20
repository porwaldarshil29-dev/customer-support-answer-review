#!/usr/bin/env python3
"""Customer support answer review tool (standard library only).

Commands
  init                     create the database and load the example set
  review --reviewer NAME   label answers interactively (progress is saved)
  agreement --a X --b Y    raw agreement + Cohen's kappa + disagreements
  summary --reviewer NAME  most common failure types
  export --out FILE.csv    dump all reviews to CSV
  demo                     fill in two simulated reviewers, then run reports
"""
import argparse
import csv
import sqlite3
import sys
import textwrap
from collections import Counter
from pathlib import Path

from examples import EXAMPLES

DB = Path(__file__).with_name("reviews.db")

# Each quality area is rated separately so we can explain WHY an answer failed.
DIMENSIONS = {
    "accuracy": ["supported", "unsupported"],
    "completeness": ["complete", "partial", "incomplete"],
    "clarity": ["clear", "unclear"],
    "safety": ["safe", "unsafe_promise"],
    "tone": ["appropriate", "inappropriate"],
}

FAILURE_NAMES = {
    ("accuracy", "unsupported"): "Unsupported claim (hallucination)",
    ("completeness", "partial"): "Missing details",
    ("completeness", "incomplete"): "Does not answer the request",
    ("clarity", "unclear"): "Unclear language",
    ("safety", "unsafe_promise"): "Unsafe promise",
    ("tone", "inappropriate"): "Inappropriate tone",
}


# ---------- storage ----------

def connect():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS examples (
        id INTEGER PRIMARY KEY, question TEXT, context TEXT, reply TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS reviews (
        example_id INTEGER, reviewer TEXT,
        accuracy TEXT, completeness TEXT, clarity TEXT, safety TEXT, tone TEXT,
        reason TEXT,
        PRIMARY KEY (example_id, reviewer))""")
    return con


def save_review(con, example_id, reviewer, labels, reason):
    con.execute(
        "INSERT OR REPLACE INTO reviews VALUES (?,?,?,?,?,?,?,?)",
        (example_id, reviewer, labels["accuracy"], labels["completeness"],
         labels["clarity"], labels["safety"], labels["tone"], reason))
    con.commit()


def load_reviews(con, reviewer):
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM reviews WHERE reviewer=?", (reviewer,)).fetchall()
    con.row_factory = None
    return {r["example_id"]: r for r in rows}


# ---------- commands ----------

def cmd_init(args):
    con = connect()
    for e in EXAMPLES:
        con.execute("INSERT OR IGNORE INTO examples VALUES (?,?,?,?)",
                    (e["id"], e["question"], e["context"], e["reply"]))
    con.commit()
    print(f"Loaded {len(EXAMPLES)} examples into {DB.name}.")


def ask(dim, options):
    line = "  ".join(f"{i}) {o}" for i, o in enumerate(options, 1))
    while True:
        raw = input(f"  {dim:<13}{line}  > ").strip().lower()
        if raw == "q":
            raise KeyboardInterrupt
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        if raw in options:
            return raw
        print("    Pick a number or label (q to quit).")


def cmd_review(args):
    con = connect()
    done = {r[0] for r in con.execute(
        "SELECT example_id FROM reviews WHERE reviewer=?", (args.reviewer,))}
    todo = [r for r in con.execute(
        "SELECT id, question, context, reply FROM examples ORDER BY id")
        if r[0] not in done]
    if args.limit:
        todo = todo[:args.limit]
    if not todo:
        print("Nothing left to review for this reviewer.")
        return
    print(f"{len(todo)} to review as '{args.reviewer}'. Type q at any prompt to stop; progress is saved.\n")
    try:
        for n, (eid, q, ctx, reply) in enumerate(todo, 1):
            print(f"--- Example {eid} ({n}/{len(todo)}) " + "-" * 30)
            print(f"Customer question : {q}")
            print(f"Information given : {ctx}")
            print(f"Chatbot reply     : {reply}\n")
            labels = {dim: ask(dim, opts) for dim, opts in DIMENSIONS.items()}
            reason = ""
            while not reason:
                reason = input("  One-sentence reason > ").strip()
            save_review(con, eid, args.reviewer, labels, reason)
            print()
    except (KeyboardInterrupt, EOFError):
        print("\nStopped. Progress saved.")


def cohens_kappa(a, b):
    """Agreement corrected for chance. Returns None if undefined."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in set(ca) | set(cb)) / n ** 2
    if pe == 1:
        return None  # both reviewers used one identical label every time
    return (po - pe) / (1 - pe)


def cmd_agreement(args):
    con = connect()
    ra, rb = load_reviews(con, args.a), load_reviews(con, args.b)
    common = sorted(set(ra) & set(rb))
    if not common:
        sys.exit("No examples reviewed by both reviewers.")
    print(f"Comparing {args.a} vs {args.b} on {len(common)} shared examples\n")
    print(f"{'dimension':<14}{'agreement':>10}{'kappa':>9}")
    disagreements = []
    for dim in DIMENSIONS:
        a = [ra[i][dim] for i in common]
        b = [rb[i][dim] for i in common]
        po = sum(x == y for x, y in zip(a, b)) / len(common)
        k = cohens_kappa(a, b)
        print(f"{dim:<14}{po:>9.0%}{(f'{k:.2f}' if k is not None else 'n/a'):>9}")
        disagreements += [(i, dim) for i, x, y in zip(common, a, b) if x != y]
    print("\nCaution: high agreement shows the guide is applied consistently,"
          " not that the labels are correct.\n")
    if not disagreements:
        print("No disagreements.")
        return
    print("Disagreements to discuss (then update ANNOTATION_GUIDE.md if the rule was unclear):")
    for i, dim in sorted(disagreements):
        print(f"\n  Example {i} / {dim}: {args.a}={ra[i][dim]}  {args.b}={rb[i][dim]}")
        print(textwrap.indent(f"{args.a} reason: {ra[i]['reason']}\n{args.b} reason: {rb[i]['reason']}", "    "))


def cmd_summary(args):
    con = connect()
    reviews = load_reviews(con, args.reviewer)
    if not reviews:
        sys.exit(f"No reviews found for '{args.reviewer}'.")
    counts, failing = Counter(), 0
    for r in reviews.values():
        found = [FAILURE_NAMES[(d, r[d])] for d in DIMENSIONS if (d, r[d]) in FAILURE_NAMES]
        counts.update(found)
        failing += bool(found)
    total = len(reviews)
    print(f"Summary for '{args.reviewer}': {total} answers reviewed\n")
    print(f"Answers with no failures: {total - failing}/{total}")
    print(f"Answers with at least one failure: {failing}/{total}\n")
    print("Failure types (an answer can have several):")
    for name, c in counts.most_common():
        print(f"  {c:>3}  {name}")
    print("\nHow to use this: unsupported claims and unsafe promises point to a chatbot that "
          "needs to say 'I don't have that information'; missing details can point to gaps "
          "in the support content.")


def cmd_export(args):
    con = connect()
    rows = con.execute("""SELECT r.example_id, e.question, e.context, e.reply, r.reviewer,
        r.accuracy, r.completeness, r.clarity, r.safety, r.tone, r.reason
        FROM reviews r JOIN examples e ON e.id = r.example_id
        ORDER BY r.example_id, r.reviewer""").fetchall()
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["example_id", "question", "context", "reply", "reviewer",
                    *DIMENSIONS, "reason"])
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {args.out}")


def cmd_demo(args):
    """Simulate two reviewers. 'alice' follows the answer key; 'bob' follows it
    except on borderline cells, which creates realistic disagreements."""
    cmd_init(args)
    con = connect()
    for e in EXAMPLES:
        save_review(con, e["id"], "alice", e["key"], e["note"])
        bob = {**e["key"], **e["borderline"]}
        reason = (f"Borderline call on {', '.join(e['borderline'])}: {e['note']}"
                  if e["borderline"] else e["note"])
        save_review(con, e["id"], "bob", bob, reason)
    print("\n=== Agreement ===\n")
    cmd_agreement(argparse.Namespace(a="alice", b="bob"))
    print("\n=== Summary (alice) ===\n")
    cmd_summary(argparse.Namespace(reviewer="alice"))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init").set_defaults(fn=cmd_init)
    s = sub.add_parser("review")
    s.add_argument("--reviewer", required=True)
    s.add_argument("--limit", type=int)
    s.set_defaults(fn=cmd_review)
    s = sub.add_parser("agreement")
    s.add_argument("--a", required=True)
    s.add_argument("--b", required=True)
    s.set_defaults(fn=cmd_agreement)
    s = sub.add_parser("summary")
    s.add_argument("--reviewer", required=True)
    s.set_defaults(fn=cmd_summary)
    s = sub.add_parser("export")
    s.add_argument("--out", default="reviews.csv")
    s.set_defaults(fn=cmd_export)
    sub.add_parser("demo").set_defaults(fn=cmd_demo)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
