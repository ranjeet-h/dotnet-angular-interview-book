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

## Errors and retries

```ts
this.api.getClaims().pipe(
  retry({ count: 2, delay: 1000 }),   // RxJS 7: only safe for reads
  catchError(() => of([] as Claim[])),
  finalize(() => this.loading = false)
).subscribe(claims => this.claims = claims);
```

- Put `catchError` after `retry`.
- `catchError` must return an observable, or throw with `throwError(() => err)`.
- `finalize` runs on success, error and unsubscribe.

## Filtering and timing

| Operator | Does |
| --- | --- |
| `debounceTime` | Waits for a quiet gap |
| `throttleTime` | Lets one through per window |
| `distinctUntilChanged` | Drops repeats in a row |
| `takeUntilDestroyed` | Ends with the component or service |
| `first` | One value, errors if the stream ends empty |
| `take(1)` | One value, no error if none |

## State helpers

```ts
const total$ = clicks$.pipe(scan(sum => sum + 1, 0), startWith(0));
```

`scan` is like `reduce`, but it emits after every value. `startWith` gives a first value.

## Signals bridge

| Function | Turns |
| --- | --- |
| `toSignal` | Observable into a signal, and unsubscribes for you |
| `toObservable` | Signal into an observable |

## Traps

- `forkJoin` never emits if one source never completes.
- `combineLatest` waits for every source to emit once.
- `shareReplay` without `refCount` can keep a source alive for good.
- A `Subject` has no memory. Late subscribers miss earlier values.
- Every `subscribe` to a cold HTTP call sends a new request.

## Ten-second answers

| Question | Answer |
| --- | --- |
| Observable or promise? | Observable can give many values and be cancelled. |
| Hot or cold? | Cold starts per subscriber. Hot shares a running source. |
| How to cancel a request? | Unsubscribe, or use `switchMap`. |
| What is `pipe`? | It chains operators without changing the source. |
| `of` or `from`? | `of` emits its arguments. `from` emits items of a list or promise. |
| `tap` use? | Logging and side work only. |
| `BehaviorSubject` needs? | A starting value. |
| `share`? | One source subscription for several subscribers. |
| Error then more values? | No. The stream has ended. |
| `interval` leak? | It runs until you unsubscribe. |
