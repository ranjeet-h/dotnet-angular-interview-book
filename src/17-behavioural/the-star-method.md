# The STAR method

> Type: F · Level: Basic · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## What they want to hear

Questions that start with "Tell me about a time when" ask for a real story. The interviewer wants to know how you acted before. That is their best guess for how you will act next.

They check that:

- The story is real and has details.
- Your own actions are clear.
- There is a result.
- You learned something.

## Answer shape (STAR)

STAR is four parts, told in order.

| Part | What you say | Share of time |
|---|---|---|
| **S**ituation | Where and when, the background | Short |
| **T**ask | What you had to do | Short |
| **A**ction | The steps you took | Most of it |
| **R**esult | What changed, and what you learned | Short |

Think of telling a friend why you reached late. First the background, then what you had to do, then what you did, then how it ended.

Keep a full story within two minutes. About half of that time goes to Action.

## Sample answer

The question: "Tell me about a time you fixed a difficult bug."

> **Situation:** "Last year our monthly report sometimes showed wrong totals. It happened only in production."
>
> **Task:** "The finance team needed correct numbers before month end. I was asked to find the cause."
>
> **Action:** "I compared one wrong total with the raw rows. I found that a join returned some claims twice. A claim could have two active addresses. I wrote a test with that case. Then I changed the query to pick only the latest address. I also asked the team to add a rule that stops two active addresses."
>
> **Result:** "The totals matched finance from that month. I now test every report with duplicate child rows."

Notice the words "I compared", "I found" and "I wrote". The interviewer can see your work.

## More sample answers

Read the four parts in each one. Notice how short the Situation is. These are samples only.

### "Tell me about a time you disagreed."

> **S:** "We were adding export to a list screen." **T:** "We had to choose where to build the file." **A:** "My teammate wanted it in the request. I tried it with our largest data and it timed out. I showed the result and suggested a job." **R:** "We built the job. We now test with large data first."

### "Tell me about a time you missed something."

> **S:** "A new column was needed in production." **T:** "I owned the release." **A:** "The script was not in the pipeline, so the page failed. I told my lead, we rolled back, and I added the script to the pipeline." **R:** "The page came back quickly, and scripts now run with every deployment."

### "Tell me about a time you helped someone."

> **S:** "A new developer joined our Angular work." **T:** "I had to get them productive." **A:** "We paired on one screen while they typed. I explained Observables with a tiny example and wrote why in reviews." **R:** "In a few weeks they built a screen alone."

### "Tell me about a time you took a decision with little information."

> **S:** "A report was failing late in the evening, and my lead was away." **T:** "Finance needed it the next morning." **A:** "I checked the recent changes and saw a new filter. I disabled only that filter behind a setting and wrote down what I did." **R:** "The report ran. My lead agreed next day, and we fixed the filter properly."

## Turning a weak story into a strong one

| Weak line | Stronger line |
|---|---|
| "We had a performance issue and fixed it." | "I found one query that ran for every row and replaced it." |
| "It was a big problem." | "Agents could not open the claim list for an hour." |
| "Everyone was happy." | "Tickets about that screen stopped after the release." |
| "I learned a lot." | "I now check query plans for new list screens." |

### One story, many questions

| Story | Can also answer |
|---|---|
| Difficult bug | Problem solving, attention to detail |
| Conflict | Teamwork, communication, influence |
| Missed deadline | Failure, priorities, honesty |
| Automating a release | Ownership, initiative, improvement |

Change the opening line to fit the question. Do not change the facts.

## When you have no story

Do not invent one. Use a smaller real event, such as a review comment that changed your view. You can also say what you would do, and mark it clearly: "I have not faced that. If I did, I would..."

## A practice conversation

The interviewer often interrupts with short questions. Treat them as help. This is a sample.

**Interviewer:** "Tell me about a difficult bug."

**You:** "Our monthly report showed wrong totals. It happened only in production, near month end."

