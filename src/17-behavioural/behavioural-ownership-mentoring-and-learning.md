# Behavioural: ownership, mentoring and learning

> Type: F · Level: Senior · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## What they want to hear

With about 6 years of experience, interviewers expect more than finished tickets.

Common forms of this question:

- "Tell me about something you did without being asked."
- "Have you mentored a junior developer?"
- "How do you learn a new technology?"
- "What have you learned recently?"

They look for three things:

- **Ownership:** you see a problem and follow it to the end.
- **Mentoring:** you help others grow, not only give answers.
- **Learning:** you keep learning and use it at work.

## Answer shape (STAR)

Use [STAR](the-star-method.md). Keep one story for each of the three themes.

- For ownership, show how you noticed the problem and got agreement first.
- For mentoring, show what the other person can now do alone.
- For learning, show how you applied it, not only where you read it.

## Sample answer

**Ownership**

> "Our releases needed many manual steps, and we sometimes missed one. No one owned it. I asked my lead for a few hours each sprint. I moved the build and database scripts into an Azure DevOps pipeline. Releases became repeatable, and we stopped missing scripts."

**Mentoring**

> "A new developer was slow with Angular. I did not fix the code for him. We paired on one screen, and he typed. I explained Observables with a small example. In review, I wrote why, not only what to change. After a few weeks he built a screen on his own."

**Learning**

> "Our system is on .NET Framework 4.6.1. I wanted to learn modern .NET. I built a small copy of one of our APIs on ASP.NET Core. I compared dependency injection, configuration and middleware. Then I shared the notes with the team. It helped us plan which module to move first."

Use a project that you really built. If you have not built it, build a small one before the interview.

## More sample answers

These are samples. Claim only what you did.

### "Tell me about a time you went beyond your task."

> "While fixing a report I saw that errors were not logged with the user or request. Support asked us for steps every time. I added a request id to each log line and showed support how to search it. They now find most causes without us."

### "Tell me about something you improved for your team."

> "New joiners took days to run the project. I wrote a setup page and a script for sample data. The next person was running it on the first day."

### "How do you review a junior's code?"

> "I check correctness first, then security, then naming. I explain why, and I praise what is good. If there are many comments, I call them instead of writing a long list."

### "A junior is afraid to ask questions."

> "I ask them what they are stuck on during a short daily chat. I share my own past mistakes. I never mock a basic question."

### "What did you learn recently, and how?"

> "Signals in Angular. I read the official guide, then changed one small component in a test branch. I compared it with our RxJS version and noted when each fits."

### "How did you pick up something with no time?"

> "A task needed a background job library that I did not know. I read the start guide, built a tiny job and asked a teammate who had used it. Then I built the real one."

### A learning plan you can describe

1. Pick one topic tied to your work.
2. Read the official guide.
3. Build a very small example.
4. Explain it to a teammate.
5. Use it in one real change after review.

### "What is your biggest achievement?"

> "In our approval module, two users could approve the same claim. I found the cause, added a version check and wrote a test. Duplicate payment tickets for this stopped."

Pick one result with a clear effect on users or the team. Say your own part, then stop.

## A practice conversation

**Interviewer:** "What did you do without being asked?"

**You:** "Releases had manual steps and we missed some. I moved them into a pipeline."

**Interviewer:** "Did your lead approve it?"

**You:** "Yes. I asked for a few hours each sprint and showed the missed steps."

**Interviewer:** "What did you do when it failed the first time?"

**You:** "A secret was missing on the server. I added it to the pipeline settings and wrote it down."

**Interviewer:** "Who else can run it now?"

**You:** "Anyone in the team. I documented the steps and showed two people."

The last line shows that you built something for others, not only for yourself.

## Mentoring moments you may already have

| Moment | What you can say |
|---|---|
| A new joiner | "I set up their project and gave a small first task." |
| A code review | "I explained the reason behind a change." |
| A bug pairing | "I let them drive while I asked questions." |
| A team share | "I showed the team how we load data lazily in Angular." |

Small acts count. A story of one person who improved is enough.

## More questions in this group

### "How do you handle a task no one wants?"

> "I ask why it matters. Cleaning up old reports was dull, but it cut support questions. I made it a small weekly task and shared it."

### "Tell me about a time you asked for help."

> "I was stuck on a deployment error. After an hour I showed a teammate the log and what I had tried. They pointed to a missing permission."

Asking well is also ownership. It saves the team time.

## Your story (fill in)

- A problem no one owned: ______. I did ______. Now ______.
- A person I helped: ______. They struggled with ______. I ______. Now they can ______.
- A thing I learned this year: ______. I learned it by ______. I used it for ______.

## Follow-ups

- **"Did you have permission?"** Say yes, and how you got it. Ownership does not mean secret changes to production.
- **"What if a junior asks the same thing again?"** Try another example. Ask them to write a short note in their own words.
- **"How do you make time for mentoring?"** Set a fixed short slot, so your own work is not broken all day.
- **"How do you follow new releases?"** Name your real sources, such as official release notes.
- **"Do you use AI coding assistants?"** Say how you check the output, and follow company rules on code and data.

### Longer answers to the hard follow-ups

**"What if your improvement was rejected?"**

> "I ask what worries them. I offer a small trial on one module. If they still say no, I drop it and keep my notes."

**"How do you balance your tasks with helping others?"**

> "I set a fixed hour for questions. For urgent blocks I help at once. I tell my lead if helping takes too much time."

**"Tell me about someone you helped who did not improve."**

Be kind and factual. Say what you tried, such as pairing or smaller tasks, and that you asked the lead for help.

**"What will you learn next?"**

Name one topic and why, such as Azure basics for deployment or xUnit for tests.

## Good answer and weak answer

| Weak | Better |
|---|---|
| "I always help everyone." | One named example with a result |
| "I watch videos." | A small thing you built and used |
| "I took ownership of the whole project." | A clear piece that you led |
| "I fixed it for them." | What they can now do alone |

## Answers to avoid

- **"I do only what is assigned."** It is a weak signal at this level.
- **"I fixed it myself because others are slow."** It is not ownership or mentoring.
- **Naming a course you never finished.**
- **"I have no time to learn."** Say the small habit you do keep.
- **Claiming you led a team** when you only helped. Say what you truly did.
