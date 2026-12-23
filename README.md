# Student Helpdesk Automation

**Answers student emails about fees, exams and attendance from their own records, with an administrator reviewing every case. Built for university helpdesk teams.**

`UiPath Automation Cloud` `BPMN` `Agent Builder` `Action Center` `UiPath Apps` `Gmail` `Google Sheets`

[**Watch the demo**](https://www.linkedin.com/posts/sneha-ram-7a211239b_uipath-agenticautomation-rpa-activity-7433563059056734208-JJsP) · [How it works](#how-it-works) · [Key decision](#key-decision-no-agent-holds-everything) · [Results](#results) · [Run it](#run-it)

## The problem

"Can I sit my exam?" "How much of my fee is left?" The answers already sit in the student record, but each reply is manual work: open the mailbox, find the student, check the right fields, write the email, note it down.

Every reply also hands out part of a private record, so speed alone is not enough. The wrong student must not get the wrong data.

## What I built

I designed and built the complete solution:

- **1 BPMN process** that runs the case from start to finish
- **3 AI agents** that classify the email, find the student's data and write the reply
- **3 RPA workflows** that read the email, send the reply and log the case
- **1 approval app** where an administrator reviews the case

## How it works

![The BPMN process in UiPath Studio Web: seven steps from email intake to log](docs/images/bpmn-process.png)

1. **Read:** a robot picks up an unread email from Gmail.
2. **Classify:** an agent sorts it into one of 8 categories and explains why.
3. **Look up:** an agent finds the student and selects only the fields that category needs.
4. **Review:** the process pauses until an administrator completes the case in Action Center.
5. **Reply:** an agent writes the answer from those fields, and a robot sends it.
6. **Log:** a robot records the time, category, summary, status and reply in Google Sheets.

**The review step**

<img src="docs/images/admin-review.png" width="620" alt="Approval form showing the extraction status, the agent's explanation, a reviewer comment and the Approve, Reject and Manual Handling buttons">

**The reply the student received**

<img src="docs/images/reply-email.png" width="760" alt="Reply email telling the student that their attendance is 72% and does not meet the exam eligibility criteria">

## Key decision: no agent holds everything

The simplest design is one agent with the inbox, the student database and a send button. It also puts a stranger's email and everyone's records inside the same prompt. I split the work so that no agent has all three:

| | Reads the student's email | Can open student records | Writes the reply |
|---|:---:|:---:|:---:|
| Classification agent | **Yes** | No | No |
| Extraction agent | No | **Yes** | No |
| Response agent | No | No | **Yes** |

Records are looked up by the address the email came from, not by a name or ID typed in the message.

**The cost:** three agents to run and maintain instead of one, and the response agent cannot see how the student worded the question.

## Results

| What I checked | Result | Based on |
|---|---|---|
| Facts in the replies match the student record | **6 of 6** | 2 logged cases: one exam, one fee |
| Student data used in a reply | **2 and 4 of 21 columns** | The same 2 cases |
| Time from start to finish, including human review | **1 min 49 s** | 1 recorded run |
| Data separation in the table above | **Holds** | The process and agent files in the solution package |

**How I tested:** I sent emails to a live Gmail inbox and ran them through the full process, using 20 invented student records. A script then compares the logged replies with the records and checks the data separation. You can run it without a UiPath account:

```console
$ python verify/check_claims.py
PASS - Only the classifier receives the student's email text
PASS - Records are looked up by the sender's address
PASS - Only the extraction agent is connected to student records
PASS - The reply agent receives the extracted fields and nothing else
PASS - Administrator review comes before writing and sending
PASS - Facts in the logged replies match the records: 6 of 6
```

This is a small test of a working prototype, not an accuracy score. A 40-email labelled test across all 8 categories is [in progress](#in-progress).

## In progress

Version 1.0.0 runs end to end, from email to logged reply. Testing it showed me what to improve, and these updates are in progress:

| Area | Version 1.0.0 | Update in progress |
|---|---|---|
| Review decision | Approve, Reject and Manual Handling are saved, but all three continue to the reply | A gateway that stops rejected cases and sends manual ones to staff |
| Reply preview | The administrator reviews the case before the reply is written | Show the drafted reply for approval before it is sent |
| Unknown senders | "Student Not Found" follows the normal path | Route these cases to a person |
| Starting a run | Started by hand, one email at a time | Start automatically when an email arrives |
| Test data | All 20 sample students are marked not eligible for exams | Add eligible students and run the 40-email test |
| Sender identity | Lookup trusts the sender's address | Add a sender check before any record is opened |

## Run it

**Demo:** [video on LinkedIn](https://www.linkedin.com/posts/sneha-ram-7a211239b_uipath-agenticautomation-rpa-activity-7433563059056734208-JJsP)

You need a UiPath Automation Cloud tenant with Studio Web, Agent Builder and Action Center, plus a Google account.

1. Download the [solution package](solution/StudentHelpdeskAutomation-1.0.0.zip).
2. In Studio Web, choose **Import → Solutions** and upload it.
3. Reconnect Gmail and Google Sheets to your own account.
4. Add [`StudentDatabase.xlsx`](sample-data/StudentDatabase.xlsx) as the `StudentDatabase` context index, with one student's email changed to an address you can send from.
5. Create a Google Sheet with the same columns as [`QueriesAddressed.xlsx`](sample-data/QueriesAddressed.xlsx) and select it in `ListOfEmailsSent`.
6. Send a test email, run `AgenticFlow` and complete the task in Action Center.

---

**Sneha Ram**, UiPath Student Developer Champion · [LinkedIn](https://www.linkedin.com/in/ram-sneha/) · [GitHub](https://github.com/ramsnehaa)
