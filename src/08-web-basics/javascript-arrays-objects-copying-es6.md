# JavaScript: arrays, objects, copying and ES6+ features

> Type: A · Level: Mid · Asked in: frontend, full stack · Checked on: 2026-12-22

## Why this exists

A developer copies a customer object with `{ ...customer }` and changes the city on the copy. The city also changes on the original. The "Cancel" button no longer undoes the edit.

In an Angular `OnPush` component, another developer adds an item with `this.items.push(newItem)`. The list on screen does not update. A refresh shows the item.

A tester reports that sorting prices puts 100 before 20. The code was `prices.sort()`.

Every one of these bugs is about how JavaScript arrays and objects behave. Interviewers test this with small "what does this print?" questions, and with "write a `reduce`" tasks.

## The idea in plain words

Think of a house address written on a paper slip.

- An object or array is the **house**. The variable only holds the **address slip**.
- `const b = a` makes a second slip with the same address. Both slips lead to the same house. Change the furniture through one, and you see it through the other.
- A **shallow copy** builds a new house, but the cupboards inside still point to the old cupboards. The top level is new; nested things are shared.
- A **deep copy** builds a new house with new cupboards all the way down. Nothing is shared.

Objects and arrays are **reference types**: variables hold a reference (an address), not the value itself. Numbers, strings and booleans are **primitives**: they are copied by value.

## How it works

1. **Primitives** are `string`, `number`, `boolean`, `null`, `undefined`, `bigint` and `symbol`. Assigning one copies the value.
2. **Objects**, including arrays, functions, `Date` and `Map`, are stored by reference. Assigning copies the reference.
3. `===` on objects checks if both sides are the **same object**, not if they look the same. So `{a: 1} === {a: 1}` is `false`.
4. Some array methods **mutate** (change) the array in place. Others **return a new array** and leave the original alone.
5. Frameworks like Angular `OnPush` and signals notice changes by checking if the **reference** changed. A mutated array keeps the same reference, so no change is seen.

### Methods that change the array, and methods that do not

| Changes the original (mutates) | Returns a new array or value |
| --- | --- |
| `push`, `pop`, `shift`, `unshift` | `map`, `filter`, `slice`, `concat` |
| `splice` | `toSpliced` (ES2023) |
| `sort` | `toSorted` (ES2023) |
| `reverse` | `toReversed` (ES2023) |
| `fill`, `copyWithin` | `with(index, value)` (ES2023) |
| Setting `arr[0] = x` | Spread: `[...arr, x]` |

### Ways to copy

| Way | Deep or shallow | Watch out for |
| --- | --- | --- |
| `{ ...obj }`, `[...arr]` | Shallow | Nested objects are shared |
| `Object.assign({}, obj)` | Shallow | Same as spread |
| `arr.slice()`, `Array.from(arr)` | Shallow | Same as spread |
| `JSON.parse(JSON.stringify(obj))` | Deep | Loses functions, `undefined`, `Map` and `Set`. Turns `Date` into a string. Fails on circular references |
| `structuredClone(obj)` | Deep | Keeps `Date`, `Map`, `Set` and circular references. Throws on functions and DOM nodes |
| Lodash `cloneDeep` | Deep | Adds a library |

## Code you would write at work

The shallow copy bug and two fixes. We ran this in Node 22:

```javascript
const customer = { name: 'Asha', address: { city: 'Pune' } };

const copy = { ...customer };             // shallow: address is shared
copy.address.city = 'Mumbai';
console.log(customer.address.city);       // 'Mumbai' - the original changed too

// Fix 1: copy the nested level you change
const safe = { ...customer, address: { ...customer.address, city: 'Delhi' } };

// Fix 2: deep copy everything (browsers since about 2022, Node 17+)
const clone = structuredClone(customer);
```

The everyday array methods. Most interview coding tasks use these:

```javascript
const orders = [
  { id: 1, status: 'paid', amount: 100 },
  { id: 2, status: 'new',  amount: 50 },
  { id: 3, status: 'paid', amount: 70 },
];

const paidTotal = orders
  .filter(o => o.status === 'paid')       // keep paid orders
  .map(o => o.amount)                     // keep only the amounts
  .reduce((sum, a) => sum + a, 0);        // add them; 0 is the start value
// 170

const firstBig = orders.find(o => o.amount > 60);      // first match or undefined
const anyNew   = orders.some(o => o.status === 'new'); // true
const ids      = orders.map(o => o.id);                // [1, 2, 3]
const unique   = [...new Set(['a', 'b', 'a'])];        // ['a', 'b']
```

Sorting numbers. The default sort compares items as strings:

```javascript
[10, 1, 2].sort();                 // [1, 10, 2]  - "10" comes before "2" as text
[10, 1, 2].sort((a, b) => a - b);  // [1, 2, 10]  - compare as numbers

// sort changes the original. toSorted (ES2023) does not
const sorted = prices.toSorted((a, b) => a - b);
```

