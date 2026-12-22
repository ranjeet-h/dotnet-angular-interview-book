# How to answer a question

> Type: Guide · Checked on: 2026-12-22

A good answer is short first and deep later. The interviewer decides how deep to go. This page shows three simple patterns.

## Pattern 1: the 30-second answer

Use this for every "what is" or "what is the difference" question.

1. **Say what it is in one sentence.** "Middleware is code that runs on every request, before and after the controller."
2. **Say why it is used in one sentence.** "We use it for things every request needs, like logging, authentication and error handling."
3. **Give one example from your work.** "In our project, we wrote middleware that adds a correlation id to every request."

Then stop. Let the interviewer ask the next question. Every page in this book gives this answer under **Say this first**.

## Pattern 2: think out loud for problems

Use this for coding, SQL and design questions.

1. **Repeat the problem** in your own words. Ask one or two questions about the input.
2. **Say the simple solution first,** even if it is slow.
3. **Improve it** and say why it is better.
4. **Write the code** and talk while you write.
5. **Test it** with a small example, and say the edge cases.

Silence makes interviewers nervous. Talking shows how you think, even before the code works.

## Pattern 3: STAR for experience questions

Use this for "Tell me about a time when..." questions.

| Letter | Meaning | How long |
| --- | --- | --- |
| S | Situation: where and when | 1 or 2 sentences |
| T | Task: what you had to do | 1 sentence |
| A | Action: what **you** did, step by step | Most of the answer |
| R | Result: what changed, with a number if you can | 1 or 2 sentences |

Example: "Our order API was timing out during sales (S). I had to find the cause before the next sale in one week (T). I checked Application Insights and found one slow query. I added a covering index and cached the product list in Redis (A). The response time went from 4 seconds to 300 milliseconds, and the next sale had no timeouts (R)."

Part 17 has more on STAR, with fill-in templates.

## When you do not know

- Say what you know about the area. "I have not used gRPC in production, but I know it uses HTTP/2 and Protocol Buffers."
- Say how you would find out. "I would check the official docs and build a small sample."
- Never invent an answer. Interviewers can tell, and it costs more than saying "I don't know".

## When the question names a version

Answer for the version they name. If you worked on a different version, say so. "In .NET Framework we did it with Unity. In .NET Core it is built in."
