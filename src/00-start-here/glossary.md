# Glossary

> Type: Guide · Checked on: 2026-12-22

Short, plain meanings of words used across the book. Each page explains its own words in more detail.

| Word | Meaning in plain English |
| --- | --- |
| API | A set of URLs or methods that other code can call to use a program. |
| Assembly | A compiled .NET file, a `.dll` or `.exe`, that holds code and its details. |
| Async | Code that starts a slow job, like a database call, and does other work until the job is done. |
| Authentication | Checking who you are, for example with a password or a token. |
| Authorization | Checking what you are allowed to do, after we know who you are. |
| CLR | The Common Language Runtime. It runs .NET code, manages memory and handles errors. |
| Container (DI) | The part of the app that creates objects and passes them to the classes that need them. |
| CORS | Browser rules that decide if a page on one site may call an API on another site. |
| CTE | A named, temporary result inside one SQL query, written with `WITH`. |
| DbContext | The EF class that talks to the database and tracks changes to your objects. |
| Dependency injection | Giving a class the objects it needs from outside, instead of creating them inside. |
| Deadlock | Two pieces of work each wait for the other to finish, so neither can go on. |
| Garbage collection | The runtime finds objects nobody uses any more and frees their memory. |
| Idempotent | Doing the same request twice has the same effect as doing it once. |
| IIS | Internet Information Services, the Windows web server that hosts ASP.NET apps. |
| Index (SQL) | A sorted structure that helps the database find rows fast, like a book's index. |
| JWT | JSON Web Token. A signed token that carries who the user is and what they may do. |
| Kestrel | The web server built into ASP.NET Core. |
| LINQ | Language Integrated Query. C# methods like `Where` and `Select` to filter and shape data. |
| LTS | Long Term Support. A .NET release supported for 3 years. |
| Middleware | Code that runs on every request, before and after your controller or endpoint. |
| Migration (EF) | A file that changes the database schema to match your C# model. |
| Observable | An RxJS stream of values over time that you can subscribe to. |
| ORM | Object-Relational Mapper. A library, like EF, that maps tables to C# classes. |
| Pipe (Angular) | A function used in a template to format a value, like `{{ price \| currency }}`. |
| Scoped | A DI lifetime: one object per HTTP request. |
| Serialization | Turning an object into text or bytes, such as JSON, and back. |
| Signal | An Angular value that tells the screen to update when it changes. |
| Singleton | One object shared by the whole app. |
| STS | Standard Term Support. A .NET release supported for a shorter time than LTS. |
| Transient | A DI lifetime: a new object every time one is asked for. |
| Unit test | A small, fast test that checks one piece of code on its own. |
| ViewState | WebForms data saved in a hidden field so the page remembers values between postbacks. |
| Zone.js | A library that tells Angular when to check the screen for changes. Newer Angular can work without it. |
