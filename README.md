# Student Helpdesk Automation

**A student emails a question. Three AI agents and three RPA robots read it, find the right record, bring in an administrator, send a personal reply and log the case.**

`UiPath Automation Cloud` `BPMN` `Agent Builder` `Action Center` `UiPath Apps` `Gmail` `Google Sheets`

[**Watch the demo**](https://www.linkedin.com/posts/sneha-ram-7a211239b_uipath-agenticautomation-rpa-activity-7433563059056734208-JJsP) · [See the output](#see-it-work) · [How it is built](#how-it-is-built) · [Import it](#run-it-yourself)

![The BPMN process in UiPath Studio Web: seven steps from email intake to log](docs/images/bpmn-process.png)

## Why it matters

"Can I sit my exam?" "How much of my fee is left?" The answers already exist in the student record. The delay comes from the work around them: open the mailbox, find the student, check the right fields, write a reply, note it down.

This system does that work and gives the administrator a prepared case to review.

| Step | By hand | With this system |
|---|---|---|
| Read and sort the email | Staff | Classification agent, 8 categories |
| Find the student's details | Staff search the records | Extraction agent matches the sender's email |
| Review the case | Staff | **Administrator, in one form** |
| Write the reply | Staff | Response agent, from the extracted fields |
| Send and record it | Staff | Two RPA workflows |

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

### Design decisions

- **Agents interpret, robots act.** Language work goes to agents. Sending and logging are fixed RPA steps, so they behave the same way every time.
- **Three focused agents, not one large one.** Each has a single job with a typed input and output, so a wrong result can be traced to its step.
- **Replies are grounded in the record.** The response agent receives only the extracted fields and is instructed to use nothing else.
- **A person is part of the process.** Replies can contain fee and eligibility details, so every case pauses in Action Center.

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
