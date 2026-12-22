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

## Remember this

- Bytes in Blob Storage, details in SQL.
- Upload direct with a short SAS link.
- Upload large files in blocks.
- Check permission before every download link.
- Scan files and clean up unfinished uploads.