Updating state the immutable way in Angular. A new reference lets `OnPush` and signals see the change:

```typescript
// Angular 17+ with signals
items = signal<Item[]>([]);

add(item: Item) {
  this.items.update(list => [...list, item]);          // new array, so the signal notifies
}

rename(id: number, name: string) {
  this.items.update(list =>
    list.map(i => (i.id === id ? { ...i, name } : i))  // new object only for the changed item
  );
}
```

Modern syntax you use every day:

```javascript
const { name, address: { city }, role = 'user' } = customer; // destructuring with a default
const [first, second] = [10, 20];

const label = `Order #${id} for ${name}`;                    // template literal
const manager = employee?.manager?.name;                     // optional chaining: no crash if null
const pageSize = settings.pageSize ?? 20;                    // ?? keeps 0; || would not

function log(message, level = 'info', ...extra) { }          // default and rest parameters
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| ES5 (old MVC and WebForms scripts) | `forEach`, `map`, `filter`, `reduce`, `indexOf`, `Object.keys`, `JSON`. No spread, no arrow functions. Copies with `$.extend` (jQuery) or loops. | "Old code used `$.extend(true, {}, obj)` for deep copies." |
| ES2015 (ES6) | `let`, `const`, arrow functions, template literals, destructuring, default and rest parameters, array spread, classes, modules, `Map`, `Set`, `Promise`, `Array.from`, `find`, `Object.assign`. | "ES6 was the big change. Most modern syntax comes from it." |
| ES2016 to ES2019 | `includes` (2016). `Object.values` and `entries` (2017). Object spread (2018). `flat`, `flatMap` and `Object.fromEntries` (2019). | "Object spread replaced most uses of `Object.assign`." |
| ES2020 to ES2022 | Optional chaining `?.` and `??` (2020). `replaceAll` and `??=` (2021). `at(-1)` and private `#fields` (2022). | "`?.` and `??` removed a lot of null checks." |
| ES2023 and ES2024 | `toSorted`, `toReversed`, `toSpliced`, `with` and `findLast` (2023). `Object.groupBy` and `Map.groupBy` (2024). | "ES2023 added non-mutating sort and reverse, which suit Angular signals." |
| Browser APIs, not ECMAScript | `structuredClone` became available in all major browsers around 2022. | "For deep copies I use `structuredClone` now, not JSON tricks." |
| TypeScript in Angular | You can use new syntax only if your `tsconfig` `lib` setting includes it. For example, `toSorted` needs ES2023 in `lib`. Older browsers also need the feature, or a polyfill. | "If TypeScript says a method does not exist, check the `lib` setting in tsconfig." |
| AngularJS 1.x | `angular.copy` made deep copies. `angular.extend` made shallow ones. | "In AngularJS we used `angular.copy` for the cancel-edit pattern." |

## Interview questions

### Q1. What is the difference between a shallow copy and a deep copy?

**Say this first:** A shallow copy creates a new top-level object, but nested objects are still shared with the original. A deep copy copies every level, so nothing is shared. Spread and `Object.assign` are shallow. `structuredClone` is deep.

<details>
<summary>Deeper answer</summary>

Example: `const copy = { ...user }`. Changing `copy.name` is safe. Changing `copy.address.city` also changes `user.address.city`, because `address` is the same object.

For deep copies:

- `structuredClone(obj)`: best built-in choice. Keeps `Date`, `Map` and `Set`. Throws on functions.
- `JSON.parse(JSON.stringify(obj))`: works for plain data. A `Date` becomes a string, and `undefined` values and functions are dropped.
- Lodash `cloneDeep`: handles most cases, but adds a library.

Often you do not need a full deep copy. Copy only the path you change: `{ ...user, address: { ...user.address, city } }`.

</details>

**Follow-ups:**
- What happens to a `Date` with the JSON trick? (It becomes an ISO string.)
- Is `const arr2 = arr` a copy? (No. Both names point to the same array.)

**Avoid saying:** "Spread makes a deep copy." It copies only one level.

### Q2. What do `map`, `filter` and `reduce` do?

**Say this first:** `map` turns each item into a new item and returns a new array of the same length. `filter` keeps the items that pass a test. `reduce` combines all items into one value, like a total or a grouped object.

<details>
<summary>Deeper answer</summary>

```javascript
const byStatus = orders.reduce((groups, o) => {
  (groups[o.status] ??= []).push(o);   // create the group the first time
  return groups;                       // always return the accumulator
}, {});                                // start with an empty object
// { paid: [order1, order3], new: [order2] }
```

Two common bugs with `reduce`: forgetting to return the accumulator, and forgetting the start value. Without a start value, `reduce` on an empty array throws a `TypeError`.

