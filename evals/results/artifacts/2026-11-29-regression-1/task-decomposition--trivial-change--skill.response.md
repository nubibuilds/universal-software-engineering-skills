This is a one-line typo fix, so it's a single task, not a breakdown.

**T1: Correct "Recieve" to "Receive" in the README [S]**
- Scope: `README` (I don't have your repository, so I'm assuming the file is `README.md` at the root). Change the line to "Receive updates by email when stock changes."
- Verify: run `grep -rn "Recieve" README*`. It should print nothing. The diff should be that one word, and the Markdown should still render the same way.

It's worth running `grep -rni "recieve" .` across the repo too, in case the same misspelling appears in other docs or UI text. Any matches outside the README would be a separate change.
