# AngularJS 1.x: $scope, controllers, directives

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

Many Indian companies still run big AngularJS apps. They are often inside classic ASP.NET MVC 5 or WebForms projects. The code works, so nobody rewrote it. Now someone must fix bugs in it, or move it to modern Angular.

So interviewers for .NET full stack roles still ask about AngularJS. They want to know if you can read old code safely. They also want to see if you understand why modern Angular works differently.

## The idea in plain words

Think of a housing society.

- The **module** is the society. It has a name and a list of what belongs to it.
- The **controller** is the secretary of one building. It sets up data and actions for that building.
- **`$scope`** is the notice board of that building. The secretary pins values on it. The residents (the HTML view) read it.
- **`$rootScope`** is the main notice board at the society gate. Every building can see it.
- A **directive** is a rule painted on a door, like "deliveries here". When AngularJS sees it in the HTML, it adds that behaviour.

AngularJS (version 1.x) is the first Angular framework, written in JavaScript. **`$scope`** is the object that joins a controller to its view. A **directive** is a marker in the HTML that tells AngularJS to attach behaviour or a template there.

## How it works

1. **Bootstrap.** The browser loads the page. `ng-app="shop"` tells AngularJS which module to start. AngularJS then compiles the HTML.
2. **Compile.** AngularJS walks the DOM and finds directives. A directive can be an element (`<order-list>`), an attribute (`ng-click`), a class or a comment.
3. **Create scopes.** `$rootScope` is created first. `ng-controller`, `ng-repeat`, `ng-if` and `ng-include` create **child scopes**. A child scope inherits from its parent through the JavaScript prototype chain.
4. **Run controllers.** Each controller gets its scope by **dependency injection (DI)**. DI means AngularJS passes in the objects the function asks for, like `$scope` or `$http`.
5. **Link.** AngularJS connects each directive to its scope. It also adds a **watcher** for each binding, like `{{ total }}`. A watcher is a small function that checks if a value changed.
6. **Keep in sync.** After an event, AngularJS checks the watchers and updates the screen. This loop is the **digest cycle**. It has its own page: [AngularJS 1.x: the digest cycle](angularjs-1-x-the-digest-cycle.md).

```mermaid
flowchart TD
    R[$rootScope] --> C1[OrderCtrl scope]
    R --> C2[CartCtrl scope]
    C1 --> I1[ng-repeat item scope 1]
    C1 --> I2[ng-repeat item scope 2]
    C1 --> D[Isolate scope of order-card directive]
```

The isolate scope does not inherit from its parent. It sees only what you pass in through its bindings.

## Code you would write at work

**A module, a service and a controller.** This uses the `controllerAs` style (AngularJS 1.2 and later):

```javascript
angular.module('shop', [])                       // with [] = create the module
  .factory('orderApi', ['$http', function ($http) {
    return {
      getAll: function () { return $http.get('/api/orders'); }
    };
  }])
  .controller('OrderCtrl', ['orderApi', function (orderApi) {
    var vm = this;                               // bind to the controller, not $scope
    vm.orders = [];
    orderApi.getAll().then(function (res) { vm.orders = res.data; });
  }]);
// Later files use angular.module('shop') with no [] to get the same module.
```

```html
<div ng-controller="OrderCtrl as vm">
  <order-card ng-repeat="o in vm.orders track by o.id"
              order="o" on-cancel="vm.cancel(o)"></order-card>
</div>
```

**A component** (AngularJS 1.5 and later). This is the style that is easiest to move to modern Angular:

```javascript
angular.module('shop').component('orderCard', {
  bindings: {
    order: '<',       // one-way input
    onCancel: '&'     // callback to the parent
  },
  template: '<span>{{ $ctrl.order.number }}</span>' +
            '<button ng-click="$ctrl.onCancel()">Cancel</button>',
  controller: function () {
    this.$onInit = function () {
      // bindings are ready here (1.6+ does not set them before the constructor)
    };
  }
});
```

**A classic directive with a link function.** Use this to touch the DOM, for example to wrap a jQuery plugin:

