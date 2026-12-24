"""Measure the agents' prompts on the labelled emails and write results/summary.md.

    python local-runner/evaluate.py             all 200 classifications and 35 replies (about 30 minutes on a laptop)
    python local-runner/evaluate.py --report    rebuild the summary from the saved results

Results are saved after every email, so a stopped run continues where it left off.
"""
import csv
import sys
import time
from collections import Counter
from pathlib import Path

from helpdesk import CATEGORIES, FIELDS, HERE, MODEL, classify, fact_errors, load_prompts, read_csv, select_fields, write_reply

RESULTS = HERE / "results"
REPLIES_PER_CATEGORY = 5


def extend(path, columns, items, key, measure):
    """Append one measured row per item, skipping items that are already saved."""
    done = {row[key] for row in read_csv(path)} if path.exists() else set()
    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, columns, lineterminator="\n")
        if file.tell() == 0:
            writer.writeheader()
        for item in items:
            if item[key] not in done:
                start = time.time()
                row = {key: item[key], **measure(item)}
                writer.writerow(row | {"Seconds": round(time.time() - start, 1)})
                file.flush()


def run():
    RESULTS.mkdir(exist_ok=True)
    prompts = load_prompts()
    emails = read_csv(HERE / "data" / "test_emails.csv")
    students = {s["Email"]: s for s in read_csv(HERE / "data" / "students.csv")}

    def measure_category(email):
        return {"Text": email["Text"], "Expected": email["Category"], "Predicted": classify(email["Text"], prompts)}

    def measure_reply(email):
        fields = select_fields(email["Category"], students[email["Sender"]])
        reply = write_reply(fields, prompts)
        return {"Category": email["Category"], "Fields": str(fields), "Reply": reply, "Errors": "; ".join(fact_errors(reply, fields))}

    extend(RESULTS / "classification.csv", ["EmailID", "Text", "Expected", "Predicted", "Seconds"], emails, "EmailID", measure_category)
    sample = []
    for category in FIELDS:
        sample += [e for e in emails if e["Category"] == category and e["Sender"] in students][:REPLIES_PER_CATEGORY]
    extend(RESULTS / "replies.csv", ["EmailID", "Category", "Fields", "Reply", "Errors", "Seconds"], sample, "EmailID", measure_reply)


def report():
    rows, replies = read_csv(RESULTS / "classification.csv"), read_csv(RESULTS / "replies.csv")
    right = Counter(r["Expected"] for r in rows if r["Expected"] == r["Predicted"])
    total = Counter(r["Expected"] for r in rows)
    clean = Counter(r["Category"] for r in replies if not r["Errors"])
    written = Counter(r["Category"] for r in replies)
    lines = ["# Test results", "",
             f"Model: `{MODEL}` on a laptop, using the prompts from the UiPath package. All emails and records are invented.", "",
             f"- **Classification:** {sum(right.values())} of {len(rows)} emails correct ({sum(right.values()) / len(rows):.0%})",
             f"- **Replies that match the record:** {sum(clean.values())} of {len(replies)}", "",
             "| Category | Emails classified correctly | Replies that passed the fact check |", "|---|---|---|"]
    for category in CATEGORIES:
        checked = f"{clean[category]} of {written[category]}" if written[category] else "goes to staff"
        lines.append(f"| {category} | {right[category]} of {total[category]} | {checked} |")
    lines += ["", "## Every classification mistake", "", "| Email | Expected | Got |", "|---|---|---|"]
    lines += [f"| {r['Text']} | {r['Expected']} | {r['Predicted']} |" for r in rows if r["Expected"] != r["Predicted"]]
    lines += ["", "## Every reply the fact check stopped", "", "| Category | Problem | Reply |", "|---|---|---|"]
    lines += [f"| {r['Category']} | {r['Errors']} | {' '.join(r['Reply'].split())} |" for r in replies if r["Errors"]]
    (RESULTS / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[4:6]))


if __name__ == "__main__":
    if "--report" not in sys.argv:
        run()
    report()
