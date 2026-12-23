# Tell me about yourself

> Type: F · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## What they want to hear

This is usually the first question. The interviewer uses it to decide what to ask next.

They want four things:

- Your total experience and your main skills.
- What you work on now, in one or two lines.
- One or two results that you are proud of.
- Why you are sitting in this interview.

They do not want your life story. School marks, hometown and family are not needed, unless they ask.

Aim for 60 to 90 seconds. Stop when you finish. Let them pick the next question.

## Answer shape (STAR)

This question is not a single story. So use **Present, Past, Proof, Future** instead of [STAR](the-star-method.md).

1. **Present:** your role, years and stack.
2. **Past:** how you grew to this point, in two or three lines.
3. **Proof:** one result with a small STAR inside it.
4. **Future:** why this role is the right next step.

Put the words from the job description in the first two lines. If they want Web API and Angular, say those words early.

## Sample answer

> "I am a full stack developer with about 6 years of experience in .NET and Angular.
>
> Right now I work on a claims management system. The backend uses .NET Framework 4.6.1, Web API 2 and SQL Server. The front end is in Angular, and we use Azure DevOps for builds and releases. I own two modules, claim intake and approvals.
>
> I started mostly on the backend. Over time I took on Angular screens too, so now I can deliver a feature end to end.
>
> One result I am happy with: the claim search page was very slow for users. I checked the query plan, added the right index and moved paging to the database. The page went from many seconds to about one second.
>
> I am now looking for a role where I can work more on modern .NET and take part in design. Your job description mentions both, so I applied."

Change the numbers to your real numbers. Never claim a result you cannot explain in detail.

A shorter version for a phone screen:

> "I have 6 years of experience in .NET, Angular and SQL Server. I currently build a claims system, mainly Web API and Angular screens. I am looking to move to modern .NET and more design work."

## More sample answers

The base answer stays the same. You change the first lines and the proof to fit the round. All of these are samples, so use your own facts.

### "Walk me through your resume."

> "I finished my degree and joined a service company as a .NET developer. My first work was fixing defects in a WebForms application. That taught me to read other people's code.
>
> Next I moved to a Web API and SQL Server project. I started writing stored procedures and tuning slow queries. When the team needed help on the front end, I learned Angular.
>
> Today I work on a claims system and own two modules. I am now looking for design work on modern .NET."

Tell it as a path with a reason for each step. Do not read dates aloud.

### A backend heavy role

> "I have about 6 years in .NET, mostly on the backend. I build Web API services with SQL Server and Entity Framework 6. I am comfortable with query tuning and background jobs. I have built Angular screens too, so I can follow a request from the button to the table."

### A front end heavy role

> "I have about 6 years as a full stack developer, and the last part has been more Angular. I build forms, list screens and shared components. I handle API errors and loading states with care. My backend base helps me agree clean contracts with the API team."

### A lead or senior role

> "I have about 6 years in .NET and Angular. Beyond my own modules, I review pull requests and help new joiners. I broke a slow release process into pipeline steps. I now want a role where I can guide design, not only write code."

Say "review" and "help" only if you truly do them.

### A client round

Clients care about their problem, not your tool list.

> "I have built insurance software for about 6 years. My work is mostly claim screens and approvals. I like to understand why a rule exists before I code it. I ask early when a requirement is not clear."

### A walk-in or a very short slot

> "I am a .NET and Angular developer with about 6 years of experience. My last work was claim approval screens and APIs. I am interested in this role because of the modern .NET work."

## A practice conversation

Your first answer invites the next question. Prepare the path, not only the opening. This is a sample talk.

**Interviewer:** "Tell me about yourself."

**You:** "I am a full stack developer with about 6 years in .NET and Angular. I work on claim intake and approval. I made our claim search much faster. I want to work on modern .NET."

**Interviewer:** "How much faster, and how did you measure it?"

**You:** "From several seconds to about one, measured in the browser and in the API logs for the same search."

**Interviewer:** "What was wrong with the query?"

**You:** "It read the whole table and then paged in the application. I added an index for the filter and moved paging into SQL."

**Interviewer:** "You said modern .NET. What have you tried?"

**You:** "I rebuilt one small API on ASP.NET Core to learn dependency injection and middleware."

Each reply is short and true. Each one opens a topic you can defend.

## Before the interview, check these

- Can you explain every technology you named?
- Can you draw your project in one minute?
- Is your proof a number you can defend?
- Does your reason for applying mention something in their job description?
- Do your years match your resume?

## Your story (fill in)

- Present: I am a ______ with ______ years in ______.
- Current project: it is a ______ used by ______.
- My part: I own ______.
- Past: I started with ______ and then moved to ______.
- Proof: the problem was ______. I did ______. The result was ______.
- Future: I want to work on ______, and this role offers ______.

Write it once. Then say it aloud five times. Record yourself once and check the time.

Learn the points, not the full text. A memorised speech sounds flat, and one interruption can break it.

## Follow-ups

- **"What was your role in the team?"** Say what you did yourself. Use "I", not only "we".
- **"Tell me more about that performance fix."** Be ready to explain the query, the index and how you measured it.
- **"Are you more backend or front end?"** Be honest. Say your stronger side, then give one real example from the other side.
- **"What are you looking for?"** Connect it to this job, not only to money.
- **"Walk me through your project."** See [explaining your current project](explaining-your-current-project.md).

### Longer answers to the hard follow-ups

**"What was your biggest contribution?"**

> "The search fix. Users waited many seconds on the busiest screen. I measured it first, then found a scan in the query plan. After the index and server side paging, it took about a second."

**"Why do your modules matter to the business?"**

> "Every claim enters through intake. If intake is wrong, approval and payment are wrong too. So I add checks early and log rejected input."

**"What did you do in the last three months?"**

Pick one feature, one defect and one team task. Keep each to one sentence.

**"Which part of your stack are you weakest in?"**

> "CSS layout is weaker than my C#. I have built screens with our component library. I am practising layouts on a small project."

## Good answer and weak answer

| Weak | Better | Why |
|---|---|---|
| "I am from Pune and I did my engineering in..." | "I have about 6 years in .NET and Angular." | Start with what the role needs |
| "I know C#, Java, Python, React, Angular, AWS..." | Three skills you can explain deeply | A long list invites hard questions |
| "We made the system faster." | "I added an index and moved paging to the server." | It shows your own action |
| "I want to grow." | "I want to work on modern .NET and design." | A clear aim |
| Speaking for four minutes | Stopping near 90 seconds | The interviewer leads |

### Practise with a timer

1. Say it once and note the time.
2. Cut any line that nobody would ask about.
3. Say it again to a friend and ask what they remember.
4. Check that the role's main skill came in the first two lines.

## Answers to avoid

- **Reading your resume line by line.** They already have it.
- **Talking for five minutes.** The interviewer stops listening.
- **Listing twenty technologies.** Name the few you can defend in depth.
- **Saying only "we did".** They cannot tell what you did.
- **Starting with complaints** about your company or manager.
- **Ending with "That's it."** End with your reason for this role instead.
