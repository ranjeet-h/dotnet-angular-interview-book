# Protecting personal data

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

A support engineer copies the production database to a test server. The test server has a weak password. Real names, phone numbers and ID numbers are now exposed. The law and the customer both expect better.

## The idea in plain words

A doctor's clinic keeps files in a locked cabinet. Staff see only what their job needs. Old files are destroyed properly.

**Personal data** is any data that can identify a person. **PII** (personally identifiable information) is a common name for it.

## How it works

1. **Know the data.** List what you collect and where it goes.
2. **Collect less.** Data you do not store cannot leak.
3. **Encrypt** in transit and at rest. "At rest" means stored on disk.
4. **Limit access** by role, and record who looked.
5. **Hide it** in logs, screens and test data.
6. **Delete it** when you no longer need it.

| Tool in SQL Server or Azure SQL | Protects against | Note |
| --- | --- | --- |
| Transparent Data Encryption (TDE) | Stolen disk or backup files | A logged-in user still sees plain data |
| Always Encrypted | Database admins reading columns | The app encrypts and decrypts |
| Dynamic Data Masking | Casual viewing | Not a security wall on its own |
| Row-Level Security | Seeing other tenants' rows | Filter runs inside the database |

India has the Digital Personal Data Protection Act, 2023. Its rules were notified in late 2025 and apply in phases. Europe has GDPR. Ask your legal or security team which apply to your project.

## Code you would write at work

Mask before showing or logging:

```csharp
public static string MaskPhone(string phone) =>
    phone.Length <= 4 ? "****" : new string('*', phone.Length - 4) + phone[^4..];

// Log ids, not people.
_logger.LogInformation("Profile updated for user {UserId}", user.Id);
```

Encrypting a value with ASP.NET Core Data Protection:

```csharp
public class BankDetailsProtector
{
    private readonly IDataProtector _protector;

    public BankDetailsProtector(IDataProtectionProvider provider) =>
        _protector = provider.CreateProtector("BankDetails.v1"); // purpose string

    public string Protect(string value) => _protector.Protect(value);
    public string Unprotect(string value) => _protector.Unprotect(value);
}
```

For data kept for years, plan the key storage first. If the keys are lost, the data is lost. Store keys in a durable shared place and protect them with Key Vault.

Return only what the screen needs:

