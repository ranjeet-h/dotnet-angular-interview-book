# File upload and download end to end

> Type: A · Level: Mid · Asked in: full stack, backend, frontend · Checked on: 2026-12-22

## Why this exists

Almost every business app takes files. Patients upload reports, vendors upload invoices, and admins download Excel exports. It looks like a small feature, but it breaks in many ways.

A 40 MB file works on your machine and fails on the server with a strange 404. A user uploads `invoice.pdf.exe`. Files saved in `wwwroot` become public. A download button opens a blank tab because the JWT was not sent. So interviewers ask, "How do you upload and download files from Angular to .NET?" They want the full chain, the limits and the security checks.

## The idea in plain words

Think of a courier office counter.

- You hand over a packet with a slip that says what is inside. This is the **multipart form**: the file plus its name and type.
- The counter has a weighing scale with a top limit. This is the **request size limit**.
- The clerk opens the packet to check that "documents" really are documents. This is checking the **file signature**, the first bytes of the file.
- The packet goes to a warehouse with a new tracking number, not your name. This is storing the file in **Azure Blob Storage** with a random name. A **blob** is any file stored in Azure Storage.
- The register keeps the tracking number, your name and the date. This is the metadata row in SQL Server.
- To collect it, you show your receipt, and only you can take it. This is the authorized download.

**File upload end to end** means Angular sends the file as `multipart/form-data`, the API checks and stores it, and SQL Server keeps its details. **Download end to end** means the API checks access, streams the file back, and Angular saves it with the right name.

## How it works

**Upload**

1. **Pick the file.** The user picks a file with `<input type="file">`. Angular reads it from `event.target.files`.
2. **Quick checks in Angular.** Check size and type for fast feedback. The API checks again, because browser checks are easy to skip.
3. **Build the form.** Put the file in a `FormData` object. The browser sends it as **multipart/form-data**, a body format that holds files and fields in separate parts. Do not set `Content-Type` yourself. The browser adds a **boundary**, a marker string that separates the parts.
4. **Send with progress.** `HttpClient.post` with `reportProgress: true` and `observe: 'events'` gives upload progress events. Angular 22 needs `withXhr()` for this, as the Version notes show.
5. **Size limits.** IIS, Kestrel and ASP.NET Core form options each have a size limit. A request over any limit fails before your code runs.
6. **Bind and check.** The action takes an `IFormFile`. It checks the length, the extension against an allowed list, and the first bytes of the file.
7. **Store.** The API makes a new random name and uploads the stream to Azure Blob Storage. It never uses the user's file name as a path.
8. **Save metadata.** It saves the original name, blob name, type, size, owner and date in a SQL Server table. It returns the new document ID.

**Download**

1. Angular calls `GET /api/documents/42` with `responseType: 'blob'`, so the interceptor adds the JWT.
2. The API loads the metadata row and checks that this user may see this file. If not, it returns 404.
3. It opens a stream from Blob Storage and returns `File(stream, contentType, fileName)`. ASP.NET Core sets the `Content-Disposition: attachment; filename=...` header.
4. Angular reads the file name from that header, makes an object URL from the blob, and clicks a hidden link to save it.
5. For big files, the API instead returns a short-lived **SAS URL**. A SAS (shared access signature) URL is a Blob Storage link that works only for a few minutes. The browser downloads straight from Azure.

```mermaid
sequenceDiagram
    participant NG as Angular
    participant API as ASP.NET Core API
    participant BLOB as Azure Blob Storage
    participant DB as SQL Server
    NG->>API: POST /api/documents (multipart/form-data, Bearer token)
    API->>API: size limit, extension, file signature
    API->>BLOB: upload stream as "6f1c...e2.pdf"
    API->>DB: INSERT Documents (OriginalName, BlobName, OwnerId, SizeBytes)
    API-->>NG: 201 Created { id: 42 }
    NG->>API: GET /api/documents/42 (Bearer token, responseType blob)
    API->>DB: find row 42, check OwnerId
    API->>BLOB: open read stream
    API-->>NG: 200 + Content-Disposition attachment, filename report.pdf
    NG->>NG: object URL + hidden link click = file saved
```

## Code you would write at work

**Metadata table in SQL Server.** The file itself lives in Blob Storage:

