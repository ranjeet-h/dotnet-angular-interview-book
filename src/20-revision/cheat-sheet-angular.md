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

See [change detection](../07-angular/change-detection-zone-js-zoneless-onpush.md) and [signals](../07-angular/signals.md).
