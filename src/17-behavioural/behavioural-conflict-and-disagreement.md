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

## Answers to avoid

- **"I never had a conflict."** It sounds untrue, or as if you never give an opinion.
- **"I was right, and later they understood."** It sounds like you keep score.
- **"I told the manager at once."** Try a direct talk first, unless it is harassment or a safety issue.
- **"I just did it my way."** This breaks trust.
- **Naming and blaming** a real person. Say "a teammate".
