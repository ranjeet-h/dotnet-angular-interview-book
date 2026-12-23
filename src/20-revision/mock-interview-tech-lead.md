# Mock interview: tech lead

> Type: Guide · Checked on: 2026-12-22

A practice interview of about 60 minutes for a lead role. The interviewer cares about your judgement as much as your code.

## How to use this page

Prepare three true stories first: a system you built, a production problem and a time you helped a teammate. Answer out loud. Give each answer a mark from 0 to 2.

## Round 1: your system (15 minutes)

### 1. Present a system you know well.

Start with the users and the problem. Then draw the main parts. Name one choice you would change today. Read: [Presenting a system](../18-lead-architect/presenting-a-system-you-built.md).

### 2. Why did you choose that database and that design?

Give the options you had, the limits and the trade-off. "We always use it" is a weak answer. Read: [Choosing technology](../18-lead-architect/choosing-technology.md).

## Round 2: design (15 minutes)

### 3. Design leave and attendance for 20,000 employees.

Ask about rules, peak times and reports first. Then give the data model, the APIs, approvals and failure cases. Read: [Leave and attendance](../15-system-design/design-a-leave-and-attendance-system.md).

### 4. Would you split a large application into microservices?

Say what problem the split solves and what it costs. A modular monolith is often a good step. Read: [Monolith and microservices](../11-design-architecture/monolith-vs-microservices.md).

## Round 3: delivery and quality (10 minutes)

### 5. A manager wants a date for a vague feature. What do you do?

Ask questions, split the work, give a range and name the risks. Read: [Estimation and planning](../18-lead-architect/estimation-and-planning.md).

### 6. How do you run code reviews?

Automate style checks. Review design, safety and tests. Comment on the code, not the person. Read: [Code reviews](../18-lead-architect/code-reviews-and-coding-standards.md).

### 7. How do you record a technical decision?

Write a short note with the context, options, decision and results. Read: [ADRs](../18-lead-architect/technical-decisions-and-adrs.md).

## Round 4: people and incidents (15 minutes)

### 8. Production is down and you are in charge. What are your first steps?

Name one lead for the incident, reduce harm, share updates at set times and write things down. Read: [Leading an incident](../18-lead-architect/leading-through-a-production-incident.md).

### 9. A teammate keeps missing deadlines. What do you do?

Talk in private, find the cause, agree on small goals and check again. Read: [Mentoring and hiring](../18-lead-architect/mentoring-and-hiring.md).

### 10. A client asks for a change that will break the release date.

Explain the cost in plain words and offer choices. Let the owner decide. Read: [Talking with managers and clients](../18-lead-architect/talking-with-managers-clients-and-other-teams.md).

### 11. How should a team use AI coding assistants?

Say which work suits them, who reviews the output and what data must never be pasted. Read: [AI assistants at work](../18-lead-architect/using-ai-coding-assistants-at-work.md).

## Close (5 minutes)

### 12. What will you ask us?

Ask what the team needs from a lead in the first 6 months. Ask how decisions are made.

## Likely follow-ups for rounds 1 to 4

| Q | Follow-up | A short good reply |
| --- | --- | --- |
| 1 | What breaks first at ten times the load? | Name one part and how you know. |
| 2 | Who disagreed? | Say their concern fairly, and what you did with it. |
| 3 | What would you cut for a first release? | Reports and rare rules, with approval kept. |
| 5 | What if they insist on one date? | Give it with the scope that fits and the risk. |
| 6 | A review has 60 comments. What now? | Talk first, then split the change. |
| 8 | When do you tell the client? | Early, with facts and the next update time. |

## Extra set: second sitting (about 30 minutes)

### 13. How do you decide what goes into a sprint?

Priority from the product owner, the team's past pace and the state of each item. Leave room for support.

**Follow-up:** Who can add work mid-sprint?

### 14. How do you reduce bugs reaching production?

Small pull requests, tests on risky paths, automated checks and a staging run. Then study the escapes.

**Follow-up:** Which number shows it is working?

### 15. Your team dislikes a new process. What do you do?

Ask what hurts. Keep the goal, change the steps and set a date to review.

**Follow-up:** When do you drop it?

### 16. How do you handle a senior developer who works alone?

Talk privately. Agree on reviews and short design notes. Give them a mentoring role.

**Follow-up:** What if they refuse?

### 17. How do you keep security in daily work?

Scan dependencies, review for access checks and keep secrets out of code. Run a short threat talk for new features.

**Follow-up:** Which check blocks a merge?

### 18. A feature is late and the client is upset. What do you say?

The fact, the reason in one line, what is ready and the new date with confidence. Then what changed to avoid a repeat.

**Follow-up:** Do you offer to compensate?

### 19. How do you share the on-call load fairly?

A written rota, rest after night work and run books. Count the alerts and fix the noisy ones.

**Follow-up:** What if only one person can fix it?

### 20. How do you plan a move off .NET Framework over a year?

Inventory, blockers, a first small slice and a release after each step. Show the business the support dates.

**Follow-up:** What if a library has no replacement?

### 21. How do you measure your own success as a lead?

The team ships safely, people grow and fewer things depend on you.

**Follow-up:** What feedback did you last get?

### 22. What would you stop doing in your current team?

Name a real habit, why it costs and how you would replace it. Speak without blaming anyone.

**Follow-up:** Have you suggested it?

## Role play (10 minutes)

**Scene:** it is Thursday evening. Release is Friday. Testing finds that some claim totals are wrong for one client.

A strong candidate does these, in order:

1. Ask how many are affected and whether money has moved.
2. Stop the release, or remove that part behind a flag.
3. Name one person to find the cause and one to check the data.
4. Tell the manager and client the same facts.
5. Give the next update time.
6. After the fix, add a test with the failing data.

**Model opening:** "I cannot promise the fix yet. I can promise that wrong totals will not go out tomorrow. You will hear from me at 10 tomorrow."

**Weak answer:** "We will fix it overnight and release." It hides risk and skips checking the data.

## What a strong candidate does

- Tells stories with a clear own action and a result.
- Weighs people, time and risk together.
- Changes their view when new facts appear.

## Score yourself

There are 44 marks in total over both sittings. Give 0, 1 or 2 per question.

- 35 to 44: ready.
- 25 to 34: tighten your three stories and retry.
- Below 25: read Part 18 again and write each story in STAR form.