```javascript
angular.module('shop').directive('autoFocus', ['$timeout', function ($timeout) {
  return {
    restrict: 'A',                        // use as an attribute
    link: function (scope, element) {
      $timeout(function () { element[0].focus(); }); // wait until the DOM is ready
    }
  };
}]);
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| AngularJS 1.0 to 1.1 | Controllers put everything on `$scope`. Directives use `link` and `compile`. | "Old code puts all data on $scope." |
| AngularJS 1.2 | `controller as` syntax arrives. `ngAnimate` arrives, and `ngRoute` moves to its own file. | "With controllerAs we wrote vm.name, not $scope.name." |
| AngularJS 1.3 | One-time binding `::` arrives. `bindToController` arrives. IE8 is no longer supported. Directives default to `restrict: 'EA'`. | "One-time binding cut the number of watchers." |
| AngularJS 1.5 | `.component()`, one-way binding `<`, and lifecycle hooks such as `$onInit`, `$onChanges` and `$onDestroy` arrive. | "From 1.5 we wrote components, which map well to Angular." |
| AngularJS 1.6 | Bindings are no longer set before the controller constructor runs. Read them in `$onInit`. `$http` `.success()` and `.error()` are removed; use `.then()`. | "After 1.6 we moved binding code into $onInit." |
| AngularJS 1.7 and 1.8 | Last releases. Official support ended on 31 December 2021. | "AngularJS is end of life, so we plan to move off it." |
| Angular 2 and later | No `$scope`. Components are classes with inputs and outputs. Directives are classes with `@Directive`. | "Angular replaced scope with component classes and typed DI." |

## Interview questions

### Q1. What is $scope, and how is it different from $rootScope?

**Say this first:** `$scope` is the object that joins a controller to its view. The view reads values from it, and the controller writes to it. `$rootScope` is the top parent of all scopes. There is one per app, and every scope inherits from it, except isolate scopes.

<details>
<summary>Deeper answer</summary>

Scopes form a tree that follows the DOM. `ng-controller`, `ng-repeat`, `ng-if`, `ng-include` and `ng-switch` create child scopes. A child scope inherits from its parent through the prototype chain. So a child can read a parent value. But if a child writes a plain value, it creates a new property on itself.

Putting data on `$rootScope` works like a global variable. Avoid it. Use a service to share data.

</details>

**Follow-ups:**
- Which directives create a new scope?
- How do you share data between two controllers? (a service)

**Avoid saying:** "`$rootScope` is a good place for shared data." It turns into global state that is hard to debug.

### Q2. What is the "dot rule", and why does ng-model inside ng-if not update the parent?

**Say this first:** `ng-if` creates a child scope. If you write `ng-model="name"`, typing creates a new `name` on the child scope. The parent's `name` stays the same. The fix is to always bind to an object property, like `vm.name`, so there is a dot.

<details>
<summary>Deeper answer</summary>

```html
<div ng-controller="ProfileCtrl">
  <div ng-if="editing">
    <input ng-model="name">       <!-- writes to the child scope only -->
    <input ng-model="form.name">  <!-- reads form from parent, then sets its property -->
  </div>
