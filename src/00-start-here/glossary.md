# Glossary

> Type: Guide · Checked on: 2026-12-22

Short, plain meanings of words used across the book. Each page explains its own words in more detail.

| Word | Meaning in plain English |
| --- | --- |
| Abstract class | A class you cannot create directly. It gives shared code and members that child classes must fill in. |
| Abstraction | Showing what something does and hiding how it does it. |
| Access modifier | A word like `public` or `private` that says who can use a class or member. |
| ACID | Four promises of a transaction: atomic, consistent, isolated and durable. |
| Action filter | Code in MVC or Web API that runs before and after an action. |
| ADO.NET | The basic .NET classes for talking to a database with connections and commands. |
| ADR | Architecture Decision Record. A short note that says what was decided and why. |
| Aggregate | In domain-driven design, a group of objects that is changed and saved as one unit. |
| Agile | A way of working in small steps with frequent feedback. |
| AOT | Ahead-of-time compilation. Code is turned into machine code before the app runs. |
| API | A set of URLs or methods that other code can call to use a program. |
| API gateway | One front door that receives calls and sends them to the right service. |
| App Service | The Azure service that hosts web apps and APIs without managing servers. |
| Application pool | An IIS setting that runs one or more sites in their own worker process. |
| Artifact | A file made by a build, kept so it can be deployed later. |
| AsNoTracking | An EF option to read data without tracking changes. It saves memory and time. |
| Assembly | A compiled .NET file, a `.dll` or `.exe`, that holds code and its details. |
| Assembly binding redirect | A config entry that makes .NET load a different version of a library. |
| Async | Code that starts a slow job, like a database call, and does other work until the job is done. |
| Attribute | A label in square brackets that adds information to code. |
| Audience (token) | The API that a token was made for. |
| Authentication | Checking who you are, for example with a password or a token. |
| Authorization | Checking what you are allowed to do, after we know who you are. |
| Azure DevOps | Microsoft's tools for work items, code, pipelines and packages. |
| Backend for frontend | A small API made for one kind of client, such as the web app. |
| Base class | A class that other classes inherit from. |
| Big O | A way to say how time or memory grows as the input grows. |
| Binding | Linking data in code to what shows on screen, or request data to method values. |
| Blob Storage | Azure storage for files such as images and documents. |
| Boxing | Wrapping a value type in an object, which creates a new item on the heap. |
| Branch (Git) | A separate line of work in the code history. |
| Breaking change | A change that makes old code or old clients stop working. |
| Bundle | The JavaScript and CSS files that a build joins together for the browser. |
| Cache | A fast store that keeps copies of data so it is not fetched again. |
| Cancellation token | A value passed to async work so the caller can ask it to stop. |
| CAP theorem | When a network split happens, a distributed store must choose between consistency and availability. |
| CDN | Content Delivery Network. Servers in many places that send files from close to the user. |
| Change detection | How Angular finds what changed and updates the screen. |
| Change tracker | The part of EF that remembers which objects were added, edited or removed. |
| CI/CD | Build and test on every change, then deliver it in an automated way. |
| Circuit breaker | A rule that stops calls to a failing service for a while. |
| Claim | One fact about a user inside a token or identity, such as a role. |
| Closure | A function that remembers the variables around it from where it was made. |
| CLR | The Common Language Runtime. It runs .NET code, manages memory and handles errors. |
| CLS | Common Language Specification. Rules that let different .NET languages work together. |
| Clustered index | The index that decides how table rows are stored. A table has one at most. |
| Code review | Another developer reads your change before it is merged. |
| Cohesion | How closely the parts of one class or module belong together. |
| Collation | SQL Server rules for how text is compared and sorted. |
| Component (Angular) | A class with a template that draws one piece of the screen. |
| Composition | Building an object from other objects instead of inheriting. |
| Connection pool | A set of open database connections that are reused. |
| Connection string | The text that tells an app how to reach a database. |
| Consistency (eventual) | Copies of data may differ for a short time, then they match. |
| Constraint (SQL) | A rule on a table that the database enforces, such as unique or foreign key. |
| Constructor | Code that runs when an object is created. |
| Container (DI) | The part of the app that creates objects and passes them to the classes that need them. |
| Content negotiation | The server picks a response format based on what the client asks for. |
| Contravariance | Using a more general type where a more specific one is expected, for input. |
| Core Web Vitals | Google's measures of how fast and steady a page feels. |
| CORS | Browser rules that decide if a page on one site may call an API on another site. |
| Coupling | How much one part of the code depends on another. |
| Covariance | Using a more specific type where a more general one is expected, for output. |
| Covering index | An index that holds every column a query needs. |
| CQRS | Command Query Responsibility Segregation. Separate models for writing and reading. |
| CRUD | Create, read, update and delete. |
| CSRF | Cross-Site Request Forgery. Another site makes your browser send a request you did not want. |
| CSS specificity | The score that decides which CSS rule wins when rules clash. |
| CTE | A named, temporary result inside one SQL query, written with `WITH`. |
| CTS | Common Type System. The shared rules for types in .NET. |
| Cursor | A SQL tool that walks through rows one at a time. It is often slow. |
| DaemonSet | A Kubernetes object that runs one copy of a pod on each node. |
| Dapper | A small library that maps SQL results to C# objects. |
| Data annotation | An attribute such as `[Required]` that adds validation or mapping rules. |
| DataReader | A fast, forward-only way to read database rows. |
| DataSet | An in-memory copy of tables that works without an open connection. |
| DbContext | The EF class that talks to the database and tracks changes to your objects. |
| Deadlock | Two pieces of work each wait for the other to finish, so neither can go on. |
| Debounce | Wait until input pauses before doing the work. |
| Decorator (TypeScript) | A label like `@Component` that adds behaviour or information to a class. |
| Deferred execution | A LINQ query runs only when you read its results. |
| Delegate | A type that holds a reference to a method. |
| Denormalization | Copying data on purpose so reads are faster. |
| Dependency | Something a piece of code needs in order to work. |
| Dependency injection | Giving a class the objects it needs from outside, instead of creating them inside. |
| Deployment slot | A second copy of an Azure app used to release and swap with little downtime. |
| Destructor | A finalizer. It may run when the collector removes an object. |
| Digest cycle | The AngularJS loop that checks watched values for changes. |
| Directive | An Angular class that changes how an element looks or behaves. |
| Dirty read | Reading data that another transaction has not committed yet. |
| Docker | A tool that packs an app and its needs into an image that runs anywhere. |
| DOM | Document Object Model. The browser's tree of the page's elements. |
| Domain model | Classes that describe the business and its rules. |
| DTO | Data Transfer Object. A simple class that carries data between layers or systems. |
| Edmx | The EF6 designer file that maps a database to classes. |
| Encapsulation | Keeping data private and changing it only through methods or properties. |
| Endpoint | One URL and verb that an API answers. |
| Entity | An object with its own identity that is saved in the database. |
| Entra ID | Microsoft's cloud sign-in service, earlier called Azure Active Directory. |
| Enum | A type with a fixed set of named values. |
| Environment | A place where the app runs, such as test or production. |
| Event (C#) | A way for a class to tell others that something happened. |
| Event loop | The JavaScript cycle that runs code, then queued callbacks. |
| Event-driven | Parts of a system react to messages that say something happened. |
| Execution plan | The steps SQL Server chose to run a query. |
| Extension method | A static method that you call as if it belonged to another type. |
| Facade | A simple class that hides a complex set of classes. |
| Factory | Code whose job is to create objects. |
| Feature flag | A switch that turns a feature on or off without a new release. |
| Filter (MVC) | Code that runs at set points around an action. |
| Finalizer | Code the collector may run before freeing an object. |
| Fluent API | Method calls that configure EF mapping in code. |
| Foreign key | A column that points to a row in another table. |
| Function app | An Azure app that runs small pieces of code when something triggers them. |
| GAC | Global Assembly Cache. A shared folder for .NET Framework libraries on a machine. |
| Garbage collection | The runtime finds objects nobody uses any more and frees their memory. |
| Generation (GC) | An age group for objects. New objects are checked more often. |
| Generics | Code that works with many types while keeping type safety. |
| Git | A tool that records the history of code changes. |
| Global.asax | A classic ASP.NET file that handles application events. |
| GraphQL | A query language where the client asks for exactly the fields it needs. |
| gRPC | A fast way for services to call each other using HTTP/2 and Protocol Buffers. |
| Guard (Angular) | A check that allows or blocks moving to a route. |
| Handler (IIS) | The code that produces the response for a request. |
| Hash | A fixed-size value made from data. It cannot be turned back into the data. |
| HashSet | A collection with no repeated items and fast lookup. |
| Health check | An endpoint that says whether an app can do its work. |
| Heap | The memory area for objects that the garbage collector manages. |
| Hoisting | JavaScript registers declarations before running the code in a scope. |
| HSTS | A header that tells the browser to use HTTPS only. |
| HTTPS | HTTP sent over an encrypted connection. |
| Hydration | Making server-drawn HTML interactive in the browser. |
| Idempotent | Doing the same request twice has the same effect as doing it once. |
| IIS | Internet Information Services, the Windows web server that hosts ASP.NET apps. |
| IL | Intermediate Language. The code a .NET compiler produces before JIT. |
| Immutable | Cannot change after it is created. |
| Index (SQL) | A sorted structure that helps the database find rows fast, like a book's index. |
| Indexer | A member that lets you use square brackets on your object. |
| Inheritance | A class takes members from a parent class. |
| Injector | The Angular object that creates and hands out services. |
| Integration test | A test that checks several parts working together. |
| Interceptor | Angular code that sees every HTTP request and response. |
| Interface | A contract that lists members a type must provide. |
| Inversion of control | A framework creates and calls your objects instead of your code doing it all. |
| Isolation level | How much one transaction can see of another's work. |
| Issuer | The service that created and signed a token. |
| JIT | Just-in-time compiler. It turns IL into machine code while the app runs. |
| Join | Combining rows from two tables using a condition. |
| JWT | JSON Web Token. A signed token that carries who the user is and what they may do. |
| Kestrel | The web server built into ASP.NET Core. |
| Key Vault | The Azure store for secrets, keys and certificates. |
| Kubernetes | A system that runs and scales containers across machines. |
| Lambda | A short function written inline with `=>`. |
| Latency | The time one request takes from start to answer. |
| Lazy loading | Loading code or data only when it is first needed. |
| Lifecycle hook | A method Angular calls at a set point in a component's life. |
| LINQ | Language Integrated Query. C# methods like `Where` and `Select` to filter and shape data. |
| Load balancer | A device or service that spreads requests across servers. |
| Lock | A way to let only one thread run a piece of code at a time. |
| LTS | Long Term Support. A .NET release supported for 3 years. |
| Managed code | Code run and watched by the CLR. |
| Managed identity | An Azure identity for an app, so no password sits in its settings. |
| Manifest | The data inside an assembly that lists its files, version and references. |
| Materialized | A query has run and its results are now in memory. |
| Memory leak | Memory that stays in use because something still refers to it. |
| Merge | Joining the work of one branch into another. |
| Message queue | A store where messages wait until a worker handles them. |
| Microservice | A small service that is built and deployed on its own. |
| Middleware | Code that runs on every request, before and after your controller or endpoint. |
| Migration (EF) | A file that changes the database schema to match your C# model. |
| Minimal API | A short style of defining endpoints in ASP.NET Core without controllers. |
| Mock | A fake object in a test that also checks how it was called. |
| Model binding | Turning request data into the values of method parameters. |
| Monolith | An app built and deployed as one unit. |
| MSBuild | The build engine for .NET projects. |
| Multi-targeting | Building one library for more than one .NET version. |
| Multicast delegate | A delegate that calls several methods in order. |
| Mutex | A lock that can also work across processes. |
| MVC | Model, View, Controller. A pattern that splits data, screen and request handling. |
| NgModule | The older Angular way to group components and services. |
| NgRx | A library for app state in Angular. |
| Non-clustered index | A separate index that points back to the table rows. |
| Normalization | Organising tables so each fact is stored once. |
| NoSQL | Databases that do not use the classic table and join model. |
| NuGet | The package manager for .NET. |
| OAuth 2.0 | A standard that lets an app get limited access without the user's password. |
| Observable | An RxJS stream of values over time that you can subscribe to. |
| OnPush | An Angular setting that checks a component less often. |
| OpenAPI | A standard file that describes an HTTP API. |
| OpenID Connect | A sign-in layer built on OAuth 2.0. |
| ORM | Object-Relational Mapper. A library, like EF, that maps tables to C# classes. |
| Outbox pattern | Save a message in the same database transaction, then send it later. |
| Overloading | Several methods with one name but different parameters. |
| Overriding | A child class replaces a virtual method of its parent. |
| OWASP | A group that publishes common web security risks. |
| P/Invoke | Calling native Windows or C code from .NET. |
| Pagination | Sending a long list in small parts. |
| Parameterized query | A query where values are sent separately from the SQL text. |
| Partial class | One class split across more than one file. |
| Pipe (Angular) | A function used in a template to format a value, like `{{ price \| currency }}`. |
| Pipeline (CI) | The automated steps that build, test and deploy code. |
| Pipeline (request) | The ordered steps that every request passes through. |
| Pod | The smallest thing Kubernetes runs, with one or more containers. |
| Polymorphism | One call can do different things based on the real type. |
| Postback | A WebForms page sends itself back to the server. |
| Postmortem | A written review after an incident, without blame. |
| Primary key | The column or columns that identify each row. |
| Promise | A JavaScript object for a result that arrives later. |
| Pull request | A request to review and merge a branch. |
| Race condition | The result depends on which thread or task runs first. |
| Rate limiting | Allowing only a set number of requests in a time window. |
| Razor | The syntax that mixes C# with HTML in .NET views. |
| Reactive forms | Angular forms defined and controlled in TypeScript. |
| Rebase | Replaying your commits on top of another branch. |
| Record | A C# type with built-in value-based equality. |
| Redis | A fast in-memory data store, often used as a cache. |
| Reference type | A type whose variables hold a reference to an object. |
| Reflection | Looking at types and members while the program runs. |
| Refresh token | A long-lived token used to get a new access token. |
| Repository pattern | A class that hides how data is loaded and saved. |
| Resilience | Coping with failures using retries, timeouts and circuit breakers. |
| Resolver | Angular code that loads data before a route opens. |
| REST | A style of API built around resources and HTTP verbs. |
| Rollback | Undoing a transaction or returning to the last good release. |
| Route | A rule that maps a URL to code. |
| RxJS | A library for working with streams of events. |
| Saga | A series of steps across services, with actions to undo them on failure. |
| Salt | Random data added to a password before hashing. |
| Scoped | A DI lifetime: one object per HTTP request. |
| Serialization | Turning an object into text or bytes, such as JSON, and back. |
| Sharding | Splitting data across several databases. |
| Signal | An Angular value that tells the screen to update when it changes. |
| SignalR | A .NET library that pushes messages from server to browser. |
| Singleton | One object shared by the whole app. |
| SOAP | An XML-based way for services to exchange messages. |
| SOLID | Five design rules for code that is easier to change. |
| Span | A view over a block of memory that avoids copying it. |
| SSR | Server-side rendering. The server draws the first HTML. |
| Stack | The memory area for method calls and many local values. |
| Standalone component | An Angular component that does not need an NgModule. |
| State | Data the app remembers and shows. |
| Stored procedure | Named SQL saved in the database that you can call with parameters. |
| Strangler fig | Replacing an old system piece by piece while it keeps running. |
| Struct | A value type that you define. |
| STS | Standard Term Support. A .NET release supported for a shorter time than LTS. |
| Subject | An RxJS object that is both a source of values and a listener. |
| Subscription | The link created when you listen to an observable. |
| Task (C#) | An object that stands for work that finishes now or later. |
| TDD | Test-driven development. Write a failing test, make it pass, then tidy the code. |
| Technical debt | Shortcuts that make later changes slower. |
| Test double | Any stand-in used in a test, such as a stub or mock. |
| Thread | A path of execution inside a process. |
| Thread pool | A set of reusable threads managed by .NET. |
| Thread pool starvation | Work waits because pool threads are blocked. |
| Throughput | How much work a system finishes in a given time. |
| TLS | The protocol that encrypts traffic such as HTTPS. |
| Token | A piece of data that proves identity or access. |
| Tracking (EF) | EF keeps a copy of loaded objects so it can save changes. |
| Transaction | Several database changes that succeed or fail together. |
| Transient | A DI lifetime: a new object every time one is asked for. |
| Tree shaking | A build step that removes unused code. |
| Trigger | SQL that runs on its own when data changes. |
| TypeScript | JavaScript with types that are checked before it runs. |
| Unboxing | Taking a value type back out of an object. |
| Unit of work | A pattern that saves a set of changes together. |
| Unit test | A small, fast test that checks one piece of code on its own. |
| Unmanaged code | Code that runs outside the control of the CLR. |
| Value type | A type whose variable holds the data itself. |
| Versioning (API) | Running old and new forms of an API side by side. |
| ViewState | WebForms data saved in a hidden field so the page remembers values between postbacks. |
| Virtual method | A method that a child class is allowed to override. |
| WCF | Windows Communication Foundation. A .NET Framework way to build services. |
| Web API | An API served over HTTP, or the Microsoft framework for building one. |
| web.config | The XML settings file of classic ASP.NET apps. |
| WebForms | The older ASP.NET way of building pages with server controls. |
| WebSocket | A connection that stays open so both sides can send messages. |
| Window function | SQL that calculates across related rows without grouping them away. |
| Worker process | The IIS process, `w3wp.exe`, that runs your app. |
| WSDL | An XML file that describes a SOAP service. |
| XSS | Cross-Site Scripting. An attacker's script runs in another user's browser. |
| YAML | A plain text format often used for pipeline and container settings. |
| Zone.js | A library that tells Angular when to check the screen for changes. Newer Angular can work without it. |
| Zoneless | Angular running change detection without Zone.js. |
