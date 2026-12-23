# Using AI coding assistants at work

> Type: A · Level: Mid · Asked in: lead, full stack · Checked on: 2026-12-22

## Why this exists

Interviewers now ask how you use these tools. A developer pastes generated code without reading it. It has a security hole, and it reaches production.

You need to show that you gain speed and stay responsible.

## The idea in plain words

Think of a quick junior helper who has read a lot. The work can look right and still be wrong. You check it before you sign it.

An **AI coding assistant** is a tool that suggests or writes code from your request and the code around it.

## How it works

1. Check what your company allows, and which tool is approved.
2. Give clear context: the goal, the rules and an example.
3. Ask for a small step.
4. Read every line, and run the tests.
5. Check security, licences and performance.
6. You own the merged code.

Never paste passwords, keys or client data into a tool that is not approved for it.

## Code you would write at work

A generated query may look fine and still be open to SQL injection:

```csharp
// Unsafe: user text becomes part of the SQL
var sql = "SELECT * FROM Claims WHERE Code = '" + code + "'";

// Safe: the value travels as a parameter (EF Core 3.0 and later)
var claims = await db.Claims
    .FromSqlInterpolated($"SELECT * FROM Claims WHERE Code = {code}")
    .ToListAsync();
```

A clear request works better: "Write an xUnit test for `Apply`. Cover zero, negative and expired discounts."


## Version notes

| Version | How it works there | What to say in the interview |
|---|---|---|
| .NET Framework 4.x projects | Tools may suggest ASP.NET Core or newer C# that does not compile there. | "I state the framework version in my request and check the result." |
| Modern .NET and Angular | Tools may still suggest older patterns, such as `NgModule` code in a standalone app. | "I compare with the current docs." |

## Interview questions

### Q1. How do you use AI tools in your daily work?

**Say this first:** I use them for boilerplate, tests, explaining old code and first drafts. I read and test everything. I do not use them for decisions I cannot check.

<details>
<summary>Deeper answer</summary>

Give a concrete example, such as a test set or a regex you verified. Also say where the tool was wrong.

</details>

**Follow-ups:**
- Where did it mislead you?

**Avoid saying:** "It writes my whole feature, and I just push."

### Q2. What risks do these tools bring?

**Say this first:** Wrong but confident code, security holes, private data leaks and licence questions. Also, skills can fade if you stop thinking.

<details>
<summary>Deeper answer</summary>

Models can invent methods or package names. Never install a package just because a tool named it. Check it exists and is trusted.

</details>

**Follow-ups:**
- How do you check a suggested package?

**Avoid saying:** "There is no risk if the code compiles."

### Q3. How do you review AI-written code?

**Say this first:** The same way as any code, with extra care. I check logic, edge cases, security and tests. If I cannot explain a line, I do not merge it.

<details>
<summary>Deeper answer</summary>

Generated tests can repeat the same mistake as the code. Write the expected results yourself.

</details>

**Follow-ups:**
- Do you trust generated tests?

**Avoid saying:** "It passed the tests the tool wrote, so it is correct."

### Q4. What data should you never give to such a tool?

**Say this first:** Secrets, personal data, client data and private code that company rules do not allow. I follow the policy.

<details>
<summary>Deeper answer</summary>

Use made-up sample data. See [protecting personal data](../13-security/protecting-personal-data.md) and [secrets management](../13-security/secrets-management.md).

</details>

**Follow-ups:**
- What if you pasted a key by mistake?

**Avoid saying:** "It is fine, the chat is private." Report it and rotate the key.

### Q5. As a lead, how would you bring these tools into a team?

**Say this first:** I agree rules with security first. We try it on low-risk work and measure the effect. Review standards stay the same.

<details>
<summary>Deeper answer</summary>

Share good prompts and known failures. Make sure newer developers still learn the basics, for example by explaining the code in review.

</details>

**Follow-ups:**
- How do you measure the benefit?

**Avoid saying:** "Everyone must produce twice as much code."

### Q6. How do you write a good request to the tool?

**Say this first:** I give the goal, the versions, the rules and an example. I ask for a small part and its tests.

<details>
<summary>Deeper answer</summary>

For example: "ASP.NET Web API 2 on .NET Framework 4.6.1. Add validation to this action. Do not add packages. Show an xUnit test for a missing amount." Clear limits reduce wrong answers.

</details>

**Follow-ups:**
- What do you do when the answer is wrong twice?

**Avoid saying:** "I type one line and accept the result."

### Q7. What changes with tools that edit many files or run commands?

**Say this first:** The risk is higher, because they act. I work on a branch, limit what they can run and review the full diff.

<details>
<summary>Deeper answer</summary>

Do not give them production access or real secrets. Text in a web page or a file can try to steer the tool. This is called **prompt injection**. Approve risky commands one by one.

</details>

**Follow-ups:**
- How do you review a 40-file change?

**Avoid saying:** "It runs on my machine, so it can do anything."

### Q8. Where have these tools not helped you?

**Say this first:** Unclear business rules, hard production bugs and old internal frameworks. The tool does not know facts that exist only in our team.

<details>
<summary>Deeper answer</summary>

It can suggest ideas for a bug, but the proof comes from logs and tests. Say one real case, with what you did instead.

</details>

**Follow-ups:**
- How do you give it context safely?

**Avoid saying:** "It helps with everything."

## Using it on an old .NET Framework code base

This is a good use when you stay in control:

1. Ask it to explain one method, then check against the code.
2. Ask for characterization tests. These record what the code does now.
3. Run them, and fix any wrong guesses.
4. Refactor in small steps, with tests green each time.

Watch for suggestions that need newer C#. Records and `await foreach` will not fit every old project.

## Review checklist for generated code

| Check | Example problem |
|---|---|
| Does it compile on our version? | New syntax on an old framework |
| Are inputs validated? | Missing null or range checks |
| Is data access safe and fast? | String-built SQL, or a query in a loop |
| Are errors handled? | Empty `catch` that hides failures |
| Are resources released? | No `using` on a stream or connection |
| Is auth still applied? | A new endpoint with no `[Authorize]` |
| Do tests check behaviour? | Tests that only repeat the code |

In Angular, also look for subscriptions that never end. Look for `any` types that hide errors.

## Mistakes in real projects

- **Merging unread code.** Fix: read and test every line.
- **Pasting secrets or client data.** Fix: use approved tools and fake data.
- **Accepting invented APIs.** Fix: check official docs.
- **Huge generated changes.** Fix: small steps and small pull requests.

## Compare with

| Topic | AI assistant | Code snippet from a website |
|---|---|---|
| Fits your code | Often adapted to it | You adapt it |
| Can be wrong | Yes, and it can sound sure | Yes, and it may be old |
| Your duty | Verify it | Verify it |

## Where I used this

- Which task became faster, and by how much?
- What did you catch that was wrong?
- What rules did your team have?
- How did you verify the output?

## Remember this

- Follow company rules on tools and data.
- Small steps, read everything, test.
- You own the code, not the tool.
- Be honest about how you use it.
