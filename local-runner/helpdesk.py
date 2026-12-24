"""Run the helpdesk process on a whole inbox with one call: process_inbox().

    python local-runner/helpdesk.py               process every new email, asking you to review each reply
    python local-runner/helpdesk.py --every 60    do that again every 60 minutes
    python local-runner/helpdesk.py --auto        approve replies that pass the fact check (for testing)

The classifier and reply prompts are read from the UiPath package, so this runs the
same instructions on a local model (Ollama). It is a test bench: no email is sent.
"""
import argparse
import csv
import io
import json
import re
import time
import urllib.request
import zipfile
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGE = HERE.parent / "solution" / "StudentHelpdeskAutomation-1.0.0.zip"
LOG = HERE / "output" / "log.csv"
LOG_COLUMNS = ["Time", "EmailID", "Sender", "Question", "Category", "Outcome", "Reason", "Reply"]
MODEL = "gemma3:4b"

# The record fields each category is allowed to use. Anything not listed never reaches the reply.
FIELDS = {
    "Fee Inquiry": ["FeeTotal", "FeePaid", "FeeBalance", "LastPaymentDate"],
    "Exam Eligibility": ["AttendancePercentage", "ExamEligibility"],
    "Attendance Query": ["AttendancePercentage"],
    "Certificate Request": ["BonafideIssued"],
    "Hostel Query": ["HostelStatus"],
    "Library Fine": ["LibraryFine"],
    "Placement Status": ["PlacementStatus"],
}
CATEGORIES = [*FIELDS, "Other"]


def load_prompts(package=PACKAGE):
    """Return {agent name: (system prompt, user prompt)} from the UiPath solution."""
    prompts = {}
    with zipfile.ZipFile(package) as outer:
        for name in (n for n in outer.namelist() if ".agent." in n and n.endswith(".nupkg")):
            with zipfile.ZipFile(io.BytesIO(outer.read(name))) as inner:
                agent = json.loads(inner.read("content/agent.json").decode("utf-8-sig"))
            prompts[agent["name"]] = tuple(message["content"] for message in agent["messages"])
    return prompts


