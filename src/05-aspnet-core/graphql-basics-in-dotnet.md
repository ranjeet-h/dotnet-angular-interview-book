# GraphQL basics in .NET

> Type: A · Level: Mid · Asked in: backend, full stack · Checked on: 2026-12-22

## Why this exists

Your product page in Angular needs a product's name, price, its seller's name and the top 3 reviews. With REST, the page calls `/products/7`, then `/sellers/12`, then `/products/7/reviews`. That is three calls. Each call also returns 30 fields the page does not use. The mobile app wants a different set of fields, so the backend team keeps adding new endpoints for each screen.

GraphQL turns this around. The client sends one request that says exactly which fields it wants, across related objects. The server returns exactly that shape, in one round trip.

## The idea in plain words

Think of a thali restaurant versus ordering à la carte. A REST endpoint is a fixed thali. You get every dish on the plate, whether you want it or not. To get a dish from another thali, you order a second plate.

GraphQL is like writing your own order slip: "dal, two rotis, and the paneer from the other menu". The kitchen sends one plate with only those items.

- The menu card listing every dish is the **schema**.
- Your order slip is the **query**.
- The cooks who make each dish are the **resolvers**.

**GraphQL** is a query language for APIs. It has one endpoint, usually `/graphql`. The client describes the data it needs, and the server returns JSON in the same shape. It was created at Facebook and is now an open standard.

## How it works

1. The server defines a **schema**. The schema is a typed list of everything a client can ask for. It has **types** (like `Product`), **queries** (read data), **mutations** (change data) and **subscriptions** (get live updates).
2. The client sends a POST to `/graphql` with a query that lists the fields it wants.
3. The server checks the query against the schema. Unknown fields or wrong types are rejected before any code runs.
4. For each field, the server runs a **resolver**, a function that gets that field's data. Resolvers for related objects run after their parent.
5. The server builds JSON in the exact shape of the query and returns it. Errors go in an `errors` array next to `data`.

```mermaid
flowchart LR
    A[Angular: one POST /graphql] --> V[Validate query against schema]
    V --> Q[Resolver: product 7]
    Q --> S[Resolver: seller of product]
    Q --> R[Resolver: top 3 reviews]
    S --> J[Build JSON in the query's shape]
    R --> J
    J --> A
```

Two problems GraphQL solves:

- **Over-fetching:** getting more fields than you need. GraphQL returns only the fields you ask for.
- **Under-fetching:** needing many calls to build one screen. GraphQL gets related data in one call.

One problem GraphQL brings: the **N+1 problem**. A list of 50 orders, each with a customer, can run 1 query for the orders plus 50 queries for customers. The fix is a **DataLoader**, which collects all 50 customer IDs and loads them in one query.

## Code you would write at work

The most used .NET library is **Hot Chocolate** (package `HotChocolate.AspNetCore`). The other common one is **GraphQL.NET**. These examples use Hot Chocolate on .NET 8 and later. Attribute and setup details change between major versions, so check the docs for your version.

```csharp
// Program.cs
builder.Services
    .AddGraphQLServer()
    .AddQueryType<Query>()
    .AddMutationType<Mutation>()
    .AddProjections()   // select only the asked columns in SQL
    .AddFiltering()     // adds a "where" argument
    .AddSorting();      // adds an "order" argument

app.MapGraphQL();       // serves /graphql, with a web IDE for testing in development
```

```csharp
public class Query
{
    // Order of these attributes matters: paging, projection, filtering, sorting
    [UsePaging(MaxPageSize = 50)]
    [UseProjection]
    [UseFiltering]
    [UseSorting]
    public IQueryable<Product> GetProducts([Service] AppDbContext db) => db.Products;
    // Hot Chocolate drops "Get", so the field is called "products"
}

public record AddProductInput(string Name, decimal Price);

public class Mutation
{
    public async Task<Product> AddProductAsync(AddProductInput input, [Service] AppDbContext db)
    {
        var product = new Product { Name = input.Name, Price = input.Price };
        db.Products.Add(product);
        await db.SaveChangesAsync();
        return product; // the client picks which fields of the new product it wants back
    }
}
```