**Interviewer:** "What did you check first?"

**You:** "I compared one wrong total with the raw rows, claim by claim."

**Interviewer:** "What did you find?"

**You:** "A claim had two active addresses, so the join returned it twice."

**Interviewer:** "How did you stop it from returning?"

**You:** "A test with that case, a query that picks one address, and a rule in the database."

## Build a story from a ticket

Old tickets are the best memory aid. Open one and answer these.

| Question | Becomes |
|---|---|
| Who was affected? | Situation |
| What was I asked to do? | Task |
| What did I try, in order? | Action |
| What changed after release? | Result |
| What do I do differently now? | Learning |

Do this for six tickets on one quiet evening. You will not have to invent anything under pressure.

## Story types interviewers ask at about 6 years

| Theme | Typical question | What to show |
|---|---|---|
| Influence | "Tell me when you changed someone's mind." | Facts and patience |
| Ambiguity | "Tell me about an unclear requirement." | Questions you asked early |
| Feedback | "Tell me about hard feedback you got." | What you changed |
| Priority | "Tell me when you said no." | The reason and the offer you made |

### "Tell me about hard feedback you received."

> **S:** "My lead reviewed my first Angular module." **T:** "I had to take the comments and improve." **A:** "He said my components did too much. I asked for one example, then moved the data calls into a service." **R:** "The next review was much shorter, and testing became easier."

### "Tell me about an unclear requirement."

> **S:** "A ticket said 'show recent claims'." **T:** "I had to build it." **A:** "I asked how recent, for whom and in what order. The owner said the last thirty days, by the logged-in agent." **R:** "We built it once, with no rework."

## Your story (fill in)

Prepare six stories. One good story can answer many questions.

| Story theme | Your project and one-line note |
|---|---|
| A difficult bug | ______ |
| A conflict or disagreement | ______ |
| A failure or mistake | ______ |
| A tight deadline | ______ |
| Something you owned on your own | ______ |
| Helping or mentoring someone | ______ |

For each story, write four short lines:

- S: ______
- T: ______
- A: I ______, then I ______, then I ______.
- R: ______, and I learned ______.

Good results can be numbers, fewer tickets, saved hours or a happy user. Use only real ones.

## Follow-ups

- **"What would you do differently?"** Always have one honest answer.
- **"What did others do?"** Give credit in one line, then return to your part.
- **"How did you know it worked?"** Name the test, the log or the user feedback.
- **"Give me another example."** This is why you prepare six stories.

### Longer answers to the hard follow-ups

**"What was the hardest part?"**

Name one hard thing inside the Action, such as not being able to repeat the bug locally. Then say how you got past it.

**"How did you feel?"**

> "I was worried because it was my change. I focused on restoring the page first, and the worry went down."

One line about feelings is fine. Return to the actions.

**"Would your teammate tell the same story?"**

Tell it so they would agree. Do not make them look bad.

## Good answer and weak answer

The question is: "Tell me about a time you handled a production problem."

**Weak:**

> "We get many production issues. Our team always checks logs and fixes them quickly. We communicate well."

It has no time, no actions of yours and no result.

**Better:**

> "In March our claim upload failed for large files. I checked the logs and found a request size limit. I raised it for that one route and added a clear message. Uploads worked the same day."

## Answers to avoid

- **A general answer:** "I always talk to the team." They asked for one time, so give one.
- **A long Situation.** Three sentences are enough.
- **No Result.** The story feels unfinished.
- **Only "we".** Say what you did.
- **An invented story.** Follow-up questions go deep, and weak details show.
- **A story that blames others.** Focus on what you controlled.

More detail on common themes: [conflict](behavioural-conflict-and-disagreement.md), [failure](behavioural-failure-and-production-incidents.md), [deadlines](behavioural-deadlines-and-pressure.md) and [ownership](behavioural-ownership-mentoring-and-learning.md).
