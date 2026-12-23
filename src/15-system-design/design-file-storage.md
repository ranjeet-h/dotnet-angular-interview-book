# Design file storage

> Type: D · Level: Senior · Asked in: backend, full stack, lead · Checked on: 2026-12-22

Design a service where users upload, list, download, share and delete files.

## Ask first

- What is the largest file, and what types are allowed?
- How many users, and how much storage each?
- Who can see a file: only the owner, a team, or anyone with a link?
- Do we need versions, folders or preview images?
- How long do we keep deleted files?
- Is virus scanning required?

## The key decision

Keep file bytes in object storage, and keep file details in the database. **Object storage** holds large files by name. In Azure it is Blob Storage.

Let the browser upload straight to storage with a short-lived permission link. Your API then does not carry large files.

## Big picture diagram

```mermaid
sequenceDiagram
    participant B as Angular app
    participant A as API
    participant S as Blob Storage
    participant D as SQL Server
    B->>A: Ask to upload (name, size, type)
    A->>D: Save file row, status Uploading
    A-->>B: SAS link, expires soon
    B->>S: Upload file in blocks
    B->>A: Upload finished
    A->>S: Check size and properties
    A->>D: Status Scanning, then Ready
```

A **SAS** (shared access signature) is a link that allows limited actions for a limited time.

## Choices and trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Upload through the API | Easy to check the file | Server memory and bandwidth |
| Upload with SAS | Scales well | Checks happen after upload |
| Files in SQL Server | One backup | Large and costly database |
| Files in Blob Storage | Cheap and large | Two places to keep in step |

For old files, move them to the cool, cold or archive tier. Lower tiers cost less to store. Reading them costs more, and archive files must be brought back first.

## Deep dive

Table and rules:

```sql
CREATE TABLE Files (
    Id        uniqueidentifier NOT NULL PRIMARY KEY,
    OwnerId   int NOT NULL,
    Name      nvarchar(260) NOT NULL,
    BlobName  varchar(100) NOT NULL,   -- a GUID, never the user's file name
    SizeBytes bigint NOT NULL,
    Status    varchar(20) NOT NULL,    -- Uploading, Scanning, Ready, Rejected
    DeletedAt datetime2 NULL
);
```

Creating a write-only link with a user delegation key, so no account key is used:

```csharp
// Azure.Storage.Blobs 12 with a managed identity
var service = new BlobServiceClient(new Uri(accountUrl), new DefaultAzureCredential());
var key = await service.GetUserDelegationKeyAsync(
    DateTimeOffset.UtcNow.AddMinutes(-5), DateTimeOffset.UtcNow.AddMinutes(15));

var sas = new BlobSasBuilder
{
    BlobContainerName = "uploads",
    BlobName = blobName,
    Resource = "b",
    ExpiresOn = DateTimeOffset.UtcNow.AddMinutes(10)
};
sas.SetPermissions(BlobSasPermissions.Create | BlobSasPermissions.Write);

var blobUri = new BlobUriBuilder(service.GetBlobContainerClient("uploads")
    .GetBlobClient(blobName).Uri)
{
    Sas = sas.ToSasQueryParameters(key.Value, service.AccountName)
};
return blobUri.ToUri();
```

Large files are sent in **blocks**. A failed block is sent again, not the whole file. The Azure JavaScript library handles this in the browser.

For downloads, check the permission first. Then give a read-only link that expires soon.

### Rough numbers

Example numbers: 100,000 users with 5 GB each is 500 TB at most. Say 10% of that is used, so 50 TB. Blob Storage handles this. The database holds only small rows.

### API

| Call | Purpose |
|---|---|
| `POST /api/files` | Check quota, create a row, return an upload link |
| `POST /api/files/{id}/complete` | Verify the blob and start scanning |
| `GET /api/files/{id}/download` | Check access, return a short read link |
| `DELETE /api/files/{id}` | Soft delete |

### Upload from Angular

```typescript
// @azure/storage-blob
const blob = new BlockBlobClient(uploadUrl);
await blob.uploadData(file, {
  blockSize: 4 * 1024 * 1024,
  concurrency: 3,
  onProgress: p => this.percent.set(Math.round((p.loadedBytes / file.size) * 100)),
});
await firstValueFrom(this.api.complete(fileId));
```

The storage account needs a CORS rule for your web address.

### Confirming the upload

Do not trust the browser's "complete" call alone. Read the blob's properties and compare the size.

```csharp
var blob = container.GetBlobClient(file.BlobName);
BlobProperties properties = await blob.GetPropertiesAsync();

if (properties.ContentLength > maxBytes)
{
    await blob.DeleteIfExistsAsync();        // the link cannot limit size by itself
    file.Status = "Rejected";
}
else
{
    file.SizeBytes = properties.ContentLength;
    file.Status = "Scanning";
}
```

