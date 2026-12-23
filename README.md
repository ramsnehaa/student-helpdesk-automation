# Student Helpdesk Automation

**Every helpdesk reply hands out part of a student's private record. This system is designed around that fact.**

It takes a student's email from inbox to personal reply and log entry, using three AI agents, three RPA robots and one human review. The agent that reads the email cannot open the records. The agent that writes the reply sees neither.

`UiPath Automation Cloud` `BPMN` `Agent Builder` `Action Center` `UiPath Apps` `Gmail` `Google Sheets`

[**Watch the demo**](https://www.linkedin.com/posts/sneha-ram-7a211239b_uipath-agenticautomation-rpa-activity-7433563059056734208-JJsP) · [The idea](#the-idea) · [The proof](#the-proof) · [See the output](#see-it-work) · [Import it](#run-it-yourself)

![The BPMN process in UiPath Studio Web: seven steps from email intake to log](docs/images/bpmn-process.png)

## The idea

The simplest AI helpdesk is one agent with the inbox, the student database and a send button. It is quick to build, and it means a stranger's email and everyone's records meet inside the same prompt.

I split that agent into three, so that no single one holds everything:

| | Reads the student's email | Can open student records | Writes the reply |
|---|:---:|:---:|:---:|
| Classification agent | **Yes** | No | No |
| Extraction agent | No | **Yes** | No |
| Response agent | No | No | **Yes** |

What that changes:

- **Asking for someone else's record is not how lookup works.** The record is found by the address the email came from, not by a name or ID written in the message.
- **The reply contains little beyond the answer.** A student record has 21 columns. The exam reply in the log used 2 of them, and the fee reply used 4.
- **A person sits between the lookup and the reply.** Every case pauses in Action Center.

## The proof

These are properties of the shipped package, so you can check them without a UiPath account. [`verify/check_claims.py`](verify/check_claims.py) opens the solution zip, reads the process and agent definitions, and compares the logged replies with the student records.

```console
$ python verify/check_claims.py
PASS - Only the classifier receives the student's email text
PASS - Records are looked up by the sender's address
PASS - Only the extraction agent is connected to student records
PASS - The reply agent receives the extracted fields and nothing else
PASS - Administrator review comes before writing and sending
PASS - Facts in the logged replies match the records: 6 of 6
```

The last line covers the two cases in the sample log. It shows that those replies are correct; it is not an accuracy score.

## See it work

One case from the recorded demo, using invented student data.

**1. The student asks** whether they can appear for the end-semester exam.

**2. The agents prepare the case.** It is classified as *Exam Eligibility*, with a reason, and the matching student record is found.

**3. The process pauses for an administrator.**

<img src="docs/images/admin-review.png" width="620" alt="Approval form showing the extraction status, the agent's explanation, a reviewer comment and the Approve, Reject and Manual Handling buttons">

**4. The student gets a specific answer**, not a template acknowledgement.

<img src="docs/images/reply-email.png" width="760" alt="Reply email telling the student that their attendance is 72% and does not meet the exam eligibility criteria">

**5. The case is logged** with its timestamp, category, summary, status and the full reply. See [the log](sample-data/QueriesAddressed.xlsx).

The recorded run took **1 min 49 s** from process start to finish, including the human review.

## How it is built

```mermaid
flowchart LR
    A["Read email<br/>(robot)"] --> B["Classify<br/>(agent)"]
    B --> C["Extract student data<br/>(agent)"]
    C --> D{{"Administrator review<br/>(person)"}}
    D --> E["Write reply<br/>(agent)"]
    E --> F["Send email<br/>(robot)"]
    F --> G["Log case<br/>(robot)"]
```

| Component | Type | Job |
|---|---|---|
| `AgenticFlow` | BPMN process | Runs all seven steps and passes data between them |
| `StudentHelpDeskProcessor` | RPA workflow | Reads an unread Gmail message |
| `ClassifyCategoryAgent` | AI agent | Picks a category and explains the choice |
| `DataExtractionAgent` | AI agent | Finds the student and selects the relevant fields |
| `AdminApprovalApp` | UiPath App | Presents the case and captures the decision and comment |
| `MailResponseAgent` | AI agent | Writes the subject and body |
| `SendEmailResponse` | RPA workflow | Sends the reply through Gmail |
| `ListOfEmailsSent` | RPA workflow | Writes the case to Google Sheets |

The agents handle fee, exam eligibility, attendance, certificate, hostel, library fine and placement queries, plus an *Other* category.

### Other design decisions

- **Agents interpret, robots act.** Language work goes to agents. Sending and logging are fixed RPA steps, so they behave the same way every time.
- **Typed hand-offs.** Each agent has a defined input and output schema, so a wrong result can be traced to its step.
- **What the split does not cover.** The classifier's short explanation is passed on to the extraction agent, and lookup trusts the sender's address, so it relies on the mail provider to stop spoofing.

## Run it yourself

You need a UiPath Automation Cloud tenant with Studio Web, Agent Builder and Action Center, plus a Google account.

1. Download the [solution package](solution/StudentHelpdeskAutomation-1.0.0.zip).
2. In Studio Web, choose **Import → Solutions** and upload it.
3. Reconnect Gmail and Google Sheets to your own account.
4. Add [`StudentDatabase.xlsx`](sample-data/StudentDatabase.xlsx) as the `StudentDatabase` context index, with one student's email changed to an address you can send from.
5. Create a Google Sheet with the same columns as [`QueriesAddressed.xlsx`](sample-data/QueriesAddressed.xlsx) and select it in `ListOfEmailsSent`.
6. Send a test email, run `AgenticFlow` and complete the task in Action Center.

## Status and roadmap

Working prototype, version 1.0.0, run on sample data. Next:

- Route Reject and Manual Handling to their own paths. The decision is captured today, but all three outcomes continue to the reply.
- Start on email arrival. Runs are started manually today, one email at a time.
- Measure classification accuracy on a labelled test set.

## Author

Designed and built by **Sneha Ram**, UiPath Student Developer Champion. [LinkedIn](https://www.linkedin.com/in/ram-sneha/) · [GitHub](https://github.com/ramsnehaa)
