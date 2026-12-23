"""Check the README's design claims against the shipped UiPath package and log.

Run from anywhere: python verify/check_claims.py   (Python 3.9+, no installs)
"""
import html
import io
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "solution" / "StudentHelpdeskAutomation-1.0.0.zip"
STUDENTS = ROOT / "sample-data" / "StudentDatabase.xlsx"
LOG = ROOT / "sample-data" / "QueriesAddressed.xlsx"


def load_package(path):
    """Return the BPMN text and each agent's definition from the solution zip."""
    bpmn, agents = None, {}
    with zipfile.ZipFile(path) as outer:
        for name in outer.namelist():
            if not name.endswith(".nupkg"):
                continue
            with zipfile.ZipFile(io.BytesIO(outer.read(name))) as inner:
                for item in inner.namelist():
                    if item.endswith("Process.bpmn"):
                        bpmn = inner.read(item).decode("utf-8")
                    elif item.endswith("content/agent.json"):
                        agent = json.loads(inner.read(item).decode("utf-8-sig"))
                        agents[agent["name"]] = agent
    return bpmn, agents


def parse_process(bpmn):
    """Return {step name: inputs} and the step names in execution order."""
    names, inputs = {}, {}
    for block in re.findall(r"<bpmn:(?:service|user)Task .*?</bpmn:(?:service|user)Task>", bpmn, re.S):
        step = re.search(r'id="([^"]+)" name="([^"]+)"', block)
        names[step[1]] = step[2]
        inputs[step[2]] = " ".join(re.findall(r'target="bodyField"><!\[CDATA\[(.*?)\]\]>', block, re.S))
    following = {}
    for tag in re.findall(r"<bpmn:sequenceFlow [^>]*>", bpmn):
        following[re.search(r'sourceRef="([^"]+)"', tag)[1]] = re.search(r'targetRef="([^"]+)"', tag)[1]
    order, node = [], following.get("Event_start")
    while node in names and names[node] not in order:
        order.append(names[node])
        node = following.get(node)
    return inputs, order


def read_rows(path):
    """Read the first worksheet as a list of dicts, using only the standard library."""
    with zipfile.ZipFile(path) as book:
        text = lambda xml: html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", xml)))
        shared = []
        if "xl/sharedStrings.xml" in book.namelist():
            shared = [text(s) for s in re.findall(r"<si>(.*?)</si>", book.read("xl/sharedStrings.xml").decode("utf-8"), re.S)]
        sheet = book.read("xl/worksheets/sheet1.xml").decode("utf-8")
    table = []
    for row in re.findall(r"<row .*?</row>", sheet, re.S):
        cells = {}
        for attrs, body in re.findall(r"<c ([^>]*?)(?:/>|>(.*?)</c>)", row, re.S):
            column = re.search(r'r="([A-Z]+)', attrs)[1]
            value = re.search(r"<v>(.*?)</v>", body or "")
            if 't="inlineStr"' in attrs:
                cells[column] = text(body)
            elif value:
                cells[column] = shared[int(value[1])] if 't="s"' in attrs else value[1]
        table.append(cells)
    header = table[0]
    return [{header[c]: v for c, v in row.items() if c in header} for row in table[1:] if row]


def main():
    bpmn, agents = load_package(PACKAGE)
    inputs, order = parse_process(bpmn)
    students = {s["Email"]: s for s in read_rows(STUDENTS)}
    log = {r["Category"]: r for r in read_rows(LOG) if "Category" in r}

    readers = [step for step, args in inputs.items() if "vars.outEmailBody" in args]
    with_records = [name for name, agent in agents.items() if agent["resources"]]
    lookup = json.loads(inputs["DataExtractionAgent"])
    writer = json.loads(inputs["QueryResponseAgent"])
    review = order.index("AdminApproval App")

    exam, fee = log["Exam Eligibility"], log["Fee Inquiry"]
    exam_record, fee_record = students[exam["Student Email"]], students[fee["Student Email"]]
    amount = lambda key: f"{int(float(fee_record[key])):,}"
    facts = {
        "attendance": f"{int(float(exam_record['AttendancePercentage']))}%" in exam["Reply"],
        "eligibility": exam_record["ExamEligibility"].lower() in exam["Reply"].lower(),
        "fee total": amount("FeeTotal") in fee["Reply"],
        "fee paid": amount("FeePaid") in fee["Reply"],
        "fee balance": amount("FeeBalance") in fee["Reply"],
        "last payment": fee_record["LastPaymentDate"].startswith("2025-11-14") and "14th November 2025" in fee["Reply"],
    }

    checks = [
        ("Only the classifier receives the student's email text", readers == ["CategoryClassifyAgent"]),
        ("Records are looked up by the sender's address", lookup["studentEmail"] == "=vars.outEmailAddress"),
        ("Only the extraction agent is connected to student records", with_records == ["DataExtractionAgent"]),
        ("The reply agent receives the extracted fields and nothing else", writer == {"fieldsExtracted": "=vars.fieldsExtracted"}),
        ("Administrator review comes before writing and sending",
         review < order.index("QueryResponseAgent") < order.index("SendEmailResponse")),
        (f"Facts in the logged replies match the records: {sum(facts.values())} of {len(facts)}", all(facts.values())),
    ]
    for claim, passed in checks:
        print("PASS" if passed else "FAIL", "-", claim)
    return 0 if all(passed for _, passed in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
