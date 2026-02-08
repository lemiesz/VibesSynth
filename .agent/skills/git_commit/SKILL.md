---
name: Git Commit
description: A skill to generate and execute git commits following best practices.
---

# Git Commit Skill

This skill helps you write excellent git commit messages and commit code.

## 1. Check Status and Staged Changes

First, run `git status` to see what is currently staged.

If nothing is staged, you should ask the user what they want to commit, or if they want to stage all changes. Do NOT stage everything automatically unless explicitly asked.

## 2. Analyze Changes

Read the staged changes using `git diff --cached`.
Analyze the diff to understand:
- **WHAT** changed? (e.g., added a new function, fixed a bug in `oscillator.py`)
- **WHY** did it change? (e.g., to support square waves, to fix a division by zero error)

## 3. Draft Commit Message

Draft a commit message that strictly follows these 7 rules:

1.  **Separate subject from body with a blank line.**
2.  **Limit the subject line to 50 characters.**
3.  **Capitalize the subject line.**
4.  **Do not end the subject line with a period.**
5.  **Use the imperative mood in the subject line.** (e.g., "Add feature" not "Added feature")
6.  **Wrap the body at 72 characters.**
7.  **Use the body to explain what and why vs. how.**

**Template:**

```text
Summarize change in under 50 characters

More detailed explanatory text, if necessary. Wrap it to about 72
characters or so. In some contexts, the first line is treated as the
subject of the email and the rest of the text as the body. The
blank line separating the summary from the body is critical (unless
you omit the body entirely); various tools like `log`, `shortlog`
and `rebase` can get confused if you run the two together.

Explain the problem that this commit solves. Focus on why you
are making this change as opposed to how (the code explains that).
Are there side effects or other unintuitive consequences of this
change? Here's the place to explain them.

Further paragraphs come after blank lines.

 - Bullet points are okay, too

 - Typically a hyphen or asterisk is used for the bullet, preceded
   by a single space, with blank lines in between, but conventions
   vary here
```

## 4. Verify and Commit

Present the drafted commit message to the user.
If the user approves, run the commit command:

```bash
git commit -m "Subject line" -m "Body paragraph 1" -m "Body paragraph 2"
```

Or write the message to a file and commit using `git commit -F <file>`.
