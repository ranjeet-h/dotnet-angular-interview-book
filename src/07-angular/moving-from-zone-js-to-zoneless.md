# Moving from zone.js to zoneless

> Type: A · Level: Senior · Asked in: frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Your Angular app runs change detection hundreds of times a minute. Every mouse move on a chart, every timer and every HTTP response starts a full check. Stack traces in the console are full of zone.js frames, so bugs are hard to read. The team wants a faster app and cleaner errors.

Angular now supports **zoneless** apps, and new apps are zoneless by default from Angular 21. Older apps still run on zone.js. Interviewers ask how you would move one across, and what would break.

## The idea in plain words

Think of a society security guard. With zone.js, the guard hears every doorbell, every phone and every delivery in the building. After each sound, he walks the whole building to check what changed. That works, but he walks a lot.

With zoneless, the guard stops listening for every sound. Each flat presses a buzzer only when something really changes. The guard then checks only when a buzzer goes off.

- The guard's walk is **change detection**, which means Angular comparing data with the screen and updating it.
- Listening to every sound is **zone.js**, a library that wraps browser async APIs to know when any async work ends.
- The buzzers are **signals**, template events, the `async` pipe and `markForCheck()`.

**Zoneless** means an Angular app without zone.js. Angular starts a check only when your code tells it that something changed.

## How it works

1. **Update Angular.** Zoneless is stable from Angular 20.2. Angular 18 and 19 had it as experimental, under another provider name.
2. **Make the code OnPush-ready.** **OnPush** is a strategy where Angular checks a component only when it is told to. Code that works with OnPush usually works zoneless. Turn on OnPush while you still have zone.js, and fix what stops updating.
3. **Find code that depends on zone.js.** Look for plain fields changed in `subscribe`, `setTimeout`, promises or third-party callbacks. Look for `NgZone.onStable`, `onMicrotaskEmpty` and `isStable`. Look for tests that use `fakeAsync` and `tick`.
4. **Move state to signals.** Use `signal`, `computed` and `toSignal`, or the `async` pipe. Where you must keep a plain field, call `markForCheck()` after you change it.
5. **Turn on zoneless.** Add `provideZonelessChangeDetection()` to the app providers. Remove `zone.js` from `polyfills` in `angular.json`, for both build and test.
6. **Fix and run the tests.** Add the zoneless provider in `TestBed` and wait with `await fixture.whenStable()`.
7. **Test the real app.** Click through every screen in a test environment. A missed update shows as a screen that stays stale until the next click.

In a zoneless app, these things start a check:

- A signal that a template reads gets a new value.
- A template or host event listener runs, like `(click)`.
- `markForCheck()` is called. The `async` pipe calls it for you.
- `ComponentRef.setInput()` sets an input.
- A view that was marked dirty is attached.

```mermaid
flowchart TD
    Z[zone.js app] --> O[Step 1: turn on OnPush everywhere]
    O --> F[Step 2: fix stale screens with signals or markForCheck]
    F --> N[Step 3: replace NgZone.onStable and fakeAsync]
    N --> P[Step 4: provideZonelessChangeDetection]
    P --> R[Step 5: remove zone.js from polyfills]
    R --> T[Step 6: test every screen]
```

## Code you would write at work

**Before: a plain field set inside `subscribe`.** zone.js starts a check after the HTTP call, so this used to work:

```typescript
export class StatusComponent {
  status = 'Loading';
  constructor(api: StatusApi) {
    api.get().subscribe(s => this.status = s.text); // zoneless: the screen stays "Loading"
  }
}
```

**After: a signal.** The template reads `status()`, so a new value starts a check:

```typescript
export class StatusComponent {
  private api = inject(StatusApi);
  status = toSignal(this.api.get().pipe(map(s => s.text)), { initialValue: 'Loading' });
}
```

**Timers and third-party callbacks.** Write to a signal instead of a plain field:

```typescript
saved = signal(false);

onSave() {
  this.api.save(this.form.value).subscribe(() => {
    this.saved.set(true);
    setTimeout(() => this.saved.set(false), 3000);  // signal write tells Angular to check
  });
}
```

**Replacing `NgZone.onStable`.** It never fires without zone.js:

```typescript
// Before (zone.js only)
this.zone.onStable.pipe(first()).subscribe(() => this.scrollToBottom());

// After: run once after the next render (call it in the constructor)
afterNextRender(() => this.scrollToBottom());
```

**Turning it on** (Angular 20 and later):

```typescript
// app.config.ts
export const appConfig: ApplicationConfig = {
  providers: [
    provideZonelessChangeDetection(),   // Angular 18 and 19: provideExperimentalZonelessChangeDetection()
    provideRouter(routes),
    provideHttpClient(),
  ],
};
// angular.json: remove "zone.js" from build polyfills and "zone.js/testing" from test polyfills.
// Then remove the zone.js package from package.json.
```

**A zoneless test:**