```sql
CREATE TABLE dbo.Documents
(
    Id           INT IDENTITY(1,1) PRIMARY KEY,
    OwnerId      INT           NOT NULL REFERENCES dbo.Users(Id),
    OriginalName NVARCHAR(255) NOT NULL,   -- shown to users, never used as a path
    BlobName     NVARCHAR(100) NOT NULL,   -- our own random name in Blob Storage
    ContentType  NVARCHAR(100) NOT NULL,
    SizeBytes    BIGINT        NOT NULL,
    UploadedAt   DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE INDEX IX_Documents_OwnerId ON dbo.Documents(OwnerId);
```

**Setup in `Program.cs`** (ASP.NET Core 6 and later, with the `Azure.Storage.Blobs` and `Azure.Identity` packages):

```csharp
// One container client for the app. Managed identity, so no storage key in config.
builder.Services.AddSingleton(_ => new BlobServiceClient(
        new Uri(builder.Configuration["Storage:BlobUrl"]!), new DefaultAzureCredential())
    .GetBlobContainerClient("documents"));

builder.Services.AddCors(o => o.AddPolicy("SpaPolicy", p => p
    .WithOrigins("https://app.contoso.com")
    .AllowAnyHeader().AllowAnyMethod()
    .WithExposedHeaders("Content-Disposition")));   // without this, Angular cannot read the file name
```

**Upload action.** Check the size, the extension and the real content:

```csharp
private record FileRule(string ContentType, byte[] Signature);
private static readonly Dictionary<string, FileRule> Rules = new()
{
    [".pdf"] = new("application/pdf", new byte[] { 0x25, 0x50, 0x44, 0x46 }),  // "%PDF"
    [".png"] = new("image/png", new byte[] { 0x89, 0x50, 0x4E, 0x47 }),
    [".jpg"] = new("image/jpeg", new byte[] { 0xFF, 0xD8, 0xFF })
};

[HttpPost]
[RequestSizeLimit(11 * 1024 * 1024)]                   // a little over 10 MB: the multipart wrapper counts too
public async Task<ActionResult<DocumentDto>> Upload(IFormFile file, CancellationToken ct)
{
    var ext = Path.GetExtension(file.FileName).ToLowerInvariant();
    if (file.Length == 0 || file.Length > 10 * 1024 * 1024 || !Rules.TryGetValue(ext, out var rule))
        return BadRequest("Only PDF, PNG and JPG files up to 10 MB are allowed.");

    await using var stream = file.OpenReadStream();
    var header = new byte[rule.Signature.Length];
    var read = await stream.ReadAtLeastAsync(header, header.Length, false, ct); // .NET 7 and later
    if (read < header.Length || !header.AsSpan().SequenceEqual(rule.Signature))
        return BadRequest("The file content does not match its type.");   // e.g. an .exe renamed to .pdf
    stream.Position = 0;

    var blobName = $"{Guid.NewGuid()}{ext}";           // never trust the user's name as a path
    await _container.GetBlobClient(blobName).UploadAsync(stream,
        new BlobUploadOptions { HttpHeaders = new BlobHttpHeaders { ContentType = rule.ContentType } }, ct);

    var doc = new Document { OwnerId = User.GetUserId(), OriginalName = Path.GetFileName(file.FileName),
        BlobName = blobName, ContentType = rule.ContentType, SizeBytes = file.Length };
    _db.Documents.Add(doc);
    await _db.SaveChangesAsync(ct);
    return CreatedAtAction(nameof(Download), new { id = doc.Id }, new DocumentDto(doc.Id, doc.OriginalName));
}
```

`User.GetUserId()` is a small extension method in our code that reads the user ID claim.

**Download action.** Check ownership, then stream:

```csharp
[HttpGet("{id:int}")]
public async Task<IActionResult> Download(int id, CancellationToken ct)
{
    var doc = await _db.Documents.AsNoTracking().SingleOrDefaultAsync(d => d.Id == id, ct);
    if (doc is null || doc.OwnerId != User.GetUserId())
        return NotFound();                             // 404, so others cannot tell the file exists

    var blob = await _container.GetBlobClient(doc.BlobName)
        .DownloadStreamingAsync(new BlobDownloadOptions(), ct);

    // Streams from Blob Storage to the browser. The file is never fully in API memory.
    // fileDownloadName makes ASP.NET Core send Content-Disposition: attachment.
    return File(blob.Value.Content, doc.ContentType, doc.OriginalName);
}
```

