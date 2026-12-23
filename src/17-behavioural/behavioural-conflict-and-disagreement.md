# Behavioural: conflict and disagreement

> Type: F · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## What they want to hear

Common forms of this question:

- "Tell me about a conflict in your team."
- "What do you do when you disagree with your lead?"
- "A reviewer rejects your pull request. What do you do?"
- "How do you work with a difficult teammate?"

The interviewer does not want to hear that you never disagree. Every team disagrees. They want to see that you:

- Talk about the problem, not the person.
- Listen before you argue.
- Use facts such as a test, a measurement or a small trial.
- Accept the team decision and move on.

## Answer shape (STAR)

Use [STAR](the-star-method.md), and put these steps inside Action:

1. Talk to the person directly and privately.
2. Ask why they prefer their way.
3. Agree on what matters: speed, safety, time or cost.
4. Compare the options with facts.
5. If you still differ, ask the lead to decide.
6. Support the decision fully.

## Sample answer

**Disagreement on design**

> **Situation:** "A teammate and I had to build a claim export. He wanted to build the file inside the API request. I wanted a background job."
>
> **Task:** "We had to agree quickly, because the sprint had started."
>
> **Action:** "I asked him why he preferred the direct way. His reason was that it was simple and we had little time. That was a fair point. I suggested we test with the largest real customer data. The request took longer than our gateway timeout. We agreed on a background job, and we kept it small. He wrote the job and I wrote the status screen."
>
> **Result:** "The export worked for large files. We now test with large data before we choose."

**When you were wrong**

> "I once pushed for a generic repository layer. My lead said it added code with no gain. I asked for a day to try it on one module. It did add code and hid useful EF features. I told the team he was right, and we dropped it."

A story where you changed your mind is strong. It shows that you care about the result more than winning.

**Code review comments**

> "If I disagree with a comment, I first read it again. If it is about style, I follow the team standard. If it is about design, I call the reviewer. Long comment fights waste time."

## More sample answers

Each answer keeps the other person's reason in view. These are samples.

### "What do you do when you disagree with your lead?"

> "I say it once, clearly, with a reason. In one case my lead wanted to skip pagination for a new list. I showed that the table grows every day. I suggested a simple page size of fifty. They agreed. If they had said no, I would have done it their way and noted the risk in the ticket."

### "A reviewer rejects your pull request. What do you do?"

> "I read all comments before replying. Some are clear fixes, so I make them. One comment asked me to remove a helper class that I liked. I asked why. The reason was that two similar helpers already existed. I reused one. My code became shorter."

### "Tell me about a difficult teammate."

> "A teammate often changed shared code without telling others, and builds broke. I talked to him privately and gave two real examples. He did not know others depended on it. We agreed on small pull requests and a message in the team chat. The breaks stopped."

Describe the behaviour, not the person's character.

### "Your tester says it is a bug. You say it works as designed."

> "We open the requirement together. Once the text was unclear, and both readings made sense. I asked the product owner to choose. Then we updated the ticket so the next person would not argue again."

### "Two seniors give you opposite instructions."

> "I do not pick one quietly. I tell both that the instructions differ and ask them to agree. If they cannot, my lead decides. I continue with parts that do not depend on it."

### "A business user insists on a risky change."

> "A user wanted to edit approved claims directly. I explained that payments had already used the old values. I offered a reversal and a new entry instead. It kept the history, and they accepted it."

## A practice conversation

**Interviewer:** "Tell me about a disagreement."

**You:** "A teammate wanted to build a large export inside the request. I preferred a background job."

**Interviewer:** "Why did he prefer the request?"

**You:** "It was simpler, and the sprint was short. That was a fair point."

**Interviewer:** "Who decided?"

**You:** "The data did. With the largest customer, the request timed out. We both agreed on a job."

**Interviewer:** "What if the data had supported him?"

**You:** "I would have built it his way. I would also set a limit on export size."

## Match your answer to the real issue

| Kind of disagreement | What usually settles it |
|---|---|
| Code style | The team standard or a formatter |
| Design choice | A small trial or the lead |
| Priority | The product owner |
| Estimate | Breaking the work into parts |
| Behaviour toward others | A private talk, then the lead |

## Signs that you handled it well

- The other person still works with you easily.
- The decision was written down somewhere.
- You can say their reason fairly.
- You did your part fully, even if you lost.

If your story has none of these, choose a different one.

### "Has someone ever taken credit for your work?"

> "Once a fix I wrote was described as the team's. I did not argue in the meeting. Later I told my lead what I had done, with the pull request. Now I send a short note when I finish a task."

It shows you can protect your work without drama.

## Your story (fill in)

- The disagreement was about ______.
- The other person wanted ______, because ______.
- I wanted ______, because ______.
- I checked it by ______.
- We decided ______. My part after that was ______.
- I learned ______.

## Follow-ups

- **"What if they still did not agree?"** Ask the lead or architect, with both options written down.
- **"What if the lead's choice was risky?"** Say the risk clearly once, in writing. Offer a safer step. Then help make it work.
- **"Have you had a conflict with a tester?"** Tell how you agreed on the expected behaviour from the requirement.
- **"What if a teammate does not do their work?"** Talk to them first. Ask if they are stuck. Raise it with the lead if the goal is at risk.

### Longer answers to the hard follow-ups

**"What if the other person gets angry?"**

> "I stop arguing and take a short break. I say we both want the release to work. We restart later with the facts written down."

**"Have you ever escalated? When?"**

Say when you would: a security risk, data loss, harassment or a blocked release. Say that you told the person first that you would raise it.

**"How did the relationship end up?"**

> "Fine. We reviewed each other's code after that. Arguments about design got shorter."

## Words that lower the temperature

| Instead of | Say |
|---|---|
| "That is wrong." | "What happens with an empty list?" |
| "You always do this." | "In the last two builds, this file broke." |
| "My way is better." | "Can we try both on real data?" |
| "Fine, do what you want." | "I see it differently, but I will support the decision." |

## Good answer and weak answer

**Weak:**

> "My teammate was always wrong. I explained many times and finally my manager supported me."

**Better:**

> "We differed on where to put validation. We listed what each choice cost. We put the checks in the API and kept light checks on the screen."

The better answer shows listening, facts and a shared result.

## Answers to avoid

- **"I never had a conflict."** It sounds untrue, or as if you never give an opinion.
- **"I was right, and later they understood."** It sounds like you keep score.
- **"I told the manager at once."** Try a direct talk first, unless it is harassment or a safety issue.
- **"I just did it my way."** This breaks trust.
- **Naming and blaming** a real person. Say "a teammate".
