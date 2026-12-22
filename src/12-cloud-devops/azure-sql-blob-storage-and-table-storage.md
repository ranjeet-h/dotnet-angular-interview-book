# Azure SQL, Blob Storage and Table Storage

> Type: A · Level: Mid · Asked in: backend, full stack, lead · Checked on: 2026-12-22

## Why this exists

An insurance app stores customers, scanned PDFs and a log of every status change. The first version puts everything in one SQL Server database. The PDFs make the database huge. Backups take hours, and the bill keeps growing.

These are three kinds of data, and each needs its own home. Interviewers ask this topic to see if you can pick the right one and give a reason.

## The idea in plain words

Think of a government office.

- **Azure SQL** is the main register. Every entry follows strict columns, and entries link to each other.
- **Blob Storage** is the big store room. You keep full files there, each with a label.
- **Table Storage** is a wall of small lockers. Each locker has a row number and a box number. If you know both, you open it at once. If you do not, you must check every locker.

In one line each:

- **Azure SQL Database** is SQL Server run by Microsoft as a service.
- **Blob Storage** keeps files of any type and size at low cost. "Blob" means binary large object.
- **Table Storage** keeps simple rows by key, with no joins and no fixed columns.

## How it works

A common flow uses all three:

1. The Angular app asks the API for permission to upload a PDF.
2. The API returns a short-lived upload link, called a **SAS** (shared access signature).
3. The browser sends the file straight to Blob Storage. The API does not carry the bytes.
4. The API saves the blob name, the customer id and the date in Azure SQL.
5. The API writes a small status row in Table Storage.

```mermaid
flowchart LR
    A[Angular app] -->|1. ask for link| API[ASP.NET Core API]
    API -->|2. SAS link| A
    A -->|3. upload file| B[(Blob Storage)]
    API -->|4. file details| S[(Azure SQL)]
    API -->|5. status row| T[(Table Storage)]
```

**Azure SQL comes in three forms:**

| Option | What it is | Choose it when |
| --- | --- | --- |
| Azure SQL Database | One managed database, or a pool of them | New cloud apps |
| Azure SQL Managed Instance | A nearly full SQL Server, managed | Old apps that use SQL Agent, CLR or cross-database queries |
| SQL Server on a virtual machine | You manage everything | You need full control or an old version |

**Blob Storage has three levels:** storage account, container and blob. Think of drive, folder and file.

**Access tiers** set the price. Hot is for daily use. Cool, Cold and Archive cost less to keep but more to read.

**Table Storage finds a row by two keys:** `PartitionKey` and `RowKey`. Together they are unique.

## Code you would write at work

Azure SQL drops connections at times, for example during a failover. Turn on retries (EF Core on ASP.NET Core 6 and later):

```csharp
builder.Services.AddDbContext<ClaimsDbContext>(options =>
    options.UseSqlServer(
        builder.Configuration.GetConnectionString("Claims"),
        sql => sql.EnableRetryOnFailure(maxRetryCount: 5))); // retries short cloud errors only
```

Upload a file with the current SDK, `Azure.Storage.Blobs`:

```csharp
// Program.cs: one client for the whole app. It is thread-safe.
builder.Services.AddSingleton(new BlobServiceClient(
    new Uri("https://claimsfiles.blob.core.windows.net"),
    new DefaultAzureCredential()));                  // no key in the config

public class DocumentStore(BlobServiceClient client)
{
    public async Task<string> SaveAsync(int claimId, Stream file, CancellationToken ct)
    {
        var container = client.GetBlobContainerClient("claims");
        var name = $"{claimId}/{Guid.NewGuid()}.pdf"; // never trust the user's file name
        await container.GetBlobClient(name).UploadAsync(
            file,
            new BlobHttpHeaders { ContentType = "application/pdf" },
            cancellationToken: ct);
        return name;                                  // save this name in Azure SQL
    }
}
```

Give a read link that works for ten minutes:

```csharp
public async Task<Uri> GetReadLinkAsync(string blobName)
{
    var expires = DateTimeOffset.UtcNow.AddMinutes(10);
    // This key comes from Entra ID, so no account key is used.
    UserDelegationKey key = (await client.GetUserDelegationKeyAsync(null, expires)).Value;

    var sas = new BlobSasBuilder
    {
        BlobContainerName = "claims", BlobName = blobName, Resource = "b", ExpiresOn = expires
    };
    sas.SetPermissions(BlobSasPermissions.Read);      // read only, one blob only

    var blob = client.GetBlobContainerClient("claims").GetBlobClient(blobName);
    return new BlobUriBuilder(blob.Uri)
    {
        Sas = sas.ToSasQueryParameters(key, client.AccountName)
    }.ToUri();
}
```

Table Storage with `Azure.Data.Tables`:

