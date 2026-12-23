# Cheat sheet: Angular

> Type: Guide · Checked on: 2026-12-22

## Data binding

| Syntax | Direction |
| --- | --- |
| `{{ value }}` | Class to view |
| `[prop]="value"` | Class to view |
| `(event)="save()"` | View to class |
| `[(ngModel)]="name"` | Both ways |

## Lifecycle order

`constructor`, `ngOnChanges`, `ngOnInit`, `ngDoCheck`, `ngAfterContentInit`, `ngAfterContentChecked`, `ngAfterViewInit`, `ngAfterViewChecked`, `ngOnDestroy`.

## Signals

```ts
count = signal(0);
double = computed(() => this.count() * 2);
add() { this.count.update(n => n + 1); }
```

- `signal` holds a value.
- `computed` derives a value and caches it.
- `effect` runs side work when signals change.

## Component communication

| Need | Use |
| --- | --- |
| Parent to child | `@Input()` or `input()` |
| Child to parent | `@Output()` or `output()` |
| Far apart | A shared service |

## Template control flow

```html
@if (user) { <p>{{ user.name }}</p> } @else { <p>Guest</p> }
@for (item of items; track item.id) { <li>{{ item.name }}</li> }
```

Older code uses `*ngIf` and `*ngFor`. `@defer` loads part of a page later.

## Change detection

- `OnPush` checks on a new input reference, an event in the component, the `async` pipe or a signal change.
- Change a copy of an array or object, not the original.
- From Angular 22, `OnPush` is the default. The old behaviour is called `Eager`.
- Zoneless apps do not use Zone.js to start change detection.

## Forms

| Template-driven | Reactive |
| --- | --- |
| Logic in the template | Logic in the class |
| Good for small forms | Good for complex forms and tests |

## Routing and HTTP

- Use `loadComponent` or `loadChildren` for lazy loading.
- Guards decide who can open a route. The server must still check access.
- Interceptors add tokens and handle errors in one place.
- `HttpClient` returns a cold observable. No subscriber means no request.

## Memory leaks

Use the `async` pipe or `takeUntilDestroyed()`. Clear timers in `ngOnDestroy`.

## Speed

Lazy load routes, use `OnPush`, add `track` in lists, and avoid method calls in templates.

## Standalone app

```ts
bootstrapApplication(AppComponent, {
  providers: [
    provideRouter(routes),
    provideHttpClient(withInterceptors([authInterceptor])),
  ],
});
```

## Functional guard and interceptor

```ts
export const authGuard: CanActivateFn = () =>
  inject(AuthService).isLoggedIn() || inject(Router).parseUrl('/login');

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = inject(AuthService).token();
  return next(req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }));
};
```

## Where to provide a service

| Place | Copies |
| --- | --- |
| `providedIn: 'root'` | One for the app, and tree shakable |
| Route `providers` | One for that lazy area |
| Component `providers` | One per component instance |

## Directives and pipes

| Kind | Example |
| --- | --- |
| Component | A directive with a template |
| Attribute directive | Change the look or behaviour of an element |
| Structural directive | Add or remove elements |
| Pure pipe | Runs only when the input reference changes |
| Impure pipe | Runs on every check, so use with care |

## Versions worth knowing

| Version | Change |
| --- | --- |
| 14 | Standalone components (preview), typed forms |
| 16 | Signals (preview), `takeUntilDestroyed` |
| 17 | New control flow, `@defer` |
| 18 | `@if`, `@for` and `@defer` stable |
| 19 | Standalone is the default |
| 20 | `effect`, `linkedSignal`, `toSignal` stable; zoneless stable in 20.2 |
| 21 | New apps are zoneless; Vitest for new projects |
| 22 | `OnPush` default; Signal Forms and `httpResource` stable |

Check the [version pages](../19-versions/angular-22.md) for the newest releases.

## Testing

- `TestBed` sets up the component and its fakes.
- Use `HttpTestingController` to fake HTTP calls.
- Call `detectChanges()` when the screen must update.
- Test what the user sees, not private methods.

## Traps

- Mutating an input array in an `OnPush` child shows nothing new.
- Subscribing inside a subscribe. Use a flattening operator.
- Calling a method in the template runs it on every check.
- A guard hides a page but does not secure the API.

## Ten-second answers

| Question | Answer |
| --- | --- |
| `ngOnInit` or constructor? | Constructor for DI, `ngOnInit` for setup that needs inputs. |
| `ViewChild` is ready when? | In `ngAfterViewInit`, or earlier if static. |
| What does `async` pipe do? | Subscribes, shows the value and unsubscribes. |
| `ng-content`? | Places the parent's markup inside the child. |
| `ng-template`? | Markup that renders only when asked. |
| `trackBy` or `track`? | Keeps DOM rows when the list data changes. |
| AOT? | Compiles templates at build time, so errors show early. |
| Lazy loading? | Downloads a route's code when the user first goes there. |
| `providedIn: 'root'`? | One shared instance, removed if unused. |
| `HttpClient` errors? | Handle with `catchError` or an interceptor. |

See [change detection](../07-angular/change-detection-zone-js-zoneless-onpush.md) and [signals](../07-angular/signals.md).