```typescript
TestBed.configureTestingModule({ providers: [provideZonelessChangeDetection()] });
const fixture = TestBed.createComponent(StatusComponent);
await fixture.whenStable();   // wait for Angular to finish its scheduled check
expect(fixture.nativeElement.textContent).toContain('Online');
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.x | No zone.js. Code outside AngularJS must call `$scope.$apply()`. | "AngularJS needed $apply. zone.js removed that need." |
| Angular 2 to 17 | zone.js is required by default. `{ ngZone: 'noop' }` in `bootstrapModule` removes it, but then nothing schedules checks for you. | "Without zone.js, we had to call detectChanges by hand." |
| Angular 18 to 19 | Zoneless is experimental with `provideExperimentalZonelessChangeDetection()`. Signals, events and the `async` pipe schedule checks. | "We tried zoneless in a preview branch." |
| Angular 20 | The provider is renamed `provideZonelessChangeDetection()`. Zoneless is stable from 20.2. | "Zoneless is production-ready from 20.2." |
| Angular 21 and later | New apps are zoneless by default. Apps that keep zone.js use `provideZoneChangeDetection()`. After `ng update`, check that this provider is there if you still use zone.js. | "New apps have no zone.js. Old apps choose when to move." |

## Interview questions

### Q1. What is zoneless Angular, and why would you move to it?

**Say this first:** Zoneless means Angular runs without zone.js. Angular starts change detection only when signals, template events, the `async` pipe or `markForCheck` say something changed. You get fewer checks, a smaller bundle, cleaner stack traces, and native `async`/`await`.

<details>
<summary>Deeper answer</summary>

zone.js patches browser APIs like `setTimeout`, promises, XHR and events. After any of them, Angular checks the app, even when nothing on screen changed. A mouse-move handler on a chart could start a check on every move.

zone.js also cannot patch native `async`/`await`. So the Angular CLI turns that syntax into older code when zone.js is used. Zoneless apps can keep native `async`/`await`.

</details>

**Follow-ups:**
- What does zone.js patch?
- Does zoneless mean there is no change detection?

**Avoid saying:** "Zoneless removes change detection." It still runs. Only the trigger changes.

### Q2. How would you move an existing app to zoneless?

**Say this first:** First I make the app OnPush-ready while zone.js is still there. I move state to signals or the `async` pipe, and replace `NgZone.onStable` with `afterNextRender`. Then I add `provideZonelessChangeDetection()`, remove zone.js from the polyfills, fix the tests, and test every screen.

<details>
<summary>Deeper answer</summary>

I would plan it in phases:

1. **Audit.** Search for `NgZone`, `onStable`, `onMicrotaskEmpty`, `fakeAsync` and `setTimeout`.
2. **OnPush first.** Turn on OnPush screen by screen. Each stale screen found now is one less surprise later.
3. **Signals.** Replace plain fields that change in async code.
4. **Libraries.** Check that your UI libraries support zoneless in your version.
5. **Switch.** Turn on zoneless in a branch and run the full test suite and manual tests.
6. **Release.** Release behind a normal deployment, and watch error logs and user reports.

On Azure DevOps, I would run the zoneless branch through the same pipeline and deploy it to a staging slot in Azure App Service first.

</details>

**Follow-ups:**
- Why do OnPush first?
- How would you find screens that do not update?

**Avoid saying:** "Remove zone.js from polyfills and ship it." Many screens will stop updating.

### Q3. What code breaks when you remove zone.js?

**Say this first:** Code that changes a plain field in async code and expects the screen to update. Examples are `subscribe` callbacks, `setTimeout`, promises and third-party library callbacks. Code that waits for `NgZone.onStable` also breaks, and so do `fakeAsync` tests.

<details>
<summary>Deeper answer</summary>

| Breaks | Fix |
| --- | --- |
| `this.x = value` inside `subscribe` | `toSignal`, the `async` pipe, or a signal `set` |
| `this.x = value` inside `setTimeout` | Write to a signal, or call `markForCheck()` |
| Third-party callback changes a field | Write to a signal |
| `NgZone.onStable` or `onMicrotaskEmpty` | `afterNextRender`, or `afterEveryRender` (named `afterRender` before Angular 20) |
| `fakeAsync` and `tick` in tests | `await fixture.whenStable()`, or the test runner's fake timers |

`detectChanges()` still works, because it checks the view at once. But calling it everywhere is a sign that state should be signals.

</details>

**Follow-ups:**
- Does the `async` pipe still work? (yes, it calls `markForCheck`)
- Does `(click)` still update the screen? (yes, template events schedule a check)

**Avoid saying:** "Everything breaks." Code that uses signals, the `async` pipe and template events keeps working.

### Q4. What happens to NgZone.run and runOutsideAngular in a zoneless app?

**Say this first:** You can still inject `NgZone`, but it does nothing. `run` and `runOutsideAngular` just call your function. `onStable` and `onMicrotaskEmpty` never emit. So code that waits for them will wait forever.

<details>
<summary>Deeper answer</summary>

In a zone app, `runOutsideAngular` was a performance trick. It kept busy events like scroll or mouse move from starting checks. In a zoneless app, those events do not start checks anyway, unless they are template listeners or write to a signal. So you can remove most `runOutsideAngular` calls after the move. They do no harm, but they add noise.

</details>

**Follow-ups:**
- What replaces `onStable`? (`afterNextRender` or `afterEveryRender`)
- Why did people use `runOutsideAngular` before?

**Avoid saying:** "`NgZone` throws an error in zoneless apps." It is still there, with no effect.

### Q5. Do you need OnPush to go zoneless?

**Say this first:** No, it is not required. Default (Eager) components still work in a zoneless app. But code that is OnPush-ready is the best sign that it will work zoneless. So I use OnPush as a test step and a performance gain.

<details>
<summary>Deeper answer</summary>

OnPush and zoneless answer different questions. OnPush decides **which** components Angular checks. Zoneless decides **when** a check starts. Both depend on the same habit: Angular must be told about changes through signals, inputs, events or `markForCheck`. Most modern apps use both.

</details>

**Follow-ups:**
- What does OnPush check?
- What is the Eager strategy?

**Avoid saying:** "Zoneless and OnPush are the same thing." One is about when, the other is about which.

### Q6. How do unit tests change?

**Say this first:** Tests add `provideZonelessChangeDetection()` in `TestBed`, and remove `zone.js/testing` from the test polyfills. Instead of `fakeAsync` and `tick`, tests wait with `await fixture.whenStable()`. `fakeAsync` needs zone.js, so it stops working.

<details>
<summary>Deeper answer</summary>

Many tests call `fixture.detectChanges()` after changing data. That still works, but it can hide bugs. The app needs a signal or `markForCheck`, and the test forces a check anyway. Prefer `await fixture.whenStable()`. It lets Angular schedule the check the way the real app does. Then a missing signal shows up as a failed test.

For timers, use the fake timers of your test runner, such as Jasmine's clock or Vitest's fake timers.

</details>

**Follow-ups:**
- Why can `detectChanges()` hide a zoneless bug?
- How do you test code that uses `setTimeout`?

**Avoid saying:** "Keep `fakeAsync`, it works the same." It depends on zone.js.

### Q7. What changes for server-side rendering?

**Say this first:** The server waits until the app is stable before it sends the HTML. zone.js used to tell Angular when all async work had ended. Without it, Angular tracks its own pending work, like HTTP calls. For other async work, you tell Angular with the `PendingTasks` service.

<details>
<summary>Deeper answer</summary>

If the server sends HTML too early, the page has empty parts. If it never sees the app as stable, the request hangs. `HttpClient` and the router already register their work. Your own async work may not use `HttpClient`, like a custom data load. Add a pending task for it, and remove the task when the work ends. Check the docs for your version for the exact `PendingTasks` methods.

</details>

**Follow-ups:**
- What does "stable" mean for SSR?
- What is hydration?

**Avoid saying:** "SSR does not care about zone.js." Its "stable" signal came from zone.js.

## Mistakes in real projects

1. **Removing zone.js before fixing the code.** Screens freeze on "Loading". Fix: make components OnPush-ready and move state to signals first.
2. **`detectChanges()` everywhere.** It hides the missing signals and runs extra checks. Fix: use signals or the `async` pipe, and call `markForCheck()` only where you must.
3. **Forgetting the test polyfills.** Tests still load `zone.js/testing`, so they pass while the app fails. Fix: remove zone.js from both build and test polyfills.
4. **Waiting for `NgZone.onStable`.** Scroll and focus code never runs. Fix: use `afterNextRender`.
5. **Assuming every library is ready.** An old chart or grid library updates fields in its own callbacks. Fix: check the library's zoneless support, or wrap its callbacks to write to a signal.

## Compare with

| | zone.js app | Zoneless app |
| --- | --- | --- |
| What starts a check | Any async task ends: events, timers, promises, XHR | Signals, template events, `async` pipe, `markForCheck` |
| Plain field change in `setTimeout` | Screen updates | Screen does not update |
| `NgZone.onStable` | Emits | Never emits |
| Bundle | Includes zone.js | No zone.js |
| Native `async`/`await` | Changed to older code by the CLI | Kept as is |
| Tests | `fakeAsync` and `tick` work | `await fixture.whenStable()` |

See also [Change detection: zone.js, zoneless, Default (Eager) and OnPush](change-detection-zone-js-zoneless-onpush.md).

## Where I used this

- Does your app still load zone.js? Which version of Angular is it on?
- Did you find screens that stopped updating when you turned on OnPush? What was the cause?
- Did you use `runOutsideAngular` for a chart, map or scroll handler?
- If you moved to zoneless, what broke first, and how did you find it?

## Remember this

- Zoneless: Angular checks only when signals, events, the `async` pipe or `markForCheck` say so.
- OnPush-ready code is zoneless-ready. Do OnPush first.
- Replace plain field writes in async code with signals, and `onStable` with `afterNextRender`.
- `provideZonelessChangeDetection()`, then remove zone.js from build and test polyfills.
- Stable from Angular 20.2. Default for new apps from Angular 21.
