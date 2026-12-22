# Dependency injection in Angular

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A product list component needs data from the API. So a developer writes `new ProductService(new HttpClient(...))` inside the component. Now the component must know how to build `HttpClient` and everything it needs. A unit test cannot swap in fake data. And every component that does this gets its own copy of the service, so shared data like the cart is lost.

Angular's **dependency injection** fixes this. A component only says, "I need `ProductService`." Angular builds it, decides who shares it, and hands it over.

## The idea in plain words

Think of the security guard in a big housing society. Each building has its own guard with a small register. The main gate has a head guard with a bigger register.

- A visitor asks the building guard first.
- If the building guard does not have the answer, the visitor goes to the main gate.
- If the main gate also does not know, the visitor is turned away with an error.

In Angular, the guards are **injectors**. The register entries are **providers**. A **provider** tells an injector how to create a value for a token. A **token** is the key you ask for, usually a class name.

**Dependency injection (DI)** in Angular means a class asks for what it needs, and an injector creates or finds it and passes it in.

## How it works

1. **You register a provider.** The most common way is `@Injectable({ providedIn: 'root' })` on the service. This registers it in the **root injector**, the main gate.
2. **A class asks for a dependency.** In Angular 14 and later, use `inject(ProductService)` in a field. Older code uses a constructor parameter: `constructor(private products: ProductService)`.
3. **Angular looks for a provider.** It starts at the component's own **element injector**. An element injector belongs to one component or directive in the page. Then it walks up through the parent components.
4. **If no component has it, Angular checks the environment injectors.** An **environment injector** belongs to the app or a lazy route, not to one element. Angular checks the route injector, then root, then platform.
5. **Angular creates the object once per injector.** The injector keeps it. The next class that asks the same injector gets the same object.
6. **If nobody has it, Angular throws `NullInjectorError: No provider for X!`**

```mermaid
flowchart BT
    C[Child component injector] --> P[Parent component injector]
    P --> R[Lazy route environment injector]
    R --> Root[Root environment injector]
    Root --> Plat[Platform injector]
    Plat --> N[Null injector: throws error]
```

Where you register a provider decides how many objects you get:

| Where you register | How many objects | Shared by |
| --- | --- | --- |
| `providedIn: 'root'` | one for the whole app | everyone |
| `providers` in a lazy route | one per lazy route | that route and its children |
| `providers` in an `@Component` | one per component instance | that component and its children |
| `providers` in a lazy-loaded NgModule (older apps) | one per lazy module | that module's components |

## Code you would write at work

**A root service with `inject()`** (Angular 14 and later):

```typescript
// product.service.ts
import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';

@Injectable({ providedIn: 'root' }) // one shared instance, removed from the bundle if unused
export class ProductService {
  private http = inject(HttpClient);

  getAll() {
    return this.http.get<Product[]>('/api/products');
  }
}
```

**An InjectionToken for config.** The API base URL is a string, not a class, so it needs a token:

```typescript
// app.config.ts
import { InjectionToken } from '@angular/core';

export const API_BASE_URL = new InjectionToken<string>('API_BASE_URL');

export const appConfig: ApplicationConfig = {
  providers: [
    provideHttpClient(),
    { provide: API_BASE_URL, useValue: environment.apiUrl }, // different per environment
  ],
};

// in any service
private baseUrl = inject(API_BASE_URL);
```

**A provider on a component.** Each open order form gets its own state:

```typescript
@Component({
  selector: 'app-order-form',
  providers: [OrderFormState], // new instance for each <app-order-form>; children share it
  template: `<app-order-lines /> <app-order-summary />`,
})
export class OrderFormComponent {}
```

**The four provider types:**

```typescript
providers: [
  { provide: Logger, useClass: ConsoleLogger },          // create this class for that token
  { provide: API_BASE_URL, useValue: 'https://api.example.com' }, // a fixed value
  { provide: Storage, useFactory: () => (isBrowser() ? localStorage : new MemoryStorage()) }, // decide at run time
  { provide: OldLogger, useExisting: Logger },           // an alias: same object as Logger
]
```

**Loading settings from the .NET API before the app starts** (Angular 19 and later):

```typescript
// app.config.ts
providers: [
  provideAppInitializer(() => {
    const config = inject(ConfigService);
    return config.load(); // Angular waits for this Promise or Observable before starting
  }),
]
```

**A fake service in a unit test:**