def ask_model(system, user, stop_when=None, model=MODEL):
    """Send one prompt to Ollama. Stops early once stop_when(text) is true."""
    body = {"model": model, "stream": True, "options": {"temperature": 0, "seed": 1, "num_predict": 300},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    request = urllib.request.Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    text = ""
    with urllib.request.urlopen(request, timeout=300) as response:
        for line in response:
            text += json.loads(line).get("message", {}).get("content", "")
            if stop_when and stop_when(text):
                break
    return text


def classify(text, prompts, ask=ask_model):
    system, user = prompts["ClassifyCategoryAgent"]
    answer = ask(system, user.replace("{{email_content}}", text), stop_when=lambda t: "|" in t or "\n" in t.strip())
    first_line = answer.strip().splitlines()[0] if answer.strip() else ""
    label = re.sub(r"[*_|<>]", "", first_line.split("|")[0]).split(":")[-1].strip().lower()
    return next((c for c in CATEGORIES if c.lower() == label), "Other")


def select_fields(category, record):
    """Pick the allowed fields and write them the way a student should read them."""
    fields = {name: record[name] for name in FIELDS[category]}
    if "LastPaymentDate" in fields:
        day = date.fromisoformat(fields["LastPaymentDate"])
        fields["LastPaymentDate"] = f"{day.day} {day:%B %Y}"
    if "BonafideIssued" in fields:
        fields["BonafideIssued"] = "Issued" if fields["BonafideIssued"] == "Yes" else "Not issued"
    return fields


def write_reply(fields, prompts, ask=ask_model):
    system, user = prompts["MailResponseAgent"]
    extracted = json.dumps([{"fieldName": name, "fieldValue": value} for name, value in fields.items()])
    return ask(system, user.replace("{{fieldsExtracted}}", extracted)).strip()


def fact_errors(reply, fields):
    """List every way the reply disagrees with the record. An empty list means it is safe to review."""
    numbers = lambda text: {int(n) for n in re.findall(r"\d+", str(text).replace(",", ""))}
    said, expected = numbers(reply), set().union(*(numbers(v) for v in fields.values()))
    errors = [f"missing {n}" for n in sorted(expected - said)] + [f"invented {n}" for n in sorted(said - expected)]
    words = " ".join(reply.lower().split())
    for name, value in fields.items():
        value = str(value).lower()
        if not numbers(value):
            negative = re.search(r"\b(not|ineligible|isn't|hasn't|unable)\b", words)
            if value.startswith("not ") and not negative:
                errors.append(f"{name} should be negative")
            elif not value.startswith("not ") and (value not in words or re.search(rf"\bnot (\w+ ){{0,2}}{value}\b|\bin{value}\b", words)):
                errors.append(f"{name} is not stated correctly")
    return errors


def handle(email, students, prompts, review, ask=ask_model):
    """Take one email to its outcome: Sent, Rejected or Staff."""
    case = {"Time": f"{datetime.now():%Y-%m-%d %H:%M:%S}", "EmailID": email["EmailID"], "Sender": email["Sender"],
            "Question": email["Text"], "Category": "", "Outcome": "Staff", "Reason": "", "Reply": ""}
    if email["Auth"] != "dmarc=pass":
        return case | {"Reason": "sender failed the mail provider's check"}
    record = students.get(email["Sender"].strip().lower())
    if record is None:
        return case | {"Reason": "sender is not a known student"}
    case["Category"] = classify(email["Text"], prompts, ask)
    if case["Category"] == "Other":
        return case | {"Reason": "no matching category"}
    fields = select_fields(case["Category"], record)
    case["Reply"] = write_reply(fields, prompts, ask)
    errors = fact_errors(case["Reply"], fields)
    if errors:
        return case | {"Reason": "fact check: " + ", ".join(errors)}
    decision = review(case)  # the reviewer sees the finished reply
    outcome = {"Approve": "Sent", "Reject": "Rejected"}.get(decision, "Staff")
    return case | {"Outcome": outcome, "Reason": f"reviewer: {decision}"}


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def ask_reviewer(case):
    print(f"\n{case['Category']}: {case['Question']}\n\n{case['Reply']}\n")
    choice = input("[a]pprove, [r]eject or [m]anual handling? ").strip().lower()
    return {"a": "Approve", "r": "Reject"}.get(choice, "Manual Handling")


def process_inbox(inbox=HERE / "data" / "test_emails.csv", log=LOG, review=ask_reviewer, ask=ask_model, limit=None):
    """Process every email that is not in the log yet. This is the one call that runs everything."""
    students = {s["Email"].lower(): s for s in read_csv(HERE / "data" / "students.csv")}
    prompts = load_prompts()
    done = {row["EmailID"] for row in read_csv(log)} if log.exists() else set()
    new = [email for email in read_csv(inbox) if email["EmailID"] not in done][:limit]
    log.parent.mkdir(parents=True, exist_ok=True)
    cases = []
    with open(log, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, LOG_COLUMNS, lineterminator="\n")
        if file.tell() == 0:
            writer.writeheader()
        for email in new:
            case = handle(email, students, prompts, review, ask)
            writer.writerow(case)
            file.flush()
            cases.append(case)
            print(f"#{case['EmailID']} {case['Category'] or '-'} -> {case['Outcome']} ({case['Reason']})")
    print(f"{len(cases)} new emails processed")
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--every", type=float, metavar="MINUTES", help="repeat on a schedule")
    parser.add_argument("--auto", action="store_true", help="approve replies that pass the fact check")
    parser.add_argument("--limit", type=int, help="process at most this many emails per run")
    options = parser.parse_args()
    reviewer = (lambda case: "Approve") if options.auto else ask_reviewer
    while True:
        process_inbox(review=reviewer, limit=options.limit)
        if not options.every:
            break
        time.sleep(options.every * 60)
