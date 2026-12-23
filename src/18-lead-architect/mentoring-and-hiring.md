# Mentoring and hiring

> Type: F · Level: Senior · Asked in: lead · Checked on: 2026-12-22

## What they want to hear

Common forms of this question:

- "Have you mentored anyone? Tell me how."
- "How do you help a junior who is stuck?"
- "How do you interview a .NET or Angular developer?"
- "How do you onboard a new team member?"

Mentoring means helping someone become able to do the work without you. The interviewer wants patience, a plan and a real example.

For hiring, they want fairness:

- You decide what to test before the interview.
- You ask every candidate for the same level the same kind of questions.
- You write down evidence, not feelings.

## Answer shape (STAR)

1. **Situation:** who needed help, or which role was open.
2. **Task:** what they had to be able to do, and by when.
3. **Action:** your plan, step by step.
4. **Result:** what they can do now, or how the hire worked out.

Use [STAR](../17-behavioural/the-star-method.md) and keep names private.

## Sample answer

**Mentoring**

> **Situation:** "A new developer knew C# but had never used Angular."
>
> **Task:** "He had to build screens on his own within two months."
>
> **Action:** "I gave him small tickets first, in one module. We paired for half an hour, three times a week. I asked questions before giving answers. My review comments explained why. Then he took a full feature, and I only reviewed the design."
>
> **Result:** "He delivered a claim search screen alone. Later he explained RxJS operators to another new joiner."

**Interviewing**

> "I check four things: basics, problem solving, past work and how they talk about mistakes. I use one small coding task close to real work. For example, fix a slow LINQ query. I let them use the docs. I note what they did and said, and I score it right after."

**Onboarding**

> "Day one, the project runs on their machine from a written guide. In week one they merge a small change. They get one person to ask. In month one they own a small feature."

## Worked example: a 30, 60, 90 day plan

| By | New developer can | How you check |
|---|---|---|
| Day 30 | Run the project and fix small bugs | Merged pull requests |
| Day 60 | Build a small feature with help | Design talk and review |
| Day 90 | Own a feature end to end | Release with no rework |

Agree the plan on the first day. Change it if the person moves faster or slower.

## Worked example: an interview score sheet

| Area | What to ask or give | Strong sign | Weak sign |
|---|---|---|---|
| C# basics | `async`, value and reference types | Explains with an example | Recites a definition |
| SQL | Fix a slow query | Reads the plan, picks an index | Adds indexes blindly |
| Angular | A list that reloads on search | Handles cancel and errors | Nested subscribes |
| Past work | One hard bug | Says how they proved the cause | Cannot say their part |
| Teamwork | A disagreement | Listens and finds facts | Blames others |

Score each area from 1 to 4, with one line of evidence. Decide after all panel members have scored.

## Interview questions

### Q1. How do you help a junior who is stuck?

**Say this first:** I ask what they tried and what they expect. Then I guide with questions, and show the debugging steps. I let them type.

<details>
<summary>Deeper answer</summary>

Agree a rule: after about 30 to 60 minutes stuck, ask. Teach the method, such as reading the stack trace from the top of your own code.

</details>

**Follow-ups:**
- What if there is a deadline today?

**Avoid saying:** "I take the laptop and fix it."

### Q2. How do you give feedback on a poor pull request?

**Say this first:** I comment on the code, not the person. I explain why and show an example. For many problems, I talk first instead of leaving 40 comments.

<details>
<summary>Deeper answer</summary>

Mark comments as must-fix or suggestion. Praise one good choice. See [code reviews and coding standards](code-reviews-and-coding-standards.md).

</details>

**Follow-ups:**
- What if they argue on every comment?

**Avoid saying:** "I reject it without a reason."

### Q3. How do you hire for attitude and skill?

**Say this first:** I test the skills the job needs with a real task. For attitude, I ask about a past mistake and listen for what they changed.

<details>
<summary>Deeper answer</summary>

Fix the pass level before the interview. Do not raise it for one person and lower it for another. Give the candidate time for questions.

</details>

**Follow-ups:**
- What if the panel disagrees?

**Avoid saying:** "I hire people I would like to have tea with."

### Q4. A strong candidate does not know Angular well. Do you hire?

**Say this first:** It depends on the role and the time to learn. If they know C# and TypeScript basics well, and there is support, often yes.

<details>
<summary>Deeper answer</summary>

Separate what must be known on day one from what can be learned. Test how they learn, for example give a short doc and a small change.

</details>

**Follow-ups:**
- How would you onboard them?

**Avoid saying:** "No, we only hire exact matches."

### Q5. How do you deal with a team member who is not improving?

**Say this first:** I talk privately with facts and ask what is in the way. We agree small goals with dates. I involve my manager if it does not change.

<details>
<summary>Deeper answer</summary>

Check first for unclear tasks, missing training or a personal problem. Write down what was agreed. Follow the company process, and never surprise the person in a yearly review.

</details>

**Follow-ups:**
- How often do you check?

**Avoid saying:** "I give them less work and wait."

### Q6. How do you share knowledge so it is not stuck with one person?

**Say this first:** We rotate tasks, pair on risky areas and keep short run books. A good test is whether work continues when one person is away.

<details>
<summary>Deeper answer</summary>

Review requests can go to a second person on purpose. Record short walkthroughs for rare tasks, such as the month-end job.

</details>

**Follow-ups:**
- Who knows the release steps today?

**Avoid saying:** "Our expert handles it. No need."

## Your story (fill in)

- I mentored ______, who needed to learn ______.
- My plan was ______.
- We met ______ times a week.
- The sign of progress was ______.
- One thing I would do differently: ______.
- In interviews I have taken, I usually ask ______, because ______.

## Follow-ups

- **"What if the person keeps making the same mistake?"** Find why. Add a checklist, a test or a lint rule.
- **"How do you give hard feedback?"** Privately, soon, about one behaviour, with an example and a next step.
- **"How do you find time to mentor?"** Plan fixed short slots, and include them in the sprint.
- **"A candidate is silent and nervous. What do you do?"** Give an easy first question. Give time to think.
- **"How do you avoid bias?"** Use the same questions and a written score sheet. Discuss after each panellist scores alone.

## More sample answers

**"How do you onboard an experienced hire?"**

> "They know the craft, not our system. I give a map of the system and two or three past decisions with reasons. I pick a first task that crosses several parts. I ask what looks odd to them. Fresh eyes often find real problems."

**"Tell me about a time mentoring did not work."**

> "I set tasks that were too big. The person went quiet and missed two dates. I asked in private and learned they felt lost. We split the work into two-day steps with a short check. The next feature went well. I now ask about blockers early, not at the end."

**"How do you stop yourself from being the only reviewer?"**

> "I pair a newer reviewer with me for some weeks. They comment first, then I add to it. After a while they review alone, and I sample a few."

## Answers to avoid

- **"I tell them to search online first and come back."** Some self-study is good, but this alone is not mentoring.
- **"I do it for them to save time."** They learn nothing, and you pay the cost again.
- **"I know a good candidate in five minutes."** That is bias.
- **"I ask puzzle questions to see how smart they are."** Puzzles rarely show job skill.
- **Questions about marriage, religion or family plans.** They are not about the job, and they can be unlawful.
