# AngularJS 1.x: the digest cycle

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A developer adds a jQuery date picker to an AngularJS form. The user picks a date. The code sets `$scope.order.date`. But the screen does not change. Then the user clicks any other button, and the date suddenly appears.

Another page has a big table, and every key press feels slow. Both problems come from the same place: the **digest cycle**. Interviewers ask about it to check if you can debug old AngularJS apps.

## The idea in plain words

Think of a society security guard with a register. The register lists every flat and the last thing he noted about it. He does not get a call when something changes. Instead, he walks to every flat and compares what he sees with his register. If anything changed, he writes it down and tells that flat. Then he walks the full round again, because one change may cause another.

He stops when one full round finds no change. If he still finds changes after 10 rounds, he gives up and raises an alarm.

That is the digest cycle. **Dirty checking** means AngularJS compares each watched value with its last value to find changes. The **digest cycle** is the loop that runs these checks until nothing changes.

## How it works

1. **Watchers are created.** Every `{{ }}` binding, `ng-model`, `ng-repeat` and `$scope.$watch` creates a **watcher**. A watcher stores a function that reads a value, and the last value it saw.
2. **Something starts a digest.** Built-in tools like `ng-click`, `ng-model`, `$http`, `$timeout` and `$interval` call `$scope.$apply()` for you. `$apply` runs your code, then calls `$rootScope.$digest()`.
3. **Run queued work.** The digest first runs any functions queued with `$scope.$evalAsync`.
4. **Check every watcher.** It walks the whole scope tree. For each watcher, it reads the new value and compares it with the last one.
5. **Call listeners.** If a value changed, the watcher is "dirty". AngularJS calls its listener function and saves the new value.
6. **Loop again.** If any watcher was dirty, the whole check runs again. A listener may have changed another value.
7. **Stop or fail.** When a full loop finds nothing dirty, the digest ends and the browser paints the screen. After 10 dirty loops, AngularJS throws the error `10 $digest() iterations reached. Aborting!`.

```mermaid
flowchart TD
    E[ng-click, $http, $timeout] --> A["$apply(fn)"]
    A --> F[Run your code]
    F --> D["$rootScope.$digest()"]
    D --> Q[Run $evalAsync queue]
    Q --> W[Check every watcher in every scope]
    W --> C{Any value changed?}
    C -->|Yes, under 10 loops| Q
    C -->|No| P[Digest ends, screen updates]
    C -->|Yes, 10 loops reached| X[Error: infdig]
```

Code that runs **outside** AngularJS does not start a digest. Examples are `setTimeout`, `addEventListener`, jQuery events, native `Promise` callbacks and third-party library callbacks. That is why the date picker did not update the screen.

## Code you would write at work

**Telling AngularJS about a change from outside.** Wrap the change in `$apply`:

```javascript
angular.module('shop').directive('datePicker', function () {
  return {
    restrict: 'A',
    require: 'ngModel',
    link: function (scope, element, attrs, ngModel) {
      $(element).datepicker({
        onSelect: function (date) {
          scope.$apply(function () {        // jQuery runs outside AngularJS
            ngModel.$setViewValue(date);    // update the model inside a digest
          });
        }
      });
      scope.$on('$destroy', function () { $(element).datepicker('destroy'); });
    }
  };
});
```

**Use AngularJS services instead of browser timers.** They start the digest for you:

```javascript
// Bad: the screen does not update
setTimeout(function () { vm.status = 'Saved'; }, 1000);

// Good: $timeout calls $apply after the function runs
$timeout(function () { vm.status = 'Saved'; }, 1000);

// For work that changes nothing on screen, skip the digest
$timeout(sendAnalytics, 0, false);          // third argument: invokeApply = false
```

**A watcher, and how to remove it.** `$watch` returns a function that stops the watcher:

```javascript
var stop = $scope.$watch('vm.orderId', function (newId, oldId) {
  if (newId === oldId) { return; }          // first call: both are the same value
  vm.loadOrder(newId);
});
$scope.$on('$destroy', stop);               // controllers are destroyed, watchers must go too
```

**Fewer watchers with one-time binding** (AngularJS 1.3 and later):

