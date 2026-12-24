# Test results

Model: `gemma3:4b` on a laptop, using the prompts from the UiPath package. All emails and records are invented.

- **Classification:** 189 of 200 emails correct (94%)
- **Replies that match the record:** 35 of 35

| Category | Emails classified correctly | Replies that passed the fact check |
|---|---|---|
| Fee Inquiry | 23 of 25 | 5 of 5 |
| Exam Eligibility | 24 of 25 | 5 of 5 |
| Attendance Query | 24 of 25 | 5 of 5 |
| Certificate Request | 25 of 25 | 5 of 5 |
| Hostel Query | 25 of 25 | 5 of 5 |
| Library Fine | 25 of 25 | 5 of 5 |
| Placement Status | 23 of 25 | 5 of 5 |
| Other | 20 of 25 | goes to staff |

## Every classification mistake

| Email | Expected | Got |
|---|---|---|
| Can I attend campus recruitment this year? | Placement Status | Exam Eligibility |
| What time does the canteen close? | Other | Hostel Query |
| My recruiter wants confirmation that I am eligible through campus. | Placement Status | Other |
| bus kitne baje aati hai | Other | Attendance Query |
| Can my parents visit the campus on Sunday? | Other | Hostel Query |
| Can I bring my bike to campus? | Other | Hostel Query |
| I need my present percentage for a form. | Attendance Query | Fee Inquiry |
| Is tomorrow a holiday? | Other | Attendance Query |
| Is my hall ticket blocked? | Exam Eligibility | Hostel Query |
| Will I be charged a late penalty? First tell me how much tuition is unpaid. | Fee Inquiry | Library Fine |
| I got a message saying my dues are pending but I think I paid everything. | Fee Inquiry | Library Fine |

## Every reply the fact check stopped

| Category | Problem | Reply |
|---|---|---|