**Size limits for IIS.** In `web.config`, because IIS checks before ASP.NET runs:

```xml
<system.webServer>
  <security>
    <requestFiltering>
      <!-- bytes; the default is 30000000 (about 28.6 MB) -->
      <requestLimits maxAllowedContentLength="52428800" />
    </requestFiltering>
  </security>
</system.webServer>
<!-- .NET Framework only: also raise this one. It is in KB, and the default is 4096 (4 MB). -->
<system.web>
  <httpRuntime maxRequestLength="51200" />
</system.web>
```

**Angular upload with progress** (Angular 17 to 21):

```typescript
@Component({
  selector: 'app-upload',
  template: `
    <input type="file" accept=".pdf,.png,.jpg" (change)="onFileSelected($event)" />
    @if (progress() !== null) { <progress max="100" [value]="progress()"></progress> }
    @if (error()) { <p class="error">{{ error() }}</p> }`
})
export class UploadComponent {
  private http = inject(HttpClient);
  progress = signal<number | null>(null);
  error = signal<string | null>(null);

  onFileSelected(event: Event) {
    const file = (event.target as HTMLInputElement).files?.[0];
    if (!file) return;
    if (file.size > 10 * 1024 * 1024) { this.error.set('File must be 10 MB or less.'); return; }

    const form = new FormData();
    form.append('file', file, file.name);   // "file" must match the IFormFile parameter name
    // No Content-Type header: the browser sets multipart/form-data with the boundary.
    this.http.post<DocumentDto>('/api/documents', form, { reportProgress: true, observe: 'events' })
      .subscribe({
        next: e => {
          if (e.type === HttpEventType.UploadProgress && e.total)
            this.progress.set(Math.round((100 * e.loaded) / e.total));
          else if (e.type === HttpEventType.Response) this.progress.set(100);
        },
        error: (err: HttpErrorResponse) => {
          this.progress.set(null);
          this.error.set(err.status === 413 ? 'The file is too large.' : 'Upload failed. Please try again.');
        }
      });
  }
}
```

**Angular download.** Use `HttpClient`, so the interceptor adds the JWT:

