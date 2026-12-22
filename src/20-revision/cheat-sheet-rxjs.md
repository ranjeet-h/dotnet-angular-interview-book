# Cheat sheet: RxJS

> Type: Guide · Checked on: 2026-12-22

## The four flattening operators

| Operator | New value arrives while busy | Use for |
| --- | --- | --- |
| `switchMap` | Cancels the old one | Search box |
| `mergeMap` | Runs both together | Independent saves |
| `concatMap` | Waits in a queue | Ordered writes |
| `exhaustMap` | Ignores the new one | Login button |

See [flattening operators](../07-angular/rxjs-flattening-operators.md).

## Search box pattern

```ts
this.term.valueChanges.pipe(
  debounceTime(300),
  distinctUntilChanged(),
  switchMap(q => this.api.search(q).pipe(
    catchError(() => of([]))   // inner, so the outer stream lives on
  ))
);
```

## Subjects

| Type | A new subscriber gets |
| --- | --- |
| `Subject` | Only later values |
| `BehaviorSubject` | The current value, then later ones |
| `ReplaySubject` | A set number of past values |
| `AsyncSubject` | The last value, only after completion |

## Combining streams

| Function | Emits |
| --- | --- |
| `forkJoin` | Once, when all complete |
| `combineLatest` | On any change, after all have emitted once |
| `withLatestFrom` | On the source only, with the other's latest value |
| `zip` | Pairs values by position |
| `merge` | Every value from all, as it arrives |
| `concat` | One stream after another |

## Other points

- `map` changes a value. `tap` does side work and changes nothing.
- `filter` drops values. `take(1)` completes after one value.
- `shareReplay({ bufferSize: 1, refCount: true })` shares one result safely.
- `retry` subscribes again after an error.
- An error ends the stream unless you catch it.
- Use `firstValueFrom` instead of the old `toPromise`.
- Cold observables start on subscribe. Hot ones run without you.