```html
<!-- :: removes the watcher once the value is set -->
<h1>{{ ::vm.customer.name }}</h1>
<li ng-repeat="p in ::vm.products track by p.id">{{ ::p.title }}</li>
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.0 to 1.2 | Dirty checking with `$watch`, `$watchCollection`, `$apply` and `$digest`. Every binding is watched for the life of the page. | "Every binding was a watcher, checked on every digest." |
| AngularJS 1.3 | One-time binding `::` arrives. `$applyAsync` and `$watchGroup` arrive. `$compileProvider.debugInfoEnabled(false)` makes production faster. | "We used :: for static data to cut watchers." |
| AngularJS 1.5 to 1.8 | Components arrive with hooks such as `$onChanges` and `$doCheck`. The digest itself does not change. Support ended on 31 December 2021. | "The digest stayed the same to the end of AngularJS." |
| Angular 2 to 15 | No digest loop. zone.js tells Angular when async work ends. Angular checks the component tree once, top down. Dev mode runs a second check and throws `ExpressionChangedAfterItHasBeenCheckedError`. | "Angular checks once, top down, instead of looping until stable." |
| Angular 16 to 19 | Signals arrive. A signal change marks only the components that read it. | "Signals tell Angular what changed, so it does not guess." |
| Angular 20 and later | Zoneless change detection is stable from 20.2, and the default for new apps from 21. | "Modern Angular does not need dirty checking of the whole app." |

## Interview questions

### Q1. What is the digest cycle?

**Say this first:** The digest cycle is how AngularJS finds changes. It checks every watcher and compares the new value with the last one. If anything changed, it runs the listeners and checks again. It stops when nothing changes, or fails after 10 loops.

<details>
<summary>Deeper answer</summary>

Each binding in the template is a watcher. `$apply` starts the digest from `$rootScope`, so the whole app is checked. The loop repeats because one listener can change another watched value. The 10-loop limit is called the TTL (time to live). You can change it with `$rootScopeProvider.digestTtl(n)`, but needing to is a sign of a bug.

</details>

**Follow-ups:**
- What creates a watcher?
- Why does AngularJS loop more than once?

**Avoid saying:** "The digest runs on a timer every few milliseconds." It runs only when something calls `$apply` or `$digest`.

### Q2. What is the difference between $apply and $digest?

**Say this first:** `$apply(fn)` runs your function and then calls `$rootScope.$digest()`, so the whole app is checked. It also sends errors to `$exceptionHandler`. `$scope.$digest()` checks only that scope and its children. Use `$apply` when code outside AngularJS changes data.

<details>
<summary>Deeper answer</summary>

`$scope.$digest()` can be faster, because it checks fewer watchers. But a parent binding that depends on the change will not update. That makes bugs. So most code should use `$apply`. Use `$digest` only when you know the change affects nothing above that scope.

</details>

**Follow-ups:**
- What is `$applyAsync`?
- What happens to an error thrown inside `$apply`?

**Avoid saying:** "They are the same." One checks the whole app, the other checks one branch.

### Q3. Why does the screen not update when I change $scope inside setTimeout or a jQuery event?

**Say this first:** Because that code runs outside AngularJS, so no digest starts. The value changes, but no watcher checks it yet. The fix is to use `$timeout` instead of `setTimeout`, or wrap the change in `$scope.$apply()`.

<details>
<summary>Deeper answer</summary>

The same thing happens with native `Promise` callbacks, `fetch`, WebSocket messages and third-party library callbacks. AngularJS's own `$q` promises run their callbacks inside a digest, so they are safe. `$http` returns `$q` promises, so `$http(...).then(...)` updates the screen.

</details>

**Follow-ups:**
- Would `fetch(...).then(...)` update the screen? (no, it uses native promises)
- How does modern Angular solve this? (zone.js patches async APIs, or signals in zoneless apps)

**Avoid saying:** "Call `$apply` everywhere to be safe." Calling it during a digest throws an error.

### Q4. What does "$digest already in progress" mean, and how do you fix it?

**Say this first:** It means code called `$apply` or `$digest` while a digest was already running. The usual cause is a function that is called from both inside and outside AngularJS. The fix is `$timeout` or `$scope.$evalAsync`, which run the work safely in the current or next digest.

<details>
<summary>Deeper answer</summary>

The error code is `$rootScope:inprog`. Some old code checks `if (!$scope.$$phase) $scope.$apply()`. Avoid this. `$$phase` is private, and the check hides the real design problem.

`$evalAsync(fn)` queues `fn` to run in the current digest if one is running. If none is running, AngularJS starts one soon. `$timeout(fn)` always waits for the next turn of the browser and then starts a new digest.

</details>

**Follow-ups:**
- What is the difference between `$evalAsync` and `$timeout`?
- Why should you not use `$$phase`?

**Avoid saying:** "Wrap it in try/catch." The error shows a design bug. Hiding it leaves the screen out of sync.

### Q5. What causes the "10 $digest() iterations reached" error?

**Say this first:** A watcher keeps changing on every loop, so the digest never becomes stable. The usual cause is a listener that changes the value it watches. Another cause is a watch function that returns a new object each time. AngularJS gives up after 10 loops.

<details>
<summary>Deeper answer</summary>

Two common examples:

```javascript
// The listener changes the watched value, so it is dirty again
$scope.$watch('vm.count', function () { vm.count++; });