```typescript
download(id: number) {
  return this.http.get(`/api/documents/${id}`, { responseType: 'blob', observe: 'response' })
    .pipe(tap(res => {
      const name = fileNameFrom(res.headers.get('Content-Disposition')) ?? 'download';
      const url = URL.createObjectURL(res.body!);   // a temporary local URL for the blob
      const a = document.createElement('a');
      a.href = url;
      a.download = name;                            // save, do not open
      a.click();
      setTimeout(() => URL.revokeObjectURL(url));   // free the memory after the click
    }));
}

function fileNameFrom(header: string | null): string | null {
  if (!header) return null;
  const star = /filename\*=UTF-8''([^;]+)/i.exec(header);   // ASP.NET Core sends this form too
  if (star) return decodeURIComponent(star[1]);              // keeps names like "Résumé.pdf"
  const plain = /filename="?([^";]+)"?/i.exec(header);
  return plain ? plain[1] : null;
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS (1.x) | No built-in file binding. Teams used the `ng-file-upload` library, or `FormData` with `$http`, `transformRequest: angular.identity` and `headers: { 'Content-Type': undefined }`. | "In AngularJS we had to stop `$http` from turning FormData into JSON." |
| Angular 4.3 and later | `HttpClient` sends `FormData`. `reportProgress` with `observe: 'events'` gives `UploadProgress` events. `responseType: 'blob'` for downloads. | "HttpClient gives upload progress events and blob downloads." |
| Angular 22 and later | `fetch` is the default backend, and it does not report upload progress. Add `provideHttpClient(withXhr())`. Use `reportUploadProgress: true`, because `reportProgress` is deprecated. `withFetch()` is no longer needed. | "In Angular 22 we add `withXhr()` for upload progress." |
| .NET Framework 4.x: MVC 5 | `HttpPostedFileBase` or `Request.Files`. `File(stream, contentType, fileDownloadName)` returns a `FileResult`. Raise both `maxRequestLength` (KB) and `maxAllowedContentLength` (bytes). | "In MVC 5 the action took `HttpPostedFileBase`, and we raised two limits in web.config." |
| .NET Framework 4.x: Web API 2 | No `IFormFile`. Check `Request.Content.IsMimeMultipartContent()`, then read parts with `ReadAsMultipartAsync` and a `MultipartMemoryStreamProvider` or `MultipartFormDataStreamProvider`. Download with `HttpResponseMessage` and `StreamContent`. | "In Web API 2 we read the multipart body by hand with a stream provider." |
| ASP.NET Core 2 and later | `IFormFile` binds the file. Kestrel's default body limit is 30,000,000 bytes. `FormOptions.MultipartBodyLengthLimit` defaults to 128 MB. `[RequestSizeLimit]` and `[RequestFormLimits]` change them per endpoint. Very large files can be streamed with `MultipartReader`. | "Kestrel has its own body limit, and IIS has another, so both must allow the size." |
| ASP.NET Core 8 and later: minimal APIs | Minimal API endpoints that bind `IFormFile` take part in antiforgery checks when antiforgery is set up. Check the docs for your version. | "With minimal APIs and forms, we decided on antiforgery for each endpoint." |

## Interview questions

### Q1. How do you upload a file from Angular to a .NET API?

**Say this first:** In Angular I put the file in a `FormData` object and post it with `HttpClient`, without setting `Content-Type`. The API action takes an `IFormFile`. It checks the size, extension and file signature. Then it stores the file in Azure Blob Storage under a random name and saves the details in SQL Server.

<details>
<summary>Deeper answer</summary>

Key points to mention:

- The form field name, like `'file'`, must match the action parameter name.
- The browser sets `multipart/form-data; boundary=...`. If you set the header yourself, the boundary is missing and the server cannot read the parts.
- `IFormFile` keeps small files in memory and larger ones in a temporary file on disk. For very large files, read the body as a stream with `MultipartReader`.
- Return `201 Created` with the new document ID.
- Extra fields, like a description, go in the same `FormData` with `form.append('description', text)`. Bind them with `[FromForm]`.

</details>

**Follow-ups:**
- How do you upload many files at once? (`List<IFormFile>` or `IFormFileCollection`)
- How do you send JSON data together with a file?

**Avoid saying:** "I send the file as Base64 inside JSON". It makes the body about 33% bigger and loads it all into memory.

### Q2. How do you show upload progress?

**Say this first:** I post with `reportProgress: true` and `observe: 'events'`. Angular then emits `HttpEventType.UploadProgress` events with `loaded` and `total` bytes. I turn that into a percentage in a signal and show a progress bar. In Angular 22, I add `withXhr()` and use `reportUploadProgress`.

<details>
<summary>Deeper answer</summary>

The events come in this order: `Sent`, many `UploadProgress` events, maybe `ResponseHeader`, then `Response`. Check `e.total`, because it can be missing.

Progress shows only the upload to the API. The API may still be scanning or saving to Blob Storage after 100%. So show "Processing..." until the `Response` event comes.

For cancel, keep the subscription and call `unsubscribe()`. Angular aborts the request.

</details>

**Follow-ups:**
- How do you let the user cancel an upload?
- How do you show progress for a download? (`reportProgress` with `DownloadProgress` events)

**Avoid saying:** "Progress needs SignalR." `HttpClient` gives upload progress without it.

### Q3. Where do you store uploaded files, and why?

**Say this first:** I store the file in Azure Blob Storage and only its details in SQL Server. Blob Storage is cheap, scales well and keeps the database small. Storing files in the web app folder is unsafe and breaks when you run more than one server.

<details>
<summary>Deeper answer</summary>

| Option | Good | Bad |
| --- | --- | --- |
| Azure Blob Storage + metadata row | Cheap, large, SAS links, lifecycle rules | Two places to keep in sync |
| SQL Server `VARBINARY(MAX)` | One transaction, one backup | Database grows fast; backups slow; memory pressure |
| SQL Server `FILESTREAM` | Files on disk, managed by SQL Server | Not available in Azure SQL Database |
| Web server disk or `wwwroot` | Easy locally | Lost on redeploy or scale-out; `wwwroot` is public |

Blob Storage also gives access tiers (hot, cool, archive) and lifecycle rules to move old files to cheaper tiers.

</details>

**Follow-ups:**
- How do you keep the blob and the SQL row in sync if one save fails?
- What are Blob Storage access tiers?

**Avoid saying:** "Put it in `wwwroot` so it is easy to serve." Anyone with the URL can read it, with no auth check.

### Q4. How do you make file upload safe?

**Say this first:** I limit the size, allow only known extensions, and check the file's first bytes. I never use the user's file name as a path. I store files outside the web root, check ownership on download, and scan for malware.

<details>
<summary>Deeper answer</summary>

- **Size:** `[RequestSizeLimit]`, plus IIS and Kestrel limits. This stops attackers from filling the disk.
- **Type:** an allowed list of extensions, plus the **file signature** (also called magic bytes). An `.exe` renamed to `.pdf` does not start with `%PDF`.
- **Name:** a user can send `../../web.config` as the file name. This is **path traversal**. Use a new GUID name, and keep the original name only as data.
- **Storage:** a private Blob container, not `wwwroot`.
- **Access:** on download, check the owner. Otherwise any user can change the ID in the URL. This bug is called **IDOR** (insecure direct object reference).
- **Malware:** Microsoft Defender for Storage can scan new blobs. Mark files "pending" until the scan passes.
- **Serving:** send `Content-Disposition: attachment` and the right `Content-Type`, so the browser does not run an uploaded HTML file.

</details>

**Follow-ups:**
- Is the `ContentType` the browser sends safe to trust? (No, the client sets it.)
- How would you handle a zip file that could unpack to 10 GB?

**Avoid saying:** "We check the extension, so it is safe." Anyone can rename a file.

### Q5. How do you handle very large files, like 1 GB videos?

**Say this first:** I do not send large files through the API. The API checks the user and returns a short-lived SAS URL with write access to one blob. Angular uploads straight to Blob Storage in blocks, then tells the API the upload is done.

<details>
<summary>Deeper answer</summary>

This is the **valet key pattern**: the API hands out a limited key instead of carrying the data itself. Benefits:

- The API does not hold a 1 GB request open.
- No IIS or Kestrel limit to raise.
- The Azure Storage JavaScript library (`@azure/storage-blob`) uploads in blocks, retries failed blocks, and reports progress.

Steps: `POST /api/uploads` returns a SAS URL for one new blob name, valid for a few minutes, with create and write rights only. Angular uploads. Then `POST /api/uploads/{id}/complete` makes the API check the blob size and type and save the metadata.

With managed identity, the API creates a **user delegation SAS** instead of using the account key. Downloads work the same way: the API returns a read-only SAS URL.

If files must pass through the API, stream them with `MultipartReader` and `[DisableRequestSizeLimit]`, so nothing is buffered in full.

</details>

**Follow-ups:**
- What is the difference between an account SAS and a user delegation SAS?
- How do you set CORS on Blob Storage for direct uploads?

**Avoid saying:** "Raise all limits to 2 GB." It ties up server memory and threads, and a slow network breaks it.

### Q6. How do you download a file that needs a JWT, and keep its name?

**Say this first:** A plain link cannot send the `Authorization` header. So I call the API with `HttpClient` and `responseType: 'blob'`, read the name from `Content-Disposition`, and save it with an object URL. The API must expose that header through CORS.

<details>
<summary>Deeper answer</summary>

Steps in Angular:

1. `http.get(url, { responseType: 'blob', observe: 'response' })`, so you get both body and headers.
2. Read `Content-Disposition`. Prefer the `filename*=UTF-8''...` part for non-English names.
3. `URL.createObjectURL(blob)`, set it on a hidden `<a download>`, click it, then revoke the URL.

If Angular and the API are on different origins, the browser hides most headers. Add `.WithExposedHeaders("Content-Disposition")` to the CORS policy.

The blob is held in browser memory, which is fine for reports. For big files, return a short-lived SAS URL, or a one-time download token in the URL, and let the browser download it.

</details>

**Follow-ups:**
- How do you open a PDF in a new tab instead of saving it? (`Content-Disposition: inline`)
- How do you return an Excel export made on the fly?

**Avoid saying:** "Put the JWT in the download URL." URLs end up in logs and browser history.

### Q7. Upload works locally but fails in production with 413 or 404.13. Why?

**Say this first:** A size limit is hit before the code runs. 413 usually comes from Kestrel or `[RequestSizeLimit]`. 404.13 comes from IIS request filtering, whose `maxAllowedContentLength` default is about 28.6 MB.

<details>
<summary>Deeper answer</summary>

Check every layer that has a limit:

| Layer | Setting | Default |
| --- | --- | --- |
| IIS | `requestLimits maxAllowedContentLength` (bytes) | 30,000,000 |
| ASP.NET on .NET Framework | `httpRuntime maxRequestLength` (KB) | 4096 |
| Kestrel | `MaxRequestBodySize` (bytes) | 30,000,000 |
| ASP.NET Core forms | `FormOptions.MultipartBodyLengthLimit` | 128 MB |
| Azure Front Door, Application Gateway or a proxy | their own body limits | check the docs |

The local dev server may have different settings, so it works there. Also check request timeouts for slow uploads.

</details>

**Follow-ups:**
- Why does `[RequestSizeLimit]` not help when IIS rejects first?
- How do you change the Kestrel limit for one endpoint only?

**Avoid saying:** "The API has a bug." The request never reached the API.

### Q8. How did you do file upload in .NET Framework 4.6.1 with Web API 2?

**Say this first:** Web API 2 has no `IFormFile`. I checked `Request.Content.IsMimeMultipartContent()`, then read the parts with `ReadAsMultipartAsync` and a stream provider. For download, I returned an `HttpResponseMessage` with `StreamContent` and a `ContentDisposition` header.

<details>
<summary>Deeper answer</summary>

```csharp
// Web API 2 on .NET Framework 4.6.1
[HttpPost, Route("api/documents")]
public async Task<IHttpActionResult> Upload()
{
    if (!Request.Content.IsMimeMultipartContent())
        return StatusCode(HttpStatusCode.UnsupportedMediaType);

    var provider = new MultipartMemoryStreamProvider();   // keeps parts in memory: small files only
    await Request.Content.ReadAsMultipartAsync(provider);
    var part = provider.Contents.First();
    var name = part.Headers.ContentDisposition.FileName.Trim('"');
    using (var stream = await part.ReadAsStreamAsync())
    {
        // check signature, upload to Blob Storage, save metadata (same as in Core)
    }
    return Ok();
}
```

For bigger files, `MultipartFormDataStreamProvider` writes parts to a temp folder on disk. Raise both `maxRequestLength` and `maxAllowedContentLength` in `web.config`. In MVC 5, the action can take `HttpPostedFileBase file` instead.

</details>

**Follow-ups:**
- What is the difference between the memory and the disk stream providers?
- How would you move this code to ASP.NET Core?

**Avoid saying:** "Web API 2 cannot take files." It can, through the multipart APIs.

## Mistakes in real projects

1. **Setting `Content-Type: multipart/form-data` by hand.** The boundary is missing, so the API sees no file. Fix: do not set the header; let the browser do it.
2. **Using the user's file name as the storage path.** It allows path traversal and name clashes. Fix: a GUID name, and keep the original name in SQL Server.
3. **Raising only one size limit.** IIS still rejects the file with 404.13. Fix: raise the IIS, Kestrel and form limits together, and test with a real big file on the server.
4. **No ownership check on download.** Any user can change the ID and get other people's files. Fix: check the owner, and return 404.
5. **Reading the whole file into memory.** `ReadAllBytes` or `MemoryStream` for big files uses huge memory under load. Fix: stream to and from Blob Storage, or use SAS URLs.

## Compare with

| | Through the API (`IFormFile`) | Direct to Blob Storage (SAS URL) |
| --- | --- | --- |
| Who carries the bytes | The API | The browser talks to Azure Storage |
| Size limits | IIS, Kestrel, form options | Blob Storage limits only |
| API load | High for big files | Low: only small JSON calls |
| Checks before storing | Easy, in the action | After upload, in a "complete" step or a scan |
| Best for | Small files, under about 10 to 20 MB | Large files, videos, many uploads |

## Where I used this

- What files did your app accept, and how large could they be?
- Where did you store them: Blob Storage, SQL Server, or a file share? Why?
- Did you ever hit a size limit in production? Which layer was it, and how did you find it?
- How did you protect downloads so users saw only their own files?

## Remember this

- Angular: `FormData`, no manual `Content-Type`, progress with `observe: 'events'`. Angular 22 needs `withXhr()`.
- API: `IFormFile`, size limit, allowed extensions, file signature, GUID name.
- Store files in Azure Blob Storage, metadata in SQL Server. Never in `wwwroot`.
- Download with `responseType: 'blob'`, read `Content-Disposition`, and expose it in CORS.
- Big files: SAS URL, direct to Blob Storage. Raise IIS and Kestrel limits only for moderate sizes.
