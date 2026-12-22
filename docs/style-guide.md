# Style guide: easy English

The reader knows the work. English is not her first language, and she reads this between other things. Every page must be quick to read and easy to understand on the first try.

## Rules the checker enforces

- No sentence longer than 25 words.
- Average sentence length 15 words or less on each page.
- No filler: simply, obviously, basically, of course, it is worth noting, in conclusion, needless to say, trivially, as we all know, it goes without saying.
- Readability: Flesch reading ease target 60. Below 50 prints a warning.

## Rules a reviewer checks

1. **One idea per sentence.** Split "X, which means Y, so Z" into three sentences.
2. **Common words.** Use "use" not "utilize", "start" not "initiate", "show" not "demonstrate", "about" not "approximately", "so" not "therefore", "help" not "facilitate".
3. **Explain every technical word the first time.** "Middleware is code that runs on every request, before and after your controller." Link the word to the glossary when it is in the glossary.
4. **Active voice.** "The container creates the object", not "The object is created by the container".
5. **Talk to the reader as "you".**
6. **Examples before rules.** Show a small case, then name the rule.
7. **Analogies from daily life in India** when they fit: a railway ticket counter, a society security guard with a register, a dabbawala route, a tiffin box, a bank token number, a toll plaza. The analogy must match how the thing really works.
8. **Short paragraphs.** 1 to 3 sentences.
9. **Lists for steps and parallel items.** Numbered for steps, bullets for items.
10. **Bold only the key term** in a paragraph, at most once or twice.
11. **No jokes, no hype.** Calm and clear.
12. **Be correct.** Do not guess API names or version facts. If a fact depends on the version, put it in Version notes and give the version.

## Before and after

Before: "Dependency injection is a design pattern which facilitates loose coupling by inverting the responsibility for the instantiation of dependencies."

After: "Dependency injection means a class does not create the objects it needs. Someone else creates them and passes them in. This makes the class easy to test and easy to change."

## Code

- Code must be correct for the version it names. Mark the version in a comment when it matters: `// ASP.NET Core 6 and later`.
- Keep examples short: 5 to 30 lines.
- Comments explain why, not what.
- C# uses PascalCase for public members and `_camelCase` for private fields. TypeScript uses the Angular style guide.
- SQL examples use SQL Server (T-SQL) syntax.