```csharp
var row = new TableEntity(partitionKey: "claim-1042", rowKey: DateTime.UtcNow.ToString("o"))
{
    ["Status"] = "Approved",
    ["ChangedBy"] = "agent7"
};
await tableClient.AddEntityAsync(row);

// Fast: the query stays inside one partition.
await foreach (var e in tableClient.QueryAsync<TableEntity>(x => x.PartitionKey == "claim-1042"))
    Console.WriteLine(e.GetString("Status"));
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x with EF6 | Works with Azure SQL. Retries need `SqlAzureExecutionStrategy` in a `DbConfiguration` class. | "In EF6 we set the Azure execution strategy for retries." |
| .NET Framework 4.x, old storage SDK | `WindowsAzure.Storage` and `Microsoft.Azure.Storage.*` packages with `CloudBlobClient`. These are retired. | "We moved from CloudBlobClient to BlobServiceClient in the new SDK." |
| New SDK on .NET Framework | `Azure.Storage.Blobs` targets .NET Standard 2.0, so it works on recent .NET Framework 4.x. Check the package page for your version. | "The new SDK works in our Framework app too, so we did not wait for .NET 10." |
| EF Core (all versions) | `EnableRetryOnFailure` in `UseSqlServer`. | "One line turns on retries for short cloud errors." |
| .NET 6 to 10 and later | `Azure.Storage.Blobs`, `Azure.Data.Tables` and `Azure.Identity` with managed identity. | "We use managed identity, so there is no storage key to leak." |

## Interview questions

### Q1. What is the difference between Azure SQL Database, Managed Instance and SQL Server on a VM?

**Say this first:** Azure SQL Database is one managed database, best for new apps. Managed Instance is close to a full SQL Server, best for moving old apps. A virtual machine gives full control, but my team must patch and back it up.

<details>
<summary>Deeper answer</summary>

Azure SQL Database has no SQL Server Agent and no normal three-part cross-database queries. It also has no Windows login. Managed Instance has SQL Agent, cross-database queries and CLR. So an old .NET Framework system with many linked databases moves more easily to Managed Instance. It costs more and sits inside a virtual network.

</details>

**Follow-ups:**
- What replaces SQL Agent jobs in Azure SQL Database? (elastic jobs, or a timer function)
- What is an elastic pool? (Many databases share one set of resources.)

**Avoid saying:** "They are all the same SQL Server." Features and duties differ.

### Q2. What are DTU and vCore?

**Say this first:** Both are ways to buy power for Azure SQL Database. A DTU is one mixed unit of CPU, memory and disk speed. With vCore, I choose CPU cores and storage separately, so it is easier to compare with a real server.

<details>
<summary>Deeper answer</summary>

DTU is simple and good for small, steady databases. vCore has these service tiers:

- **General Purpose:** normal business apps.
- **Business Critical:** fast local disks and a free read-only copy.
- **Hyperscale:** very large databases and quick growth.

General Purpose also has a **serverless** option. It can pause when idle, so it suits dev and test. The first call after a pause is slow or fails, so you need retries.

vCore also lets you use Azure Hybrid Benefit, which means you bring your own SQL Server licence.

</details>

**Follow-ups:**
- Your database shows 100% DTU. What do you check first?
- How do you send read-only queries to a replica? (`ApplicationIntent=ReadOnly`)

**Avoid saying:** "When it is slow, I increase the DTU." First check the slow queries and indexes.

### Q3. How do you handle short connection errors in Azure SQL?

**Say this first:** Short errors are normal in the cloud. I use a retry policy with growing waits. In EF Core that is `EnableRetryOnFailure`.

<details>
<summary>Deeper answer</summary>

These are called **transient errors**. Error 40613, "database not currently available", is a common one. With retries on, EF Core cannot retry a transaction that you started yourself. It throws an error. Wrap the whole block in the execution strategy:

```csharp
var strategy = db.Database.CreateExecutionStrategy();
await strategy.ExecuteAsync(async () =>
{
    await using var tx = await db.Database.BeginTransactionAsync();
    // ... changes ...
    await db.SaveChangesAsync();
    await tx.CommitAsync();
});
```

Do not retry errors like a duplicate key. They will fail each time.

</details>

**Follow-ups:**
- What is exponential backoff?
- What if the commit worked but the reply was lost?

**Avoid saying:** "Azure SQL never goes down, so we do not need retries."

### Q4. How do backups and disaster recovery work in Azure SQL?

**Say this first:** Azure takes backups by itself. I can restore the database to any point in time within the kept days. The default is 7 days. For a region failure, I use a failover group with a copy in another region.

<details>
<summary>Deeper answer</summary>

Point-in-time restore creates a **new** database. It does not overwrite the old one. You can raise the kept days up to 35 on most tiers. Long-term retention can keep backups for up to 10 years.

A **failover group** gives one server name that always points to the active region. So the connection string does not change.

Two words to know: **RPO** is how much data you can lose. **RTO** is how long you can be down.

</details>

**Follow-ups:**
- Someone ran a DELETE with no WHERE. What do you do?
- What is the difference between geo-replication and a failover group?

**Avoid saying:** "Geo-replication is my backup." A wrong DELETE is copied to the replica too.

### Q5. Where do you store uploaded files: in SQL Server or in Blob Storage?

**Say this first:** In Blob Storage. I keep the file there and save only its name and details in SQL. The database stays small, backups stay fast, and storage costs much less.

<details>
<summary>Deeper answer</summary>

The weak point is that one transaction cannot cover both. Upload the blob first, then save the row. If the row fails, you have an unused blob, which a cleanup job can delete. The other order is worse, because users see a record whose file is missing.

</details>

**Follow-ups:**
- What are block blobs, append blobs and page blobs? (files; logs; virtual machine disks)
- How do you upload a 2 GB file? (in blocks, straight from the browser)

**Avoid saying:** "I store files as varbinary(max), it is easier." It is easy at first and costly later.

### Q6. What is a SAS token, and how do you use it safely?

**Say this first:** A SAS is a signed link that gives limited access to storage for a limited time. I create it on the server, for one blob, with only the needed permission and a short expiry. I prefer a user delegation SAS, which needs no account key.

<details>
<summary>Deeper answer</summary>

There are three kinds:

- **User delegation SAS:** signed with an Entra ID key. The safest.
- **Service SAS:** signed with the account key, for one service.
- **Account SAS:** signed with the account key, for many services. The widest.

You cannot easily cancel one SAS link. For a key-signed SAS, you must change the account key or its stored access policy. So keep the life short.

</details>

**Follow-ups:**
- Why not send the storage account key to Angular? (It opens the whole account.)
- What CORS setting does a browser upload need?

**Avoid saying:** "We make the container public so Angular can read it." Then everyone can read it.

### Q7. What are the blob access tiers?

**Say this first:** Hot, Cool, Cold and Archive. Going down that list, storing gets cheaper and reading gets costlier. Archive is offline, so a file can take hours to come back.

<details>
<summary>Deeper answer</summary>

Each lower tier has a minimum stay: 30 days for Cool, 90 for Cold and 180 for Archive. If you delete earlier, you still pay for that time. Use a **lifecycle rule** to move old files by age. For example: Cool after 30 days, Archive after one year, delete after seven years.

</details>

**Follow-ups:**
- How do you protect files from deletion by mistake? (soft delete and versioning)
- What do LRS, ZRS and GRS mean? (copies in one data centre; across zones; in a second region)

**Avoid saying:** "Put everything in Archive to save money." Reading it is slow and costly.

### Q8. What is Table Storage, and how do you choose the PartitionKey and RowKey?

**Say this first:** It is a cheap key-value store. The two keys together find one row. I choose the partition key from my most common query, and I make sure one partition does not take all the traffic.

<details>
<summary>Deeper answer</summary>

The keys are the only index. A query on another column reads the whole table. This is a **table scan**.

For claim history, use the claim id as `PartitionKey` and the time as `RowKey`. All rows of a claim sit together and stay in time order. If you use today's date as the partition key, all new writes hit one partition. That is a **hot partition**.

One entity can be up to 1 MB. A batch works only inside one partition, with up to 100 rows. Cosmos DB for Table has the same API with more speed and more regions.

</details>

**Follow-ups:**
- When would you choose Cosmos DB instead?
- Can you do joins? (No.)

**Avoid saying:** "It is like a SQL table but cheaper." It has no joins, no foreign keys and only one index.

## Mistakes in real projects

1. **Storage account key inside the config or the Angular code.** Anyone with it owns all the data. Fix: use a managed identity on the server and a short SAS for the browser.
2. **Reading a full file into memory.** `byte[]` for a 500 MB file can crash the app. Fix: work with streams.
3. **No retry for Azure SQL.** Users see random errors during a failover. Fix: `EnableRetryOnFailure`.
4. **Filtering Table Storage by a normal column.** It works with 100 rows and dies with 10 million. Fix: design the keys from the query.
5. **App and database in different regions.** Each query takes much longer. Fix: keep them in the same region.

## Compare with

| | Azure SQL | Blob Storage | Table Storage | Cosmos DB |
| --- | --- | --- | --- | --- |
| Data | Rows with relations | Files | Simple rows by key | JSON documents |
| Query | Full T-SQL | By name | By two keys | SQL-like, all fields indexed by default |
| Transactions | Full | Per blob | Inside one partition | Inside one partition |
| Cost | Higher | Very low | Very low | Can be high |
| Use for | Orders, users, money | PDFs, images, backups | Logs, status history | Large, global, fast apps |

## Where I used this

- Where does your project keep uploaded files today? What would you change?
- Did you ever move files out of SQL Server? How did the backup time change?
- Which Azure SQL tier did you use, and how did you know it was enough?
- Tell a story about a slow query or a full DTU. What fixed it?

## Remember this

- SQL for related data, blobs for files, tables for simple rows by key.
- Turn on retries. Short errors are normal in the cloud.
- Restore makes a new database. A replica is not a backup.
- Give browsers a short SAS link, never the account key.
- In Table Storage, only `PartitionKey` and `RowKey` are indexed.
