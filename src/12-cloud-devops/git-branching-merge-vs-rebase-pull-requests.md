# Git: branching, merge vs rebase, pull requests

> Type: A · Level: Mid · Asked in: backend, frontend, full stack, lead · Checked on: 2026-12-22

## Why this exists

Two developers change the same project on the same day. One changes the order screen. The other fixes a payment bug. If both copy files to a shared folder, one person's work gets lost.

The next week, production breaks. The team asks, "What changed, who changed it, and how do we undo it?" Nobody knows.

Git answers all of these. Branches keep work apart. Merge and rebase join the work again. Pull requests let the team check a change before it goes in.

## The idea in plain words

Think of a school group project with one final notebook.

- The final notebook is the **main branch**.
- Each student takes a photocopy and writes on it. That copy is a **branch**.
- **Merge** means you staple your pages into the final notebook. A small note says when the pages came in.
- **Rebase** means you take a fresh photocopy of the latest notebook. Then you write your pages again on top of it.
- A **pull request** means the teacher and friends read your pages before they go in.

**Git** is a distributed version control system. Every developer has a full copy of the project history. A **branch** is a small movable name that points to one commit. A **commit** is a saved snapshot of the project, with a link to its parent commit.

## How it works

Your files live in four places:

1. **Working directory.** The files you edit.
2. **Staging area** (also called the index). The changes you picked with `git add` for the next commit.
3. **Local repository.** Your commits, saved by `git commit`.
4. **Remote repository.** The shared copy on Azure Repos or GitHub. You send commits with `git push`.

A normal day looks like this:

1. Get the latest `main`.
2. Create a feature branch from it.
3. Make small commits and push the branch.
4. Open a pull request (PR). The build and tests run on it.
5. Teammates review. You fix their comments.
6. The PR is merged into `main`, and the branch is deleted.

**Merge** joins two branches with a new commit that has two parents:

```mermaid
gitGraph
    commit id: "A"
    commit id: "B"
    branch feature
    commit id: "C"
    commit id: "D"
    checkout main
    commit id: "E"
    merge feature id: "M"
```

**Rebase** moves your commits so they start from the latest `main`. The history becomes one straight line:

```mermaid
gitGraph
    commit id: "A"
    commit id: "B"
    commit id: "E"
    commit id: "C2"
    commit id: "D2"
```

C2 and D2 hold the same changes as C and D. But they are **new commits** with new IDs. This is why rebase is said to rewrite history.

If `main` has no new commits, Git can do a **fast-forward** merge. It only moves the `main` name forward. No merge commit is needed.

## Code you would write at work

Start and share a feature branch:

```bash
git switch main                      # older Git: git checkout main
git pull                             # get the latest main first
git switch -c feature/1234-order-filter   # work item number in the name helps tracing

git add src/Orders/OrderFilter.cs    # stage only what belongs to this change
git commit -m "Add status filter to order list #1234"
git push -u origin feature/1234-order-filter   # -u links local and remote branch
```

Bring the latest `main` into your branch. Pick one way:

```bash
git fetch origin

# Option 1: merge. Safe on a shared branch. Adds a merge commit.
git merge origin/main

# Option 2: rebase. Clean line. Use only on your own branch.
git rebase origin/main
git push --force-with-lease   # refuses if the remote has commits you have not seen
```

Solve a conflict:

```bash
git status                    # lists the files in conflict
# Open each file. Keep the right lines. Remove <<<<<<<, ======= and >>>>>>>
git add src/Orders/OrderService.cs
git rebase --continue         # for a merge, use: git commit
# Lost? Go back to where you started:
git rebase --abort            # for a merge: git merge --abort
```

Undo things safely:

```bash
git revert 9f3c2ab            # new commit that undoes an old one. Safe on main.
git reset --soft HEAD~1       # remove my last local commit, keep the changes staged
git restore Orders.cs         # throw away unstaged edits in one file
git reflog                    # find a commit you thought you lost
```

A `.gitignore` for .NET and Angular keeps build output and secrets out:

```text
bin/
obj/
.vs/
*.user
node_modules/
dist/
.angular/
appsettings.Local.json
```

## Version notes

| Version | How it works there | What to say in the interview |
| --- | --- | --- |
| TFVC in TFS (older .NET Framework teams) | One central server. You check out and check in files. Branches are folders on the server. | "Our older projects used TFVC. It is central, so history needs the server. Git gives each developer the full history." |
| Git before 2.23 | `git checkout` both changes branches and restores files. | "`checkout` did two jobs, which confused people." |
| Git 2.23 and later | `git switch` changes branches. `git restore` restores files. `checkout` still works. | "I use `switch` and `restore` because they are clearer." |
| Newer repositories | The default branch is usually `main`. Older ones often use `master`. | "The name is only a convention. The rules on the branch matter more." |

Git itself does not depend on your .NET or Angular version.

## Interview questions

### Q1. What is the difference between git merge and git rebase?

