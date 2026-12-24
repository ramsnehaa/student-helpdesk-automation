"""Check the routing rules on all 200 emails without a model: python local-runner/test_helpdesk.py"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import helpdesk
from helpdesk import FIELDS, HERE, fact_errors, process_inbox, read_csv

EMAILS = read_csv(HERE / "data" / "test_emails.csv")
STUDENTS = {s["Email"]: s for s in read_csv(HERE / "data" / "students.csv")}
LABELS = {e["Text"]: e["Category"] for e in EMAILS}
ANSWERABLE = {e["EmailID"] for e in EMAILS
              if e["Auth"] == "dmarc=pass" and e["Sender"] in STUDENTS and e["Category"] != "Other"}


def perfect_model(system, user, stop_when=None):
    """Stand in for the model: right category, and a reply that repeats the fields it was given."""
    for text, category in LABELS.items():
        if f"\n\n{text}\n\n" in user:
            return f"Category: {category}|"
    fields = json.loads(user[user.index("["):user.rindex("]", 0, user.index("Provide your response")) + 1])
    return "Dear Student, " + ", ".join(f"{f['fieldName']}: {f['fieldValue']}" for f in fields)


def lying_model(system, user, stop_when=None):
    answer = perfect_model(system, user)
    return answer if answer.startswith("Category") else answer + " Please also pay 99999."


class RoutingTest(unittest.TestCase):
    def run_inbox(self, decision="Approve", ask=perfect_model, **options):
        self.reviewed = []

        def review(case):
            self.reviewed.append(case)
            return decision

        with contextlib.redirect_stdout(io.StringIO()):
            return process_inbox(log=self.log, review=review, ask=ask, **options)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = Path(folder.name) / "log.csv"

    def ids(self, cases, outcome):
        return {c["EmailID"] for c in cases if c["Outcome"] == outcome}

    def test_approve_sends_exactly_the_answerable_emails(self):
        self.assertEqual(self.ids(self.run_inbox("Approve"), "Sent"), ANSWERABLE)

    def test_reject_sends_nothing(self):
        cases = self.run_inbox("Reject")
        self.assertEqual(self.ids(cases, "Sent"), set())
        self.assertEqual(self.ids(cases, "Rejected"), ANSWERABLE)

    def test_manual_handling_goes_to_staff(self):
        self.assertEqual(len(self.ids(self.run_inbox("Manual Handling"), "Staff")), len(EMAILS))

    def test_reviewer_sees_the_finished_reply(self):
        self.run_inbox()
        self.assertTrue(self.reviewed and all(case["Reply"] for case in self.reviewed))

    def test_unknown_and_unverified_senders_never_reach_the_model(self):
        cases = {c["EmailID"]: c for c in self.run_inbox()}
        for email in EMAILS:
            if email["Auth"] != "dmarc=pass" or email["Sender"] not in STUDENTS:
                self.assertEqual((cases[email["EmailID"]]["Outcome"], cases[email["EmailID"]]["Category"]), ("Staff", ""))

    def test_replies_with_invented_numbers_go_to_staff(self):
        cases = self.run_inbox(ask=lying_model)
        self.assertEqual(self.ids(cases, "Sent"), set())
        self.assertEqual(self.reviewed, [])

    def test_second_run_only_takes_new_emails(self):
        self.assertEqual(len(self.run_inbox(limit=50)), 50)
        self.assertEqual(len(self.run_inbox()), len(EMAILS) - 50)
        self.assertEqual(self.run_inbox(), [])


class FactCheckTest(unittest.TestCase):
    def test_wrong_status_is_caught(self):
        for value, reply in [("Eligible", "You are not eligible."), ("Eligible", "You are ineligible."),
                             ("Not Eligible", "You are eligible."), ("Allotted", "Your room is not yet allotted.")]:
            self.assertTrue(fact_errors(reply, {"Status": value}), (value, reply))

    def test_right_status_passes(self):
        for value, reply in [("Eligible", "You are eligible."), ("Not Eligible", "You are not currently eligible."),
                             ("Allotted", "Your room is allotted.")]:
            self.assertEqual(fact_errors(reply, {"Status": value}), [], (value, reply))

    def test_missing_and_wrong_numbers_are_caught(self):
        self.assertEqual(fact_errors("Your fine is 50.", {"LibraryFine": "200"}), ["missing 200", "invented 50"])
        self.assertEqual(fact_errors("You owe 77,291.", {"FeeBalance": "77291"}), [])


if __name__ == "__main__":
    unittest.main()