Since ES2024, `Object.groupBy(orders, o => o.status)` does the same grouping.

These are like LINQ in C#: `map` is `Select`, `filter` is `Where`, `reduce` is `Aggregate`.

</details>

**Follow-ups:**
- What is the difference between `map` and `forEach`? (`map` returns a new array. `forEach` returns `undefined`.)
- Write a function that sums the `amount` of paid orders.

**Avoid saying:** "`map` changes the original array." It returns a new one.

### Q3. Why does `[10, 1, 2].sort()` give `[1, 10, 2]`?

**Say this first:** With no compare function, `sort` turns items into strings and compares them as text. As text, "10" comes before "2". Pass a compare function, `(a, b) => a - b`, to sort numbers.

<details>
<summary>Deeper answer</summary>

The compare function returns a negative number if `a` goes first, a positive number if `b` goes first, and 0 if they are equal.

- Numbers, small to big: `(a, b) => a - b`.
- Strings in local order: `(a, b) => a.localeCompare(b)`.
- By a property: `(a, b) => a.price - b.price`.

`sort` changes the original array and returns the same array. In Angular, that can bite you. A sorted input array also changes the parent's data. Use `toSorted` (ES2023) or `[...arr].sort(...)` to keep the original.

</details>

**Follow-ups:**
- Is JavaScript `sort` stable? (Yes, since ES2019. Equal items keep their order.)
- What does `['1', '2', '3'].map(parseInt)` return? (`[1, NaN, NaN]`, because `map` passes the index as the second argument, the radix.)

**Avoid saying:** "`sort` is buggy." It is working as designed for strings.

### Q4. What is the difference between `slice` and `splice`?

**Say this first:** `slice` returns a part of the array as a new array and does not change the original. `splice` changes the original: it removes or inserts items in place, and returns the removed items.

<details>
<summary>Deeper answer</summary>

```javascript
const a = [1, 2, 3, 4, 5];
a.slice(1, 3);   // [2, 3]; a is still [1, 2, 3, 4, 5]

const b = [1, 2, 3, 4, 5];
b.splice(1, 2);  // returns [2, 3]; b is now [1, 4, 5]
```

`slice(start, end)` does not include `end`. `splice(start, deleteCount, ...newItems)` can also insert. The ES2023 method `toSpliced` does the same as `splice` but returns a new array.

</details>

**Follow-ups:**
- How do you remove an item by id without changing the original? (`list.filter(x => x.id !== id)`.)

**Avoid saying:** "They are the same except for the name."

### Q5. What is the difference between `==` and `===`?

**Say this first:** `===` checks value and type, with no conversion. `==` converts types first, which gives surprising results, like `0 == ''` being `true`. I always use `===`. For objects, both check if it is the same object, not the same content.

<details>
<summary>Deeper answer</summary>

Surprises with `==`: `[] == false` is `true`, and `null == undefined` is `true`. Many teams allow only `x == null`, to check for both `null` and `undefined` at once.

`NaN` is never equal to anything, even itself. Use `Number.isNaN(x)`. `includes` finds `NaN`, but `indexOf` does not.

To compare two objects by content, compare the fields you care about, or use a helper like Lodash `isEqual`.

</details>

**Follow-ups:**
- What is `typeof null`? (`'object'`. This is an old bug kept for compatibility.)
- How do you check if a value is an array? (`Array.isArray(x)`.)

**Avoid saying:** "`==` compares values and `===` compares references." Both compare objects by reference.

### Q6. What is the difference between `??` and `||`?

**Say this first:** `||` returns the right side for any falsy value: `0`, `''`, `false`, `null`, `undefined` and `NaN`. `??` returns the right side only for `null` or `undefined`. Use `??` when 0 or an empty string is a valid value.

<details>
<summary>Deeper answer</summary>

```javascript
const pageSize = 0;
pageSize || 20;   // 20 - wrong, the user chose 0
pageSize ?? 20;   // 0  - right
```

Optional chaining `?.` stops and returns `undefined` if the left side is `null` or `undefined`. So `order?.customer?.name` does not crash when `customer` is missing. Combine them: `order?.customer?.name ?? 'Guest'`.

Related operators: `??=` assigns only if the variable is null or undefined. `||=` assigns if it is falsy.

These are like `?.` and `??` in C#.

</details>

**Follow-ups:**
- Can you use `?.` to call a method? (Yes: `callback?.()`.)

**Avoid saying:** "`??` and `||` are the same." They differ for 0, `''` and `false`.

### Q7. Why does my Angular `OnPush` component not update after `push`?

**Say this first:** `OnPush` checks an input by reference. `push` changes the same array, so the reference does not change, and Angular sees no new input. Create a new array instead, with `[...items, newItem]`. Signals work the same way: `update` should return a new array.

<details>
<summary>Deeper answer</summary>