**Say this first:** Both bring changes from one branch into another. Merge keeps both histories and adds a merge commit. Rebase puts my commits again on top of the latest branch, so history is a straight line, but the commits get new IDs.

<details>
<summary>Deeper answer</summary>

- **Merge** never changes old commits. It is safe on shared branches. The history shows the real order of work, but it can look busy.
- **Rebase** gives a clean history that is easy to read. But it rewrites commits. If someone else has the old commits, their history no longer matches.

A common team habit: rebase your own branch on `main` while you work. Then finish the PR with a merge or a squash.

</details>

**Follow-ups:**
- Which one does your team use, and why?
- What happens to commit IDs after a rebase?

**Avoid saying:** "Rebase is better than merge." Each one fits a different need. Shared branches need merge.

### Q2. When should you not rebase?

**Say this first:** I do not rebase commits that other people already use, such as `main` or a shared feature branch. Rebase creates new commits, so their copy would not match mine. I only rebase my own branch.

<details>
<summary>Deeper answer</summary>

After a rebase you must force push. A force push replaces the remote branch. If a teammate pushed in between, a plain `--force` deletes their commit from the branch. `--force-with-lease` is safer. It stops if the remote branch is not where you last saw it.

If a shared branch was rebased by mistake, `git reflog` on someone's machine can find the old commits.

</details>

**Follow-ups:**
- What does `--force-with-lease` protect you from?
- How do you block force pushes on `main`?

**Avoid saying:** "I force push when Git gives an error." The error often means a teammate has pushed new work.

### Q3. How do you solve a merge conflict?

**Say this first:** A conflict happens when two branches change the same lines. I open the file, read both versions, and keep the correct result. If I am not sure, I ask the person who wrote the other change. Then I build, run the tests and commit.

<details>
<summary>Deeper answer</summary>

Git marks the conflict like this:

```text
<<<<<<< HEAD
var tax = amount * 0.18m;
=======
var tax = taxService.Calculate(amount);
>>>>>>> feature/tax-service
```

The top part is the branch you are on. The bottom part is the branch coming in. In a **rebase** this feels reversed. `HEAD` is then the new base, and the bottom part is your own commit.

To get fewer conflicts, keep branches short, pull `main` often and make small PRs. Avoid formatting a whole file inside a feature change.

</details>

**Follow-ups:**
- How do you handle conflicts in `.csproj` or `package-lock.json`?
- Can code break even when Git shows no conflict?

**Avoid saying:** "I accept mine and move on." This can delete a teammate's fix.

### Q4. What branching strategies do you know?

**Say this first:** The common ones are Git Flow, GitHub Flow and trunk-based development. Git Flow has long-lived `develop` and release branches. GitHub Flow has only `main` and short feature branches. Trunk-based means everyone merges small changes to `main` at least daily.

<details>
<summary>Deeper answer</summary>

| Strategy | Branches | Good for |
| --- | --- | --- |
| Git Flow | `main`, `develop`, `feature/*`, `release/*`, `hotfix/*` | Products with fixed releases or many live versions |
| GitHub Flow | `main` and short feature branches | Web apps that deploy often |
| Trunk-based | `main`, with branches that live a day or two | Teams with strong tests and feature flags |

A **feature flag** is a setting that turns a feature on or off. It lets you merge unfinished work without showing it to users.

</details>

**Follow-ups:**
- Which one fits a team that releases once a month?
- How do you do a hotfix in your strategy?

**Avoid saying:** "Git Flow is the best practice for all teams." It adds extra merges that a web team may not need.

### Q5. What is the difference between git fetch and git pull?

**Say this first:** `git fetch` downloads new commits but does not touch my branch. `git pull` does a fetch and then joins those commits into my current branch, by merge or by rebase.

<details>
<summary>Deeper answer</summary>

After a fetch you can look first:

```bash
git fetch origin
git log HEAD..origin/main --oneline   # commits I do not have yet
```

`git pull --rebase` replays your local commits on top. It avoids small merge commits like "Merge branch main of ...".

</details>

**Follow-ups:**
- What is `origin/main`?
- How do you make rebase the default for pull?

**Avoid saying:** "They are the same." Fetch is always safe. Pull changes your branch.

### Q6. What is the difference between git reset and git revert?

**Say this first:** Revert makes a new commit that undoes an old one, so history stays. Reset moves the branch back to an older commit, so history changes. On a shared branch I use revert.

<details>
<summary>Deeper answer</summary>

Reset has three common modes:

| Mode | Branch moves | Staging area | Your files |
| --- | --- | --- | --- |
| `--soft` | Yes | Kept | Kept |
| `--mixed` (default) | Yes | Cleared | Kept |
| `--hard` | Yes | Cleared | Changed back, edits lost |

To revert a merge commit, tell Git which parent to keep: `git revert -m 1 <merge-id>`. If you later want that feature back, you must revert the revert. Merging the same branch again does not bring the old commits back.

</details>

**Follow-ups:**
- You pushed a bad commit to `main`. What do you do?
- How do you recover after `git reset --hard`?

