# How to answer "what's new" questions

> Type: Guide · Checked on: 2026-12-22

## In one line

Name two or three features you have used, say what problem each one solves, and be honest about the rest.

## Release facts

| Product | How often a new version comes | Support |
| --- | --- | --- |
| .NET | Every November | LTS 3 years, STS 2 years |
| C# | With each .NET release | Follows the .NET you target |
| .NET Framework 4.8.x | No new features planned | Follows the Windows version it runs on |
| Angular | About two major versions a year, with a move to yearly releases | Check the Angular release page |

**LTS** means long term support. **STS** means standard term support. Even .NET numbers (6, 8, 10) are LTS. Odd numbers (7, 9, 11) are STS.

## What changed that matters

The interviewer is not testing your memory of a list. They check three things:

1. Do you keep learning?
2. Can you say why a feature is useful?
3. Do you know what your own project can use today?

Use this shape for any version question:

1. **Set the scene.** "We are on .NET Framework 4.6.1. I follow newer versions on my own."
2. **Pick two or three features.** Choose ones you can explain with code.
3. **Give the old way and the new way.** This shows you understand the problem.
4. **Say how you would move.** Mention testing and risk.

A sample answer about C# records:

"Before records, a data class needed a constructor, `Equals` and `GetHashCode`. A record writes those for you. I tried it in a small sample app. We cannot use it at work yet, because we are on C# 7.3."

## What interviewers ask

### Q1. What is new in the latest .NET?

**Say this first:** The latest release is .NET 11, from November 2026. It is an STS release. .NET 10 is the current LTS release, so most teams should plan for .NET 10.

<details>
<summary>Deeper answer</summary>

Then name features you know. For .NET 11 you can name union types in C# 15 and runtime async. For .NET 10 you can name extension members and the `field` keyword in C# 14.

</details>

**Follow-ups:**
- Which one would you use in production, and why?

**Avoid saying:** "It is faster." Say what got faster, or leave it out.

### Q2. You work on an old version. How do you stay current?

**Say this first:** I read the official "What's new" pages after each November release. Then I try one or two features in a small project.

<details>
<summary>Deeper answer</summary>

Give one real example. Name the feature, what you built, and what you learned. One honest example is better than ten names.

</details>

**Follow-ups:**
- What did you try last?

### Q3. What if you do not know the feature they ask about?

**Say this first:** I have not used that one yet. I know it belongs to this area, and I would read the release notes before using it.

<details>
<summary>Deeper answer</summary>

Then connect it to something you know. For example: "I have not used union types. I have solved the same need with a base class and a `switch`."

</details>

**Avoid saying:** A guess that sounds sure. A wrong fact costs more than "I don't know".

## Remember this

- Two or three features, each with the problem it solves.
- Say the old way and the new way.
- LTS is even numbered. STS is odd numbered.
- Your project is on C# 7.3 by default if it targets .NET Framework.
- Never guess a version fact.
