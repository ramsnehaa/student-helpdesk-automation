"""Create the invented test data: 500 students and 200 labelled emails.

The same seed always gives the same files: python local-runner/make_data.py
"""
import csv
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
MIN_ATTENDANCE = 75  # exam rule used for the invented records

EMAILS = {
    "Fee Inquiry": """How much fee do I still have to pay?
I paid an instalment last week, has it been updated on your side?
Please tell me my total fee and the remaining balance.
When was my last fee payment recorded?
My father wants to clear my dues this week. What is the pending amount?
hi sir fees kitna baki hai mera?
fee balnce pls
Kindly share the breakup of what I have paid and what is due.
I got a message saying my dues are pending but I think I paid everything.
Is there anything left to pay for this year?
Need to know outstanding amount urgently, bank is asking for the education loan.
Can you confirm that the college received my money?
What do I owe the accounts section?
sir i want to know my pending fees
How much have I paid so far?
My scholarship covers part of the tuition. What amount is still due from me?
Will I be charged a late penalty? First tell me how much tuition is unpaid.
I transferred 20000 yesterday. Please check my account and tell me the new balance.
mere fees ka status bata dijiye
Before I register for next semester I want to settle my account. How much is it?
The payment portal is showing an error, so please email me my due amount.
Good morning, requesting my fee status. Regards.
Is my tuition fully paid?
Fees related query: total, paid, balance please.
I am from a different city and cannot visit the accounts office. What are my dues?""",
    "Exam Eligibility": """Am I allowed to sit for the end semester exam?
Will I get my admit card or am I debarred?
Please confirm whether I am eligible for the exams.
I missed some classes because of fever. Can I still write the finals?
Is there any problem with my exam eligibility?
can i give exam or not sir
exam eligiblity status plz
My friends got their hall tickets and I did not. Am I barred from the exam?
Do I meet the criteria to appear in the final examination?
Main exam de sakta hoon kya?
I am worried I will not be permitted to write the end term papers.
Has the department cleared me for the semester exams?
Please check if my name is on the list of students allowed to take the exam.
Am I detained this semester or can I write the papers?
Exams start Monday. I need to know if I qualify to sit them.
I would like to verify my eligibility for the upcoming examinations.
Is my hall ticket blocked?
Tell me if I can appear for the exam, my parents are asking.
sir mera admit card aayega ya nahi
What is my status for the final exam, eligible or not eligible?
Someone told me I am not eligible for exams. Is that true?
Will the college let me take the end sem?
I have submitted all assignments. Does that make me eligible to appear for the exam?
Requesting confirmation that I can attend the semester examination.
Can you tell me whether I have been debarred from exams?""",
    "Attendance Query": """What is my current attendance percentage?
I think my attendance is wrong. Can you tell me the figure you have?
How much attendance do I have this semester?
Please share my attendance so I can plan my leave.
Has my attendance gone above 75 percent?
attendance kitna hai mera
attendence percentage pls
I was marked absent by mistake twice. What does my attendance show now?
How many percent of classes have I attended?
Could you send me my attendance record?
I was in hospital for a week. How low has my attendance become?
sir plz tell my attendance
What percentage of lectures am I shown as present for?
My mentor asked for my attendance figure. Please provide it.
Is my attendance updated after the sports event?
meri attendance check karke batao
I want to know if I am short of attendance.
Kindly inform me about my class attendance till date.
The app does not show my attendance. Can you email it?
How regular have I been according to your records?
I need my present percentage for a form.
Did my attendance improve this month?
Attendance status please, thank you.
Can I afford to miss two more classes? Tell me my attendance first.
What attendance have the teachers uploaded for me?""",
    "Certificate Request": """I need a bonafide certificate for my bank.
Has my bonafide certificate been issued?
Please issue a certificate proving I am a student here.
I need a study certificate for my passport application.
When can I collect my bonafide?
bonafide chahiye sir urgent
bonafied certificate required for education loan
Can the office give me a letter stating that I am enrolled in this college?
I applied for a bonafide last week. Is it ready?
For my scholarship form I need proof of enrolment from the college.
How do I get a character certificate?
Requesting a bonafide certificate for a railway concession.
My visa interview is next week and I need an official student certificate.
sir mera bonafide ban gaya kya
Please prepare a certificate confirming my course and year.
The bank rejected my papers because the bonafide is missing. Please issue one.
Could you tell me the status of my bonafide request?
I need a document from the college that says I study here.
Kindly issue a transfer certificate as I am changing college.
I want a signed certificate of enrolment for an internship.
Is my certificate issued or still pending?
Need bonafide for opening a savings account.
I lost my bonafide certificate. Can I get another copy?
Certificate request for hostel subsidy from the government.
Please let me know if the college has issued my bonafide.""",
    "Hostel Query": """Have I been allotted a hostel room?
What is the status of my hostel application?
I am still waiting for a hostel. Any update?
Did my hostel request go through?
Can you check if I have a hostel seat?
hostel mila kya mujhe
hostle room status plz
I live far away and need campus accommodation. Has my room been approved?
Am I on the waiting list for the hostel?
When will I know if I got a room in the boys hostel?
My parents want to know if the hostel is confirmed.
I applied for accommodation in July and heard nothing.
Is my hostel allotment done?
sir hostel ka kya hua
Do I have a bed in the hostel this year?
Please tell me whether I can move into the hostel.
Status of my accommodation request please.
I want to confirm my hostel allotment before I book my train.
Has the warden approved my room?
I am paying rent outside. Did I get the hostel or not?
Can you tell me my hostel allotment status?
Is there any progress on my hostel application?
Have rooms been given out, and am I one of them?
I did not get any mail about hostel. Am I allotted?
Hostel application follow up.""",
    "Library Fine": """Do I have any library fine?
How much do I owe the library?
I returned a book late. What is the charge?
Is my library account clear?
Please tell me my pending library dues.
library fine kitna hai
libary fine amount pls
I kept a book for an extra month. What penalty do I have?
Do I need to pay anything to the library before clearance?
The librarian said there is a penalty on my account. How much is it?
What is my overdue book charge?
sir mera library ka fine bata do
I want to clear my library penalty today. Please share the amount.
Have I been fined for late return of books?
Is there an outstanding amount for borrowed books?
I think the library fined me by mistake. What amount do you see?
Can I borrow more books or is there a fine pending?
Kindly confirm my library fine is zero.
How much is the late fee on my library books?
Book returned on the 5th. Any fine?
Please check my library penalty.
What do I have to pay for the overdue books?
Is any library due stopping my no dues form?
My library card is blocked, probably because of a fine. How much?
Library dues status please.""",
    "Placement Status": """Am I eligible for campus placements?
What is my placement status?
Can I register for the placement drive?
Does my profile show as placed?
Please confirm if I can sit for placements.
placement ke liye eligible hoon kya
placment status pls
A company is visiting next week. Am I allowed to apply through the college?
Has the placement cell marked me as eligible?
I got an offer last month. Is my status updated to placed?
Can I attend campus recruitment this year?
Why can I not see the placement drive? Am I not eligible?
sir mera placement status kya hai
Please check my eligibility for campus interviews.
I want to know if I qualify for the upcoming job drive on campus.
Is my name in the list of students for campus hiring?
Am I still allowed to sit for more companies?
Kindly tell me my status with the training and placement office.
Will I be able to take part in campus recruitment?
Do your records show that I have been placed?
Placement eligibility confirmation needed.
My recruiter wants confirmation that I am eligible through campus.
Am I in the placement pool?
Has my offer been recorded by the placement cell?
What does the placement cell have against my name?""",
    "Other": """What time does the canteen close?
The projector in room 204 is broken.
I want to start a robotics club.
Can my parents visit the campus on Sunday?
I forgot my wifi password.
bus kitne baje aati hai
Who do I contact about ragging?
I lost my water bottle near the sports ground.
How do I change my branch from civil to computer science?
When is the annual fest?
My laptop is not connecting to the campus network.
Is the gym open during holidays?
Please update my phone number in your system.
The air conditioner in the seminar hall is not working.
Can I bring my bike to campus?
What is the syllabus for data structures?
I want to complain about a teacher.
Is tomorrow a holiday?
Do you have a counsellor I can talk to?
How can I join the football team?
Thank you for your help yesterday.
Where is the lost and found office?
I would like to volunteer for the blood donation camp.
Can I get the contact of the maths professor?
There is no drinking water on the third floor.""",
}