</div>
```

With `form.name`, AngularJS first reads `form`. It finds `form` on the parent through the prototype chain. Then it sets `name` on that same object. So the parent sees the change. The `controllerAs` style gives you the dot for free: `vm.name`.

</details>

**Follow-ups:**
- Does `ng-show` create a child scope? (no)
- What is prototypal inheritance in JavaScript?

**Avoid saying:** "It is an AngularJS bug." It is how JavaScript prototypes work.

### Q3. What is the difference between service, factory and provider?

**Say this first:** All three create a singleton that you can inject. A factory is a function that returns an object. A service is a constructor function that AngularJS calls with `new`. A provider is the most flexible one: you can configure it in a `config` block before the app runs.

<details>
<summary>Deeper answer</summary>

```javascript
app.factory('a', function () { return { hello: function () {} }; }); // returns an object
app.service('b', function () { this.hello = function () {}; });      // called with new
app.provider('c', function () {
  var baseUrl = '/api';
  this.setBaseUrl = function (u) { baseUrl = u; };  // usable in app.config
  this.$get = function () { return { url: baseUrl }; };
});
```

There are also `value`, for a simple injectable value, and `constant`. A constant can be injected into `config` blocks, but a value cannot. Under the hood, factory and service are both built on provider.

</details>

**Follow-ups:**
- Are services singletons? (yes, one per injector)
- What runs first, `config` or `run`? (config)

**Avoid saying:** "A service creates a new object for each controller." Every one of them is a singleton.

### Q4. What scope options can a directive have, and what do @, =, < and & mean?

**Say this first:** `scope: false` shares the parent scope. `scope: true` makes a new child scope that inherits from the parent. `scope: {}` makes an **isolate scope** that sees only what you pass in. The binding symbols say how each value is passed.

<details>
<summary>Deeper answer</summary>

| Symbol | Meaning | Example in HTML |
| --- | --- | --- |
| `@` | A string. Interpolation is allowed. | `title="Order {{ vm.id }}"` |
| `=` | Two-way binding. Changes go both ways. | `order="vm.order"` |
| `<` | One-way binding, parent to child (1.5+). | `order="vm.order"` |
| `&` | An expression, used as a callback. | `on-save="vm.save(order)"` |

To call an `&` binding with a value, pass an object of named values: `$ctrl.onSave({ order: o })`. The name `order` must match the name in the HTML expression.

Prefer `<` and `&` over `=`. Two-way binding adds extra watchers and hides who changed the data.

</details>

**Follow-ups:**
- With `<`, if the child changes a property of the object, does the parent see it? (yes, it is the same object reference)
- Why is `=` slower?

**Avoid saying:** "`<` makes a copy of the object." It passes the same reference. Only reassigning the whole value is one-way.

### Q5. What is the difference between compile, link and controller in a directive?

**Say this first:** `compile` runs once per template, before any scope exists. It can change the template. `link` runs once per instance, with the scope, and is where you touch the DOM and add listeners. The `controller` runs before `link` and exposes an API that other directives can use through `require`.

<details>
<summary>Deeper answer</summary>

The order for one element is: compile, then controller, then pre-link, then post-link. A plain `link` function is a post-link function. Post-link runs after the child elements are linked, so the child DOM is ready.

Use `compile` rarely, for example in `ng-repeat`-like directives that clone the template. Use `link` for jQuery plugins and DOM events. Remove those listeners on `scope.$on('$destroy', ...)` to avoid leaks.

</details>

**Follow-ups:**
- What does `require: '^^form'` mean? (find the `form` controller on a parent element)
- What does `transclude: true` do? (puts the caller's inner HTML inside your template, like `ng-content`)

**Avoid saying:** "link and compile are the same." Compile has no scope. Link does.

### Q6. What is the difference between a directive and a component in AngularJS?

**Say this first:** A component, added in 1.5, is a simpler kind of directive. It is always an element, always has an isolate scope, and uses `$ctrl` as its controller name. It has lifecycle hooks like `$onInit`. Use components for UI parts and directives for DOM behaviour.

<details>
<summary>Deeper answer</summary>

Components have no `compile` or `link` function, and no `replace` or `terminal` option. For DOM work after render, use the `$postLink` hook. That limit is the point: it forces a clean shape. Data comes in through `<` and `@`, and events go out through `&`. This is the same shape as `@Input` and `@Output` in modern Angular. So components are the best first step before a migration.

</details>

**Follow-ups:**
- What does `$onChanges` receive? (a changes object with `currentValue` and `previousValue` for each binding)
- Why move to components before upgrading to Angular?

**Avoid saying:** "Components are a different system from directives." A component is registered as a directive under the hood.

### Q7. How does dependency injection work in AngularJS, and why can minification break it?

**Say this first:** By default AngularJS reads the parameter names of your function, like `$http`, and injects matching services. A minifier renames parameters to short names like `a`. Then AngularJS cannot find the services. The fix is to list the names as strings, with an inline array or `$inject`.

<details>
<summary>Deeper answer</summary>

```javascript
// Breaks after minification
app.controller('Ctrl', function ($http) { });
// Safe: the strings survive minification
app.controller('Ctrl', ['$http', function ($http) { }]);
// Also safe
function Ctrl($http) { }
Ctrl.$inject = ['$http'];
```

Add `ng-strict-di` next to `ng-app`. Then AngularJS throws an error for any function without explicit names. You find the problem in development, not in production. Build tools such as `ng-annotate` used to add the arrays for you.

</details>

**Follow-ups:**
- How is this different in modern Angular? (DI uses TypeScript types or `inject()`, not names)
- What is `$injector`?

**Avoid saying:** "Minification never affects AngularJS." It breaks implicit injection.

### Q8. How do scopes talk to each other with events?

**Say this first:** `$scope.$emit` sends an event up to the parents, up to `$rootScope`. `$scope.$broadcast` sends it down to all children. `$scope.$on` listens. For data that many parts share, a service is cleaner than events.

<details>
<summary>Deeper answer</summary>

A listener on `$rootScope` lives as long as the app. If a controller adds one, remove it when the scope is destroyed. `$on` returns a function that removes the listener.

```javascript
var off = $rootScope.$on('cart:changed', onCartChanged);
$scope.$on('$destroy', off); // stop listening when this view goes away
```

`$broadcast` from `$rootScope` visits every scope in the app. On big pages that is slow.

</details>

**Follow-ups:**
- How do you stop an event that was sent with `$emit`? (`event.stopPropagation()`)
- What is the Angular way to do this? (a service with a Subject or a signal)

**Avoid saying:** "Use `$rootScope.$broadcast` for everything." It is slow and hard to trace.

### Q9. What is the difference between ng-if and ng-show?

**Say this first:** `ng-if` adds or removes the element from the DOM, and it creates a new child scope. `ng-show` keeps the element in the DOM and only hides it with CSS. Use `ng-if` to save watchers, and `ng-show` for things that toggle often.

<details>
<summary>Deeper answer</summary>

When `ng-if` removes an element, its scope and watchers are destroyed. When it comes back, AngularJS builds them again, and the state inside is lost. `ng-show` keeps everything alive, so its watchers keep running even when hidden. For a heavy hidden panel, `ng-if` is often faster.

</details>

**Follow-ups:**
- What is `ng-cloak` for? (hides `{{ }}` until AngularJS has compiled the page)
- What does `track by` do in `ng-repeat`?

**Avoid saying:** "They are the same." One changes the DOM, the other changes CSS.

### Q10. What are filters, and why can a filter slow a page?

**Say this first:** A filter formats a value in the view, like `{{ price | currency }}`. I write my own with `module.filter`. A filter in a template can run on every digest, so it must be quick. For heavy lists, I filter once in the controller.

<details>
<summary>Deeper answer</summary>

```javascript
angular.module('shop').filter('initials', function () {
  return function (name) {
    return (name || '').split(' ').map(function (p) { return p.charAt(0); }).join('');
  };
});
// {{ user.name | initials }}
```

Built-in filters include `currency`, `date`, `filter`, `orderBy`, `limitTo` and `json`. AngularJS may skip a filter when its input is a primitive that did not change. With objects or arrays, it runs again on each digest.

In modern Angular, filters became **pipes**. Angular has no built-in `filter` or `orderBy` pipe, for speed reasons.

</details>

**Follow-ups:**
- What is the modern Angular version of a filter?
- How do you use a filter inside a controller? (inject `$filter`)

**Avoid saying:** "Filters run once." They can run many times.

## Mistakes in real projects

1. **No dot in `ng-model`.** Values typed inside `ng-if` or `ng-repeat` never reach the parent. Fix: use `controllerAs` and bind to `vm.field`.
2. **Implicit DI.** The app works locally and breaks after the release build minifies it. Fix: inline arrays or `$inject`, and turn on `ng-strict-di`.
3. **Business logic in controllers.** Controllers grow to 1,000 lines and cannot be reused. Fix: move HTTP calls and rules into services.
4. **DOM code in controllers.** jQuery calls in a controller break testing. Fix: move DOM work into a directive's `link` function.
5. **Listeners that never go away.** `$rootScope.$on` and jQuery handlers keep running after the view closes. Fix: remove them on `$destroy`.

## Compare with

| | AngularJS 1.x | Angular 2 and later |
| --- | --- | --- |
| View data | `$scope` or `controllerAs` | Component class fields and signals |
| UI building block | Controller plus template, or `.component()` | `@Component` class |
| Inputs and outputs | `<`, `@`, `=` and `&` bindings | `input()`, `output()`, or `@Input` and `@Output` |
| DI | By parameter name strings | By type or `inject()` |
| Shared logic | `service`, `factory`, `provider` | `@Injectable` services |
| Language | JavaScript | TypeScript |

## Where I used this

- Did you maintain an AngularJS app inside an ASP.NET MVC or WebForms project? Which version?
- Did you fix a bug caused by child scopes, like the dot rule?
- Did you convert controllers into `.component()` style before a migration?
- Did you wrap a jQuery plugin in a directive? How did you clean it up?

## Remember this

- `$scope` joins controller and view. `$rootScope` is the top parent. Isolate scopes do not inherit.
- Always put a dot in `ng-model`: `vm.name`, not `name`.
- `@` string, `=` two-way, `<` one-way, `&` callback.
- Factory returns an object, service is called with `new`, provider can be configured.
- Use inline arrays or `$inject` so minification does not break DI.