```csharp
// A DTO, not the whole entity
.Select(c => new CustomerListItem(c.Id, c.Name, c.City))
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | `MachineKey.Protect` (4.5 and later), DPAPI, or SQL Server encryption features. | "We used database features and encrypted config." |
| SQL Server 2016 and later | Always Encrypted, Dynamic Data Masking and Row-Level Security. | "Some of these need no query changes." |
| ASP.NET Core | Data Protection API for app-level encryption. | "It manages keys and rotation for short-life data well." |
| .NET 8 and later | Redaction libraries for logs in `Microsoft.Extensions.Compliance`. | "We can mark fields as sensitive and redact them." |

## Interview questions

### Q1. How do you protect personal data in your application?

**Say this first:** I collect only what is needed and use HTTPS and encryption at rest. Access is limited by role. I keep personal data out of logs and test systems.

<details>
<summary>Deeper answer</summary>

Walk through one field, such as a phone number. Say where it is typed, sent, stored, shown, logged, copied and deleted. Name the control at each point.

</details>

**Follow-ups:**
- Which fields in your app are sensitive?
- Who can read them in production?

**Avoid saying:** "The database is behind a firewall, so it is fine." Most leaks use valid access.

### Q2. What is the difference between encryption in transit and at rest?

**Say this first:** In transit protects data while it moves, using TLS. At rest protects stored data, such as database files and backups. You need both.

<details>
<summary>Deeper answer</summary>

TDE encrypts database files but shows plain data to anyone who can query. Column-level encryption or Always Encrypted protects against more people, but limits searching and sorting.

</details>

**Follow-ups:**
- Does TDE stop SQL injection from reading data? (No.)
- Where are the keys?

**Avoid saying:** "TDE means nobody can read the data." Queries still return it.

### Q3. What is Always Encrypted?

**Say this first:** The client driver encrypts chosen columns before they reach SQL Server. The server stores and returns encrypted values. Admins cannot read them without the key.

<details>
<summary>Deeper answer</summary>

**Deterministic** encryption gives the same output for the same input, so equality search works. **Randomized** encryption is stronger but cannot be searched directly. Secure enclaves allow more operations. Keys can live in Azure Key Vault.

</details>

**Follow-ups:**
- Why is `LIKE` hard on encrypted columns?
- Which columns would you choose?

**Avoid saying:** "Encrypt every column." Queries and reports would suffer.

### Q4. How do you handle production data in test environments?

**Say this first:** I avoid copying it. If real shapes are needed, I use masked or made-up data. The masking happens before the data reaches test.

<details>
<summary>Deeper answer</summary>

Replace names, phones, emails and ID numbers with fake ones. Keep relations between tables intact. Dynamic data masking is not enough, because it does not change stored data.

</details>

**Follow-ups:**
- How do you debug a bug that happens only with one customer?
- Who approves production access?

**Avoid saying:** "We restore the production backup on every developer laptop."

### Q5. A user asks you to delete their data. What happens?

**Say this first:** I check what the law and contracts require us to keep. Then I delete or anonymize the rest in all places. I record that the request was done.

<details>
<summary>Deeper answer</summary>

Data also sits in caches, search indexes, files, logs and backups. **Anonymize** means removing the link to the person for good. Soft delete alone only hides the row. Financial records may have to be kept for a set period.

</details>

**Follow-ups:**
- What about backups?
- What is a retention policy?

**Avoid saying:** "We set IsDeleted to true, so it is deleted." The data is still there.

### Q6. What should never appear in logs?

**Say this first:** Passwords, tokens, card numbers, ID numbers and health data. I log ids and event names instead.

<details>
<summary>Deeper answer</summary>

Watch request and response body logging, error messages with full objects, and query strings. EF Core hides parameter values unless `EnableSensitiveDataLogging` is on. Keep that off in production.

</details>

**Follow-ups:**
- How long do you keep logs?
- What if a secret is already in the logs? (Rotate it and purge the logs.)

**Avoid saying:** "Logs are internal, so anything is fine." Many people and tools can read logs.

### Q7. What do you do if you find a data leak?

**Say this first:** I tell my lead and the security team at once. We stop the leak, keep the evidence and find what was exposed. The legal team decides on notices.

<details>
<summary>Deeper answer</summary>

Do not fix it quietly. Many laws set time limits for reporting a breach. Write down the timeline. Later, fix the root cause and add a check so it cannot repeat.

</details>

**Follow-ups:**
- How would you know which records were read?
- What belongs in the review afterwards?

**Avoid saying:** "I fix it and tell nobody." That can break the law and hide the damage.

## Mistakes in real projects

- **Returning the whole entity from the API.** Extra fields leak to the browser. Fix: use DTOs.
- **Personal data in URLs.** It lands in server logs and history. Fix: send it in the body.
- **Exports sent by email.** Fix: a protected link that expires.
- **Keeping everything forever.** Fix: a retention rule and a job that applies it.

## Compare with

| | Masking | Encryption | Anonymizing |
| --- | --- | --- | --- |
| Original kept? | Yes | Yes, readable with a key | No |
| Used for | Screens and logs | Storage and transfer | Test data, old records |

## Where I used this

- What personal data did your app hold?
- Which control did you build: masking, access rules or encryption?
- How did your team create test data?
- Did you handle a delete or export request?

## Remember this

- Collect less, keep it for less time.
- Encrypt in transit and at rest, and limit who can read.
- No personal data or secrets in logs.
- Report leaks at once.