Azure Event Grid can also tell you when a blob is created. That covers users who close the tab.

### Sharing

```sql
CREATE TABLE FileShares (
    FileId    uniqueidentifier NOT NULL REFERENCES Files(Id),
    UserId    int NOT NULL,
    CanEdit   bit NOT NULL,
    CONSTRAINT PK_FileShares PRIMARY KEY (FileId, UserId)
);
```

"Anyone with the link" uses a long random token with an expiry, checked by your API. Then you can cancel it. A handed-out SAS is harder to cancel.

### Quota

```sql
UPDATE Users
SET UsedBytes = UsedBytes + @size
WHERE Id = @userId AND UsedBytes + @size <= QuotaBytes;
-- 0 rows: over quota
```

Reserve the space when the upload starts. Give it back if the upload fails or expires.

### Versions and deletion

Keep a `FileVersions` table that points to a new blob for each version. Delete means setting `DeletedAt`. A job removes blobs after the keep period. Blob soft delete adds a second safety net.

## What can fail

- **Upload stops halfway:** rows stay in Uploading. A job cleans them up.
- **Harmful file:** scan before anyone can download. Microsoft Defender for Storage offers malware scanning.
- **Wrong type:** check the content, not only the file extension.
- **Link leaked:** keep expiry short and permissions narrow.
- **Accidental delete:** use soft delete and keep it for some days.
- **Quota races:** update the used space in one conditional statement.

## Good vs average answer

| Average | Good |
|---|---|
| Saves files on the web server's disk | Uses object storage |
| Sends the account key to the browser | Uses a short SAS link |
| Uses the user's file name as the blob name | Uses a generated id |
| No scan | Scans before release |

## Interview questions

### Q1. Why not store files in SQL Server?

**Say this first:** It makes the database large, costly and slow to back up.

<details>
<summary>Deeper answer</summary>

Small files can be fine in the database when they must change in one transaction. For large files, object storage is the normal choice.

</details>

**Follow-ups:**
- How do you keep database and storage in step?

### Q2. What is a SAS link?

**Say this first:** A URL with limited permission on a resource for a limited time.

<details>
<summary>Deeper answer</summary>

A user delegation SAS is signed through Microsoft Entra ID, so no account key is shared. Give the smallest permission and short expiry.

</details>

**Follow-ups:**
- What if the link leaks?

### Q3. How do you upload a 2 GB file?

**Say this first:** Split it into blocks, upload in parallel and commit the block list.

<details>
<summary>Deeper answer</summary>

A failed block is retried alone. Passing such files through the API would need large limits and long requests.

</details>

**Follow-ups:**
- How would you resume after closing the browser?

### Q4. How do you scan for viruses?

**Say this first:** Upload to a holding container. Only scanned files become downloadable.

<details>
<summary>Deeper answer</summary>

The status column controls download. The scanner result moves the file to Ready or Rejected.

</details>

**Follow-ups:**
- What if the scanner is down?

### Q5. How do you make downloads fast worldwide?

**Say this first:** A CDN for public files. For private files, short-lived signed access.

<details>
<summary>Deeper answer</summary>

Do not cache private files in a shared cache without access control. Set `Content-Disposition` so risky types download instead of opening.

</details>

**Follow-ups:**
- Why is that safer?

### Q6. The row exists but the blob is missing. How?

**Say this first:** An upload failed or a delete ran halfway. A cleanup job compares both sides.

<details>
<summary>Deeper answer</summary>

There is no transaction across database and storage. So record the status first and make each step repeatable.

</details>

**Follow-ups:**
- Which should you delete first?

**Avoid saying:** "Both are saved in one transaction."

### Q7. Old files are rarely read but cost money. What do you do?

**Say this first:** A lifecycle rule moves them to a cooler tier after a set time.

<details>
<summary>Deeper answer</summary>

Azure Blob Storage lifecycle management can do this by age. Archive is cheap but reading needs a rehydration step that takes hours. So do not archive files that users open on demand.

</details>

**Follow-ups:**
- How would you tell the user a file is archived?

### Q8. How do you keep one customer's files away from another?

**Say this first:** Every API call checks ownership, and links are made only after that check.

<details>
<summary>Deeper answer</summary>

Filter by owner or tenant ID taken from the token, never from the request body. Random blob names prevent guessing. Separate containers per tenant add one more wall where needed.

</details>

**Follow-ups:**
- What is an IDOR bug?

<details>
<summary>Answer</summary>

Insecure direct object reference: changing an ID in the URL shows someone else's data.

</details>

## Common mistakes

- Using the user's file name as the blob name.
- Making a container public.
- Giving a SAS with a long expiry and all permissions.
- Trusting the content type sent by the browser.

## Remember this

- Bytes in Blob Storage, details in SQL.
- Upload direct with a short SAS link.
- Upload large files in blocks.
- Check permission before every download link.
- Scan files and clean up unfinished uploads.