The client sends this. EF Core turns it into one SQL query with only `Id`, `Name` and `Price`, a `WHERE Price > 1000`, and an `ORDER BY Name`.

```graphql
query {
  products(first: 10, where: { price: { gt: 1000 } }, order: { name: ASC }) {
    nodes { id name price }
    pageInfo { hasNextPage endCursor }
  }
}
```

Calling it from Angular with plain `HttpClient`. Libraries like Apollo Angular add caching, but they are not required.

```typescript
const query = `query ($min: Decimal!) {
  products(where: { price: { gt: $min } }) { nodes { id name price } }
}`;

// Variables keep values out of the query text, like SQL parameters
this.http.post<{ data: { products: { nodes: Product[] } } }>('/graphql', {
  query,
  variables: { min: 1000 },
}).subscribe(res => this.products = res.data.products.nodes);
```

Fixing N+1 with a DataLoader. The resolver asks the loader for one customer. The loader waits until all orders in the list have asked, then runs one SQL query with `WHERE Id IN (...)`.

```csharp
[ExtendObjectType(typeof(Order))]
public class OrderExtensions
{
    // CustomerByIdDataLoader is a BatchDataLoader<int, Customer> you write once.
    // Its constructor differs between Hot Chocolate versions; check the docs.
    public Task<Customer?> GetCustomerAsync([Parent] Order order, CustomerByIdDataLoader loader, CancellationToken ct)
        => loader.LoadAsync(order.CustomerId, ct);
}
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| .NET Framework 4.x | No built-in GraphQL. GraphQL.NET supports .NET Framework through .NET Standard 2.0. Check the package page for the version that still supports your Framework. | "On .NET Framework, GraphQL.NET is the usual choice. Most of our Framework APIs stayed REST." |
| ASP.NET Core 2.x to 7 | No built-in GraphQL from Microsoft. Hot Chocolate and GraphQL.NET became the main libraries. | "GraphQL in .NET is always a library, not part of ASP.NET Core." |
| .NET 8 to 10 and later | Same libraries, newer major versions. Hot Chocolate's setup, IDE name and some attributes changed across its major versions, such as 13 to 14 and later. | "The concepts are the same. I check the library's migration guide when I upgrade." |
| Azure | Azure API Management can front a GraphQL API, or build one over REST backends. Data API builder can expose an Azure SQL or SQL Server database as REST and GraphQL. | "In Azure we put the GraphQL API behind API Management for auth and limits." |

## Interview questions

### Q1. What is GraphQL, and how is it different from REST?

**Say this first:** GraphQL is a query language for APIs. The client sends one query to one endpoint and gets exactly the fields it asks for. REST has many endpoints, each with a fixed response shape. GraphQL fixes over-fetching and under-fetching, but it makes caching and security harder.

<details>
<summary>Deeper answer</summary>

| | GraphQL | REST |
| --- | --- | --- |
| Endpoints | One, `/graphql` | One per resource |
| Response shape | Chosen by the client | Fixed by the server |
| Related data | One request | Often several requests |
| HTTP caching | Hard, because it is mostly POST | Easy with GET and ETags |
| Errors | Often HTTP 200 with an `errors` array | HTTP status codes |
| Contract | Typed schema, always there | OpenAPI, optional |

GraphQL fits apps with many screens and clients that need different shapes, like web plus mobile. REST fits simple CRUD APIs, public APIs and file downloads.

</details>

**Follow-ups:**
- When would you not use GraphQL?
- Can you use REST and GraphQL in the same app?

**Avoid saying:** "GraphQL is a database." It is an API layer. It can sit on SQL Server, other APIs or anything else.

### Q2. What are queries, mutations and subscriptions?

**Say this first:** Queries read data. Mutations change data, like create, update or delete. Subscriptions keep a connection open, usually a WebSocket, so the server can push updates to the client.

<details>
<summary>Deeper answer</summary>

Top-level fields in a query can run in parallel. Top-level fields in a mutation run one after another, in order. This is because each change may depend on the last. Subscriptions are good for live data like order status. In .NET they need a transport like WebSockets and, with many servers, a shared pub/sub such as Redis.

</details>

**Follow-ups:**
- How are mutations different from queries in how they run?
- How would you scale subscriptions?

**Avoid saying:** "Mutations are just queries with a different name." They run in order and are meant for changes.

### Q3. What is the N+1 problem in GraphQL, and how do you fix it?

**Say this first:** When a list resolver returns 50 orders and each order resolves its customer, you get 1 query plus 50 more. That is N+1. The fix is a DataLoader. It collects all the customer IDs for the list and loads them in one batched query.

<details>
<summary>Deeper answer</summary>

Without a DataLoader, SQL Server gets:

```sql
SELECT Id, CustomerId, Total FROM Orders;
SELECT Id, Name FROM Customers WHERE Id = 1;
SELECT Id, Name FROM Customers WHERE Id = 2;
-- 48 more queries like these
```

With a DataLoader:

```sql
SELECT Id, CustomerId, Total FROM Orders;
SELECT Id, Name FROM Customers WHERE Id IN (1, 2, 3);  -- all the ids in one list
```

A DataLoader also caches results within one request. So if two orders share a customer, that customer is loaded once. Hot Chocolate and GraphQL.NET both have DataLoader support.

</details>

**Follow-ups:**
- Is N+1 also a problem in EF Core without GraphQL?
- Does projection solve N+1 for you?

**Avoid saying:** "GraphQL is always faster than REST." Without DataLoaders it can be much slower.

### Q4. How do you secure a GraphQL API?

**Say this first:** Normal authentication and authorization still apply, with `[Authorize]` on fields or types. On top of that, I limit query depth and query cost, cap page sizes, and use timeouts. Clients can write any query, so one bad query could load the whole database.

<details>
<summary>Deeper answer</summary>

In Hot Chocolate, use its own `[Authorize]` attribute from the `HotChocolate.Authorization` namespace. Also call `AddAuthorization()` on the GraphQL builder. The ASP.NET Core attribute of the same name does not protect fields.

Risks that REST does not have:

- **Deep queries:** `customer { orders { customer { orders { ... } } } }` can blow up.
- **Huge lists:** asking for every product with every review.
- **Introspection:** anyone can read the full schema. Some teams turn it off in production.

Fixes include max depth, cost analysis, `MaxPageSize` on paging, and request timeouts. Many teams also use **persisted queries**, where only queries saved in advance can run. Hot Chocolate has built-in options for several of these; check the docs for your version. In Azure, API Management in front adds rate limits and auth.

</details>

**Follow-ups:**
- What are persisted queries?
- How would you rate limit a GraphQL API where every call is a POST to one URL?

**Avoid saying:** "It has one endpoint, so it is easier to secure." One endpoint can run endless kinds of queries.

### Q5. Why is caching harder with GraphQL?

**Say this first:** REST uses GET and URLs, so browsers, CDNs and Azure Front Door can cache responses by URL. GraphQL usually sends a POST to one URL with a different body each time. So HTTP caches cannot help, and you cache in other ways.

<details>
<summary>Deeper answer</summary>

Options:

- **Client cache:** Apollo Client caches objects by type and ID in the browser.
- **Server cache:** cache resolver results or DataLoader results in memory or Redis.
- **Persisted queries over GET:** the client sends a query ID in a GET URL, which HTTP caches can store.

</details>

**Follow-ups:**
- How does Apollo Client know two results are the same object?
- Would you use output caching for GraphQL?

**Avoid saying:** "GraphQL responses cannot be cached at all." They can, just not with plain URL caching.

### Q6. How do errors work in GraphQL?

**Say this first:** Many GraphQL servers return HTTP 200 even when part of the query fails. The response has `data` with what worked and an `errors` array with what failed. So the client must check the `errors` array, not only the status code.

<details>
<summary>Deeper answer</summary>

```json
{
  "data": { "product": { "name": "Laptop", "seller": null } },
  "errors": [ { "message": "Not authorized", "path": ["product", "seller"] } ]
}
```

This is called a **partial result**. It is useful because one broken field does not fail the whole screen. Do not return stack traces in `message` in production. Log the full error on the server, and send a safe message and an error code to the client.

</details>

**Follow-ups:**
- How does your Angular code handle a partial result?
- How do you add an error code to a GraphQL error?

**Avoid saying:** "A failed query returns 500." Most failures still return 200 with errors.

### Q7. Which .NET libraries do you use for GraphQL?

**Say this first:** The two main ones are Hot Chocolate and GraphQL.NET. Hot Chocolate is code-first and works well with EF Core, with filtering, sorting, paging and projection built in. GraphQL.NET is older and also widely used.

<details>
<summary>Deeper answer</summary>

**Code-first** means you write C# classes and the library builds the schema from them. **Schema-first** means you write the schema in GraphQL's own language, then map resolvers to it. Hot Chocolate supports both styles.

Projection with EF Core is a big win: the SQL selects only the columns the client asked for. But be careful with one `DbContext` per request. GraphQL servers may run resolvers in parallel, and `DbContext` is not thread-safe. Use the library's DbContext factory or pooling support.

</details>

**Follow-ups:**
- What is the difference between code-first and schema-first?
- Why can a shared DbContext fail in GraphQL?

**Avoid saying:** "ASP.NET Core has GraphQL built in." It does not; you add a library.

## Mistakes in real projects

1. **No DataLoader.** A list page sends hundreds of SQL queries. Fix: use DataLoaders for every related object.
2. **No limits on depth, cost or page size.** One query takes down the database. Fix: set max depth, cost limits and `MaxPageSize`.
3. **Shared DbContext with parallel resolvers.** Random "A second operation was started" errors. Fix: use the library's DbContext factory or pooling support.
4. **Treating HTTP 200 as success.** The Angular app shows half-empty screens with no error. Fix: always check the `errors` array.
5. **GraphQL for a simple CRUD API.** The team pays the cost of a schema and resolvers for little gain. Fix: use REST when screens map well to resources.

## Compare with

| | GraphQL | REST | OData |
| --- | --- | --- | --- |
| Who chooses fields | Client, in the query | Server | Client, with `$select` |
| Filtering | `where` argument (library feature) | Custom query parameters | `$filter` in the URL |
| Related data | Nested fields | Extra calls or custom endpoints | `$expand` |
| Transport | Mostly POST to one URL | GET, POST, PUT, DELETE on many URLs | GET with query options |
| Common in .NET | Hot Chocolate, GraphQL.NET | ASP.NET Core Web API | `Microsoft.AspNetCore.OData` |

## Where I used this

- Is there a screen in your Angular app that makes 3 or more API calls on load? Would GraphQL help?
- Has your team used OData in Web API 2? How does it compare to GraphQL?
- Do you have web and mobile clients that need different shapes of the same data?
- If you added GraphQL, how would you stop a client from sending a very heavy query?

## Remember this

- GraphQL: one endpoint, a typed schema, and the client picks the fields.
- Queries read, mutations change (in order), subscriptions push live updates.
- Fix N+1 with DataLoaders. Limit depth, cost and page size.
- Errors often come with HTTP 200 in an `errors` array.
- In .NET, use Hot Chocolate or GraphQL.NET; it is not built into ASP.NET Core.