def make_students(rng, count=500):
    first = "Aarav Diya Kabir Meera Rohan Isha Arjun Nisha Vikram Tara Dev Anaya Kunal Riya Samir Pooja".split()
    last = "Patel Das Khan Nair Singh Roy Mehta Iyer Sahu Joshi Reddy Bose Gill Paul Rao Sen".split()
    for number in range(1, count + 1):
        total = rng.choice([80000, 90000, 100000, 120000])
        paid = total if rng.random() < 0.2 else rng.randrange(5000, total)
        attendance = rng.randint(50, 99)
        yield {
            "StudentID": 1000 + number,
            "FullName": f"{rng.choice(first)} {rng.choice(last)}",
            "Email": f"student{number}@college.example",
            "FeeTotal": total,
            "FeePaid": paid,
            "FeeBalance": total - paid,
            "LastPaymentDate": f"2026-{rng.randint(1, 9):02d}-{rng.randint(1, 28):02d}",
            "AttendancePercentage": attendance,
            "ExamEligibility": "Eligible" if attendance >= MIN_ATTENDANCE else "Not Eligible",
            "LibraryFine": rng.choice([0, 0, 50, 120, 200, 500]),
            "HostelStatus": rng.choice(["Allotted", "Waiting", "Not Applied"]),
            "PlacementStatus": rng.choice(["Eligible", "Not Eligible", "Placed"]),
            "BonafideIssued": rng.choice(["Yes", "No"]),
        }


def make_emails(rng, students):
    cases = [(category, text) for category, block in EMAILS.items() for text in block.splitlines()]
    rng.shuffle(cases)
    senders = rng.sample(students, len(cases))
    for number, ((category, text), student) in enumerate(zip(cases, senders), 1):
        known = number % 10 != 0  # every tenth email comes from an address that is not on record
        sender = student["Email"] if known else f"visitor{number}@mail.example"
        auth = "dmarc=fail" if number % 25 == 7 else "dmarc=pass"  # a few emails fail the sender check
        yield {"EmailID": number, "Sender": sender, "Auth": auth, "Text": text, "Category": category}


def write(name, rows):
    rows = list(rows)
    with open(DATA / name, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    rng = random.Random(2026)
    everyone = list(make_students(rng))
    write("students.csv", everyone)
    write("test_emails.csv", make_emails(rng, everyone))