**Avoid saying:** "I use reset and force push to fix main." Everyone who pulled `main` then has a problem.

### Q7. What makes a good pull request?

**Say this first:** A good PR is small and does one thing. The description says what changed, why, and how I tested it. It links the work item, and the build and tests pass before I ask for a review.

<details>
<summary>Deeper answer</summary>

A PR is a place for review and for automatic checks. Useful habits:

- Read your own diff first. You will find debug code and wrong files.
- Add screenshots for UI changes.
- Keep refactoring and behaviour changes in separate PRs.
- Reply to each comment, even if only to say "done".

On `main`, set rules: at least one approval, a passing build, no direct push.

</details>

**Follow-ups:**
- A reviewer and you disagree. What do you do?
- How do you review a PR with 60 files?

**Avoid saying:** "The reviewer will find the bugs." The author owns the quality of the change.

### Q8. What are squash merge and cherry-pick?

**Say this first:** Squash merge joins all commits of a PR into one commit on `main`. Cherry-pick copies one chosen commit onto another branch. I use cherry-pick to bring a hotfix into a release branch.

<details>
<summary>Deeper answer</summary>

Squash hides messages like "fix typo" and "try again". `main` gets one clean commit per PR, which is easy to revert. The cost is that you lose the small steps.

```bash
git switch release/2.4
git cherry-pick 9f3c2ab     # copy only the fix, not the whole branch
```

Do not keep working on a branch after a squash merge. Git does not know those commits are already in `main`, so you get strange conflicts.

</details>

**Follow-ups:**
- What is interactive rebase used for?
- What are the risks of many cherry-picks?

**Avoid saying:** "Cherry-pick moves a commit." It makes a copy with a new ID.

### Q9. You committed a password by mistake. What do you do?

**Say this first:** First I change the password, because anyone with the repo may have seen it. Then I remove it from the code and move it to a safe place like Azure Key Vault. Cleaning the history comes last.

<details>
<summary>Deeper answer</summary>

Deleting the line in a new commit is not enough. The old commit still holds the secret. Tools like `git filter-repo` can rewrite history. But every clone and fork may still have it. So the only real fix is to make the old secret useless.

To stop it next time, use .NET user secrets for local work and turn on secret scanning.

</details>

**Follow-ups:**
- Where should connection strings live?
- Does `.gitignore` remove a file that is already committed?

**Avoid saying:** "I delete the file and push again." The secret is still in the history.

### Q10. What is git stash, and when do you use it?

**Say this first:** Stash puts my unfinished changes aside and gives me a clean working folder. I use it when I must switch to a hotfix in the middle of other work. Later I bring the changes back with `git stash pop`.

<details>
<summary>Deeper answer</summary>

```bash
git stash push -u -m "half-done order filter"   # -u also saves new files
git switch main                                  # fix the urgent bug
git switch feature/1234-order-filter
git stash list                                   # see what is saved
git stash pop                                    # bring it back and remove it from the list
```

`git stash apply` brings the changes back but keeps the stash. If `pop` hits a conflict, the stash is kept too. A stash is only on your machine. It is not pushed. For long pauses, commit on a branch in place of stashing.

</details>

**Follow-ups:**
- What is the difference between `pop` and `apply`?
- What does `git worktree` give you in place of a stash?

**Avoid saying:** "Stash is a backup." It lives only in your local repository.

## Mistakes in real projects

1. **Branches that live for weeks.** The final merge is painful and risky. Fix: split the work, merge small parts, and hide unfinished work behind a flag.
2. **A plain `git push --force` on a shared branch.** A teammate's commits vanish. Fix: use `--force-with-lease`, and block force push on `main`.
3. **`bin`, `obj` or `node_modules` in the repo.** Every PR is full of noise. Fix: add a `.gitignore`, then run `git rm -r --cached bin obj`.
4. **Commit messages like "changes" or "fix".** Nobody can search the history later. Fix: say what changed and add the work item number.
5. **Merging with no build on the PR.** `main` breaks for everyone. Fix: make a passing build a required check.

## Compare with

| | Merge | Rebase | Squash merge |
| --- | --- | --- | --- |
| Old commits change? | No | Yes, new IDs | Your branch commits become one new commit |
| History shape | Branches and joins | Straight line | One commit per PR |
| Safe on shared branches? | Yes | No | Yes, when finishing a PR |
| Best use | Joining shared work | Updating your own branch | Clean `main` history |

## Where I used this

- Which branching strategy does your team follow? What problem does it solve?
- Tell one story of a hard conflict. Which files, and how did you check the result?
- Did you ever undo a bad change in production? Did you use revert or a hotfix?
- If your team moved from TFVC to Git, what was hard for people?

## Remember this

- Merge keeps history and adds a commit. Rebase rewrites commits into a straight line.
- Rebase only your own branch. Never rebase `main`.
- On shared branches, undo with `git revert`, not `git reset`.
- Fetch only downloads. Pull downloads and joins.
- Small PRs, short branches and a required build prevent most Git pain.