```typescript
TestBed.configureTestingModule({
  providers: [{ provide: ProductService, useValue: { getAll: () => of([fakeProduct]) } }],
});
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | One `$injector` per app. You register with `.service`, `.factory`, `.provider`, `.value` and `.constant`. DI uses parameter names, so minified code breaks unless you use the array form `['$http', function ($http) {}]`. | "AngularJS had one flat injector. We used the array syntax so minification did not break DI." |
| Angular 2 to 5 | Hierarchical injectors. Services go in NgModule `providers` or component `providers`. Constructor injection. | "Angular 2 added hierarchical injectors." |
| Angular 6 to 13 | `@Injectable({ providedIn: 'root' })` arrives. It is **tree-shakable**: unused services are removed from the bundle. | "We moved services from module providers to providedIn root." |
| Angular 14 | The `inject()` function. Standalone components. `providers` on routes. | "`inject()` works in field initializers and functional guards." |
| Angular 15 to 18 | `bootstrapApplication` with `provideRouter`, `provideHttpClient` and similar `provideX` functions. `providedIn: 'any'` is deprecated. | "New apps configure providers in `app.config.ts`, not in AppModule." |
| Angular 19 and later | `provideAppInitializer` replaces the `APP_INITIALIZER` token. `inject()` is the style the docs use. | "We use `inject()` everywhere now. It also works well with signals." |

## Interview questions

### Q1. What is dependency injection in Angular?

**Say this first:** Dependency injection means a class asks for what it needs, and Angular gives it. The class does not create its own services with `new`. This makes classes easy to test with fakes and lets Angular share one instance where needed.

<details>
<summary>Deeper answer</summary>

There are three parts. The **token** is what you ask for, usually a class. The **provider** says how to create the value. The **injector** stores the instances and hands them out. Angular has a tree of injectors, not one flat container. So the place where you register a provider decides how many instances exist and who shares them.

</details>

**Follow-ups:**
- What is a provider?
- What does `@Injectable()` do? (it lets Angular create the class and inject into it)

**Avoid saying:** "DI is only for services." Components, directives, pipes, guards and interceptors all use it.

### Q2. What is the difference between `providedIn: 'root'` and adding a service to a component's providers?

**Say this first:** `providedIn: 'root'` gives one instance for the whole app. Putting the service in a component's `providers` gives a new instance for each instance of that component. That component's children share it.

<details>
<summary>Deeper answer</summary>

Use root for shared things: the auth service, the cart, API services. Use component providers for state that belongs to one part of the screen. For example, two order forms open side by side need separate state. When the component is destroyed, its service instance is destroyed too, and `ngOnDestroy` runs on the service. `providedIn: 'root'` is also tree-shakable. If no code uses the service, the build removes it.

</details>

**Follow-ups:**
- What is the difference between `providers` and `viewProviders`? (`viewProviders` is not visible to content projected with `ng-content`)
- Can a service have `ngOnDestroy`? (yes)

**Avoid saying:** "Every service is a singleton in Angular." Only if it is provided in one injector.

### Q3. How does Angular find a dependency? Explain hierarchical injectors.

**Say this first:** Angular first checks the element injector of the component that asks. Then it walks up the parent components. If none has it, it checks the environment injectors: the route, then root, then platform. If nobody has it, it throws `NullInjectorError`.

<details>
<summary>Deeper answer</summary>

There are two trees. The **element injector tree** follows the components in the DOM. The **environment injector tree** has the root injector and one child for each lazy route with `providers`. Angular searches the element tree first, then the environment tree. The first provider it finds wins. So a component can override a root service for its subtree. A common use is a different logger for one feature.

</details>

**Follow-ups:**
- What happens if a lazy route and root both provide the same service?
- What is the platform injector? (shared by all Angular apps on one page)

**Avoid saying:** "Angular has one global container like ASP.NET Core." Angular has a tree of injectors.

### Q4. What is the difference between `inject()` and constructor injection?

**Say this first:** Both give the same object from the same injector. `inject()` is a function you can call in a field initializer or a functional guard, interceptor or resolver. Constructor injection needs a class with a constructor.

<details>
<summary>Deeper answer</summary>

`inject()` works only in an **injection context**. That means a constructor, a field initializer, a provider factory, or a function that Angular calls, like a functional guard. Calling it in `ngOnInit` or a click handler throws an error. `inject()` makes inheritance easier, because child classes do not need to pass dependencies to `super()`. It also takes options like `{ optional: true }`, `{ self: true }` and `{ skipSelf: true }`. If you need DI later, keep a reference to the `Injector` and use `runInInjectionContext`.

</details>

**Follow-ups:**
- Why does `inject()` fail inside `ngOnInit`?
- How do you mark a dependency as optional? (`inject(X, { optional: true })` or `@Optional()`)

**Avoid saying:** "`inject()` creates a new instance each time." It asks the injector, which returns the shared one.

### Q5. What is an InjectionToken, and when do you need one?

**Say this first:** An InjectionToken is a key for things that are not classes. Strings, numbers, config objects and interfaces have no class at run time, so Angular cannot use them as tokens. You create `new InjectionToken<string>('API_BASE_URL')` and provide a value for it.

<details>
<summary>Deeper answer</summary>

TypeScript interfaces disappear after compile. So you cannot write `inject(AppConfig)` if `AppConfig` is an interface. The token gives you a real object to use as the key, and the generic type keeps it type-safe. A token can also carry its own default with `providedIn: 'root'` and a `factory`. Then you do not need to register it anywhere.

```typescript
export const PAGE_SIZE = new InjectionToken<number>('PAGE_SIZE', {
  providedIn: 'root',
  factory: () => 20, // default; a feature can override it in its providers
});
```

</details>

**Follow-ups:**
- Why not use a plain string as a token? (two libraries could use the same string)
- How do you provide different config for each environment?

**Avoid saying:** "Use an interface as the token." Interfaces do not exist at run time.

### Q6. Explain useClass, useValue, useFactory and useExisting.

**Say this first:** `useClass` creates an instance of a class. `useValue` gives a fixed value. `useFactory` runs a function to build the value. `useExisting` makes one token an alias for another, so both give the same object.

<details>
<summary>Deeper answer</summary>

- **useClass:** swap an implementation, like `{ provide: Logger, useClass: RemoteLogger }` in production.
- **useValue:** config objects and test fakes.
- **useFactory:** when the choice depends on run time, like the browser or a feature flag. Inside the factory, you can call `inject()`.
- **useExisting:** when old code asks for `OldLogger` but you want it to get the same `Logger` instance. `useClass` here would create a second instance.

</details>

**Follow-ups:**
- What does `multi: true` do? (several providers add values to one array for the same token)
- Where have you seen `multi: true`? (`HTTP_INTERCEPTORS` in older apps)

**Avoid saying:** "`useExisting` and `useClass` are the same." `useClass` makes a new object.

### Q7. Why did a lazy-loaded module get its own copy of a service?

**Say this first:** A lazy-loaded NgModule gets its own child injector. If the service is in that module's `providers`, the module makes a second instance. Use `providedIn: 'root'` for shared services, or the `forRoot` pattern.

<details>
<summary>Deeper answer</summary>

This was a common bug in module-based apps. A shared module put `AuthService` in its `providers` and was imported by the app and by a lazy module. The app got one `AuthService` and the lazy module got another. So the login state was different in each. The fix was `providedIn: 'root'`, or a `SharedModule.forRoot()` method that adds providers only once in AppModule. In standalone apps, route-level `providers` make a separate instance on purpose. So use them only for feature-scoped services.

</details>

**Follow-ups:**
- What is the difference between `forRoot` and `forChild`?
- What is a route-level provider good for?

**Avoid saying:** "Lazy loading always creates new services." Root services are still shared.

### Q8. What do `@Self`, `@SkipSelf`, `@Optional` and `@Host` do?

**Say this first:** They change where Angular looks. `@Self` looks only in the current element injector. `@SkipSelf` starts at the parent. `@Optional` returns `null` instead of throwing. `@Host` stops the search at the host component.

<details>
<summary>Deeper answer</summary>

With `inject()`, the same options are `{ self: true }`, `{ skipSelf: true }`, `{ optional: true }` and `{ host: true }`. A real use of `skipSelf`: a nested menu component asks for its parent menu, not itself. Reactive form directives also use these rules to find the parent form group.

</details>

**Follow-ups:**
- When would you use `@Optional`? (a library service that the app may not provide)

**Avoid saying:** "These are only for performance." They change which instance you get.

## Mistakes in real projects

1. **Putting a shared service in a component's `providers`.** Each component gets its own copy, so shared state is lost. Fix: `providedIn: 'root'`.
2. **Calling `inject()` inside `ngOnInit` or an event handler.** It throws "inject() must be called from an injection context". Fix: call it in a field initializer.
3. **Using an interface as a token.** It fails at run time. Fix: an `InjectionToken`.
4. **A service in a shared NgModule's `providers`.** Lazy modules get a second instance. Fix: `providedIn: 'root'` or `forRoot()`.
5. **Hard-coding the API URL inside services.** Each environment needs a code change. Fix: an `InjectionToken` with the value from the environment file or a config endpoint.

## Compare with

The same idea in the backend: [Dependency injection in ASP.NET Core](../05-aspnet-core/dependency-injection.md).

| | Angular DI | ASP.NET Core DI |
| --- | --- | --- |
| Structure | A tree of injectors | One container with scopes |
| One instance for the app | `providedIn: 'root'` | `AddSingleton` |
| One instance per part | component or route `providers` | `AddScoped`, one per HTTP request |
| New instance each time | not common; use a factory | `AddTransient` |
| Token for non-class values | `InjectionToken` | the options pattern or keyed services |

## Where I used this

- Which services in your app are in root, and which are on a component? Why?
- Did you ever get two instances of a service by mistake? How did you find it?
- How does your app get the .NET API base URL for dev, QA and production?
- Did you move constructor injection to `inject()`? What was easier after?

## Remember this

- Token = what you ask for. Provider = how to make it. Injector = where it is kept.
- Search order: own element, parent elements, route, root, platform, then `NullInjectorError`.
- `providedIn: 'root'` = one for the app, tree-shakable. Component `providers` = one per component instance.
- Use `InjectionToken` for strings, config and interfaces.
- `inject()` works only in an injection context, like a field initializer.
