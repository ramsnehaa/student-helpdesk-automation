# Student Helpdesk Automation

**Answers student emails about fees, exams and attendance from their own records, with an administrator reviewing every case. Built for university helpdesk teams.**

`UiPath Automation Cloud` `BPMN` `Agent Builder` `Action Center` `UiPath Apps` `Gmail` `Google Sheets`

[**Watch the demo**](https://www.linkedin.com/posts/sneha-ram-7a211239b_uipath-agenticautomation-rpa-activity-7433563059056734208-JJsP) · [How it works](#how-it-works) · [Key decision](#key-decision-no-agent-holds-everything) · [Results](#results) · [In progress](#in-progress) · [Run it](#run-it)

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

| What I measured | Result | Tested on |
|---|---|---|
| Emails put in the right category | **189 of 200** | 200 invented emails, 25 per category, including typos, Hinglish and indirect questions |
| Replies whose facts match the student record | **35 of 35** | 5 replies for each of the 7 answerable categories |
| Reject, Manual Handling, unknown sender and wrong-number cases handled correctly | **10 of 10 checks pass** | Routing checks on all 200 emails and 500 invented student records, with a stand-in for the model |
| Full UiPath run, including human review | **1 min 49 s** | 1 recorded run |

**How I tested:** the [local runner](local-runner/helpdesk.py) takes the classification and reply prompts straight from the UiPath package and runs them on a small open model, Gemma 3 4B, on a laptop. The UiPath agents use GPT-4o, so these scores describe the prompts on Gemma, not the live UiPath process.

**What it got wrong:** 5 of the 11 mistakes were general questions given a student category, such as "What time does the canteen close?" sorted as a hostel query. The fact check cannot catch a wrong category, which is why a person still reviews each reply. [Every result and every mistake is listed here](local-runner/results/summary.md).

The UiPath package is checked separately. [`verify/check_claims.py`](verify/check_claims.py) confirms the data separation above and that both replies logged by the UiPath run match their records.

## In progress

Version 1.0.0 in UiPath runs end to end, from email to logged reply. Testing it showed me what to improve. The updates below already work in the local runner, and moving them into the UiPath process is in progress:

| Area | UiPath version 1.0.0 | Working in the local runner |
|---|---|---|
| Review decision | Approve, Reject and Manual Handling all continue to the reply | Reject sends nothing, Manual Handling goes to staff |
| Reply preview | The case is reviewed before the reply is written | The reviewer sees the finished reply |
| Wrong facts | Relies on the reviewer | Numbers and statuses are checked against the record before review |
| Unknown senders | Follow the normal path | Go to staff before any model is called |
| Sender identity | Trusts the sender's address | Emails that fail the mail provider's check go to staff |
| Starting a run | By hand, one email at a time | One call processes the whole inbox, once or on a schedule |

## Run it

### Whole inbox, one command

Needs Python 3.9+ and [Ollama](https://ollama.com) with `ollama pull gemma3:4b`. There is nothing else to install, and no email is sent.

```console
python local-runner/helpdesk.py              # process every new email and review each reply
python local-runner/helpdesk.py --every 60   # check for new emails every 60 minutes
python local-runner/test_helpdesk.py         # run the routing checks, no model needed
```

From Python it is one function: `process_inbox()`. Emails already in the log are skipped.

### In UiPath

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