// A new object every call, compared by reference, is always "changed"
$scope.$watch(function () { return { total: vm.total }; }, onTotal);
```

The error code is `$rootScope:infdig`. The message lists the last watchers that fired, which helps you find the bad one. Fix the watch so it returns a stable value, or stop the listener from writing to what it watches.

</details>

**Follow-ups:**
- Can a filter in `ng-repeat` cause this? (yes, if it returns new objects on every call, because `ng-repeat` then sees new items each loop)
- How do you raise the limit? (`digestTtl`, but fix the cause instead)

**Avoid saying:** "Raise the TTL to 50." That hides an infinite loop.

### Q6. What is the difference between $watch, deep $watch and $watchCollection?

**Say this first:** A normal `$watch` compares by reference, so it notices only a new object. A deep watch, with `true` as the third argument, compares every nested property. `$watchCollection` watches one level: items added, removed or replaced in an array or object.

<details>
<summary>Deeper answer</summary>

| Kind | Notices | Cost |
| --- | --- | --- |
| `$watch(exp, fn)` | A new reference or a new primitive value | Low |
| `$watchCollection(exp, fn)` | Items added, removed or replaced, one level deep | Medium |
| `$watch(exp, fn, true)` | Any nested change | High. It compares the whole object every digest, and copies it on each change. |

`ng-repeat` uses `$watchCollection`. Use deep watch only for small objects.

</details>

**Follow-ups:**
- What is `$watchGroup`?
- Why is a deep watch on a 5,000-row array slow?

**Avoid saying:** "Always use deep watch to be safe." It compares the full object on every loop.

### Q7. How do you make a slow AngularJS page faster?

**Say this first:** I cut the number of watchers and the work in each one. I use one-time binding `::` for static data, `track by` in `ng-repeat`, and `ng-if` instead of `ng-show` for big hidden parts. I also avoid deep watches and keep watch functions fast.

<details>
<summary>Deeper answer</summary>

More steps that help:

- Page or virtualise long lists instead of showing 5,000 rows.
- Turn off debug data in production: `$compileProvider.debugInfoEnabled(false)`.
- Use `$httpProvider.useApplyAsync(true)`, so HTTP responses that arrive close together share one digest.
- Pass `false` as the third argument of `$timeout` when the screen does not change.
- Do not call functions with heavy work from the template. They run on every digest.

A common rule of thumb is to stay under about 2,000 watchers on one page. It is a guide, not a hard limit.

</details>

**Follow-ups:**
- How would you count watchers on a page?
- What does `track by` change?

**Avoid saying:** "AngularJS is slow, so nothing can be done." Most slow pages have too many watchers, which you can fix.

### Q8. How is change detection in modern Angular different from the digest cycle?

**Say this first:** AngularJS loops over all watchers until nothing changes. Angular checks the component tree once, from top to bottom. Data flows one way, from parent to child. With signals and zoneless, Angular checks only the parts that changed.

<details>
<summary>Deeper answer</summary>

Because Angular does one pass, a child must not change a parent's value during the check. In dev mode, Angular runs a second check to catch this. It throws `ExpressionChangedAfterItHasBeenCheckedError`. zone.js replaced the need for `$apply`, because it patches `setTimeout`, events and promises. Zoneless apps go further: signals, template events and the `async` pipe tell Angular when to check.

See [Change detection: zone.js, zoneless, Default (Eager) and OnPush](change-detection-zone-js-zoneless-onpush.md).

</details>

**Follow-ups:**
- What does zone.js do?
- What is OnPush?

**Avoid saying:** "Angular still uses a digest cycle." It has no digest loop.

## Mistakes in real projects

1. **`setTimeout` or jQuery events without `$apply`.** The screen updates late, on the next click. Fix: use `$timeout`, or wrap the change in `scope.$apply`.
2. **The `$$phase` check.** It hides "digest already in progress" and leaves the screen out of sync. Fix: use `$timeout` or `$evalAsync`.
3. **Deep watches on big objects.** Every digest compares the whole object, and copies it after each change. Fix: watch one field, or use `$watchCollection`.
4. **Heavy functions in the template.** `{{ vm.calculateTotal() }}` runs on every digest loop. Fix: calculate once when data changes and store the result.
5. **Watchers that never go away.** A watch on `$rootScope` from a controller keeps running after the view closes. Fix: call the remove function on `$destroy`.

## Compare with

| | AngularJS digest | Angular with zone.js | Angular zoneless with signals |
| --- | --- | --- | --- |
| How changes are found | Dirty check every watcher | Check the component tree | Signals mark what changed |
| What starts a check | `$apply`, called by built-in directives and services | zone.js, after any async task | Signals, template events, `async` pipe |
| Passes | Loops until stable, up to 10 | One pass, plus one more in dev mode | One pass over marked views |
| Code outside the framework | Needs `$apply` | Works, zone.js patches it | Set a signal, or call `markForCheck` |

## Where I used this

- Did you ever fix a screen that updated only after the next click? What was the cause?
- Did you wrap a jQuery plugin and need `$apply`?
- Did you speed up a slow page by cutting watchers? Which tricks did you use?
- Did you see the `infdig` or `inprog` error? How did you trace it?

## Remember this

- The digest checks every watcher, loops until nothing changes, and fails after 10 loops.
- `$apply` checks the whole app. `$digest` checks one scope and its children.
- Code outside AngularJS needs `$apply`. Prefer `$timeout`, `$interval` and `$http`.
- Fewer watchers means a faster page: `::`, `track by`, `ng-if`, no deep watches.
- Angular has no digest loop. It checks once, top down, and signals narrow it further.