Signals compare the old and new value with `Object.is` by default. If you push into the array and set the same array back, the signal thinks nothing changed.

The rule is to treat state as **immutable**: never change it in place, always replace it.

- Add: `[...list, item]`
- Remove: `list.filter(i => i.id !== id)`
- Change one: `list.map(i => i.id === id ? { ...i, qty } : i)`
- Sort: `list.toSorted(compare)` or `[...list].sort(compare)`

NgRx and other stores need the same rule. Their reducers must return new objects.

</details>

**Follow-ups:**
- Is creating new arrays slow? (Rarely a problem for UI lists. It is a shallow copy of references.)
- What does `Object.freeze` do? (Stops changes to the top level only, so it is shallow.)

**Avoid saying:** "Call `detectChanges()` after every push." That hides the real issue.

### Q8. What is the difference between `for...in` and `for...of`?

**Say this first:** `for...in` loops over the keys of an object, as strings. `for...of` loops over the values of an iterable, like an array, string, `Map` or `Set`. For arrays, use `for...of`.

<details>
<summary>Deeper answer</summary>

```javascript
for (const k in ['x', 'y']) console.log(k);  // '0', '1' - string keys
for (const v of ['x', 'y']) console.log(v);  // 'x', 'y'
```

`for...in` also walks keys inherited from the prototype, which causes bugs with arrays. Plain objects are not iterable, so `for...of` on them throws. Use `Object.entries(obj)` for that: `for (const [key, value] of Object.entries(obj))`.

</details>

**Follow-ups:**
- Can you `break` out of `forEach`? (No. Use `for...of`, or `some` and `find`, which stop early.)

**Avoid saying:** "They are the same loop."

### Q9. When would you use `Map` and `Set` instead of a plain object or array?

**Say this first:** I use `Set` to keep unique values and check membership fast. I use `Map` when keys are not strings, when I add and remove keys often, or when I need the insertion order and size. A plain object is fine for fixed, known keys like a DTO.

<details>
<summary>Deeper answer</summary>

- `new Set(arr)` removes duplicates. `set.has(x)` is fast, unlike `arr.includes(x)` on a big array.
- `Map` keys can be objects or numbers. A plain object turns keys into strings.
- `map.size` gives the count at once. An object needs `Object.keys(obj).length`.
- `WeakMap` and `WeakSet` hold keys weakly. A key object can be garbage collected when nothing else uses it. They are good for caches tied to DOM nodes.

`Map` and `Set` do not survive `JSON.stringify`; they become `{}`.

</details>

**Follow-ups:**
- How do you remove duplicate objects by id? (Use a `Map` keyed by id, then take its values.)

**Avoid saying:** "`Map` is the same as an object." Key types, order and size differ.

## Mistakes in real projects

1. **Spread used as a deep copy.** Editing a nested field changes the original. Fix: copy each nested level you change, or use `structuredClone`.
2. **`sort()` on numbers.** 100 sorts before 20. Fix: `sort((a, b) => a - b)`.
3. **Mutating state in Angular.** `push`, `splice` or `sort` on an input or signal value, so the screen does not update. Fix: return new arrays.
4. **`||` for defaults.** A user's choice of 0 or `false` is replaced. Fix: use `??`.
5. **JSON copy of objects with dates.** Dates turn into strings, and date pipes or methods break later. Fix: `structuredClone`, or convert dates back after parsing.

## Compare with

| JavaScript | C# LINQ | What it does |
| --- | --- | --- |
| `map` | `Select` | Turn each item into something else |
| `filter` | `Where` | Keep items that match |
| `reduce` | `Aggregate` | Combine into one value |
| `find` | `FirstOrDefault` | First match, or `undefined` / `null` |
| `some` / `every` | `Any` / `All` | Does any / every item match |
| `Object.groupBy` | `GroupBy` | Group by a key |
| `toSorted` | `OrderBy` | Sorted copy; original unchanged |

One difference: LINQ is lazy (deferred execution). JavaScript array methods run at once and create a new array at each step.

## Where I used this

- Did a "Cancel" or "Reset" button fail because of a shallow copy? How did you fix it?
- Did you hit an `OnPush` or signals screen that did not update? What changed?
- Which array methods do you use most in your Angular services? Think of one real transform, like grouping orders.
- Did you replace jQuery `$.extend` or `angular.copy` with spread or `structuredClone` during an upgrade?

## Remember this

- Objects and arrays are copied by reference. `const b = a` is not a copy.
- Spread and `Object.assign` are shallow. `structuredClone` is deep.
- `push`, `splice`, `sort` and `reverse` change the original. `map`, `filter`, `slice` and `toSorted` do not.
- `sort()` compares as strings. For numbers, pass `(a, b) => a - b`.
- In Angular `OnPush` and signals, always create a new array or object.
