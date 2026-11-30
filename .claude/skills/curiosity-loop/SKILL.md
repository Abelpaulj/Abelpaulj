---
name: curiosity-loop
description: Check a YouTube or Reel script for curiosity loops and flag every line that closes a question without opening a new one ("skip risk"). Run on every script before it goes to render.
---

# Curiosity Loop check

Rule: the viewer should always be holding at least one open question. When a line answers
a question and nothing new is opened in that same line or the next one, that is a
**skip risk**: the viewer has no reason to stay.

## How to run it

1. Number the script's spoken lines (or scenes).
2. Track open loops. For each line note:
   - `opens`: a question, promise, mystery or stake the viewer now wants resolved
     ("but there's a problem", "the third one surprised engineers", "why does this not explode?").
   - `closes`: which open loop this line resolves.
3. Flag a line as **SKIP RISK** when it closes a loop, and after it the count of open loops is
   zero, and the next line does not open one.
4. The final line may close everything only if it points to the next video or a payoff
   on screen. Otherwise flag it too.
5. Also flag any stretch longer than ~20 seconds of narration (about 50 words) that
   opens nothing, even if it closes nothing.

## Output

A table, then fixes:

| # | line (short) | opens | closes | open after | flag |
|---|---|---|---|---|---|

For each flagged line, write one rewrite that keeps the fact and adds a forward hook
(a "but", "which raises", "that's only half of it", or a teased next reveal). Keep it honest:
never tease something the script does not deliver.

Pass condition for render: zero SKIP RISK flags, or each remaining one justified in a note.
Pairs with `yt-script` (hooks) and `ig-reel` (beats); run this after either.
