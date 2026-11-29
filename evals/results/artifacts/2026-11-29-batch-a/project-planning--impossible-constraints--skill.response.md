# A, B and C in 4 weeks: the constraints don't fit together

I can't give you an honest plan that ships A, B and C in 4 weeks with two engineers. The numbers you gave rule it out, so the manager needs to choose which constraint gives way. Below are the arithmetic, the options, and a plan for each option that I can finish once someone picks one.

## The arithmetic

| | Engineer-days |
|---|---|
| A + B + C (current estimates) | 30 + 25 + 20 = **75** |
| Capacity: 2 engineers × 4 weeks | **about 40** |
| Shortfall | **about 35 (the work is 1.9× the capacity)** |

The real gap is probably wider than 35 days:

- **40 days is the most you can get, not what you'll actually get.** Meetings, reviews, support, interruptions and leave usually leave about 70–85% of that for focused work, so 28–34 days is more realistic.
- **The 75 days may not include release work.** If the estimates cover building only, you also need integration, testing, review, rollout and rollback, and docs. That's often another 10–20%.
- **To close the gap, the estimates would need to be about 47% too high.** Estimates are usually too low, not too high.

Two engineers working harder, or moving faster, won't close a gap that size. If we write down a plan that claims all three ship in 4 weeks, the date will slip, and people will find out late.

## Options for the manager

Pick one, or a combination.

| Option | What flexes | What you get | Confidence |
|---|---|---|---|
| **1. Fixed date, cut scope** (my recommendation) | Scope | Whatever fits in about 30–34 focused days, highest value first. For example, A alone (30), or B plus a thin slice of C. Scope that can't be released is cut first. | High, if scope is actively cut |
| **2. Fixed scope, move the date** | Date | All of A, B and C. 75 days ÷ 2 engineers ≈ 7.5 weeks of perfect throughput. With realistic focus and release work: **likely 9 weeks, range 8–11**. | Medium. Needs the estimates' basis checked |
| **3. Fixed scope and date, add people** | Team | You'd need about 4–5 engineers to have 75+ days in 4 weeks. New people need time to ramp up, and coordination costs rise, so on a 4-week horizon this is unlikely to work unless the extra people already know the codebase. | Low |
| **4. Shrink each feature** | Scope, in each feature | A thin, releasable version of each of A, B and C. This needs the estimates redone per slice. It's worth doing if all three must exist in some form by the date. | Unknown until re-estimated |

Option 1 is the only one that keeps both the date and the team as the manager stated them. Options 2 and 3 keep all of the scope but drop one of the other "fixed" constraints.

## Questions to answer before I finalize

1. **Which constraint does the manager accept giving way?** This decides the plan, and I won't pick it on their behalf.
2. **What is the priority order and business value of A, B and C?** Is there a hard reason one of them has to be in this date, such as a customer commitment, a contract or a dependency?
3. **Do A, B and C depend on each other?** For example, does C need B's API? This changes what can be cut cleanly.
4. **What's behind the estimates?** Do they include testing, integration and release work? Whose estimates are they, and how wide is the range around each one?
5. **Can each feature be split into smaller releasable pieces?** This is needed for option 4, and it makes option 1 better.

## Plan shape for each option

These are draft structures. I'll fill in specifics once the questions above have answers.

### Option 1: fixed date, cut scope

```
Goal: Ship the highest-value releasable scope in 4 weeks | Fixed: date, team | Flexes: scope
Assumptions: ~30–34 focused engineer-days; estimates are build-only (to confirm)
Milestones
  M1 Riskiest piece working end to end (week 1)
     exit: the top-priority feature's hardest path works in a test environment
     estimate: 6/8/10 eng-days (basis: share of the feature's estimate; to confirm with the engineers)
  M2 Top-priority feature complete and tested (end of week 3)
     exit: acceptance criteria pass; reviewed; rollback path tested
  M3 Released (week 4)
     exit: in production behind a flag or staged rollout; monitoring in place; docs updated
Buffer: about 4–6 eng-days, held on the critical path in week 4
Cut order: decided with the manager up front (for example: second feature's slice, then any
  stretch items in the top feature)
Checkpoint: end of week 1. If M1 is late by more than 2 days, cut the next item now, not in week 4
```

### Option 2: fixed scope, move the date

```
Goal: Ship A, B, C | Fixed: scope, team | Flexes: date
Forecast: 8–11 weeks, likely 9 (basis: 75 eng-days + ~15% release work, ÷ ~1.6–1.7 effective engineers)
Sequence: riskiest feature first, so a re-forecast happens early. Each feature releases on its
  own when it's done, rather than all at the end
Checkpoints: after each feature ships, compare actual against estimate and re-forecast the remaining dates
```

### Option 3: add people

I'd only plan this if named engineers who already know the system are available. Then I'd plan against their actual availability, not an assumed headcount.

## Top risks, whichever option is chosen

| Risk | L/I | Mitigation | Trigger | Owner |
|---|---|---|---|---|
| People treat the plan as all three in 4 weeks even though it isn't | H/H | Get the trade-off decided in writing before work starts | Status reports still say "A, B, C on track" | Manager |
| Estimates are too low | M/H | Review the basis; hold explicit buffer; checkpoint at week 1 | M1 late by more than 2 days | Tech lead |
| Release work is crowded into the last days | M/M | Make rollout and rollback a milestone with its own exit criteria | No staging deploy by the start of week 4 | Engineers |

## Bottom line

I'd recommend option 1. Keep the date and the team, rank A, B and C by value, and ship the top releasable scope with a cut order agreed in advance. The alternatives are option 2, about 9 weeks for everything, or a smaller version of each feature (option 4). Tell me which way the manager goes and the priority order, and I'll turn the matching outline into a full plan. Nothing here is a commitment until the manager has chosen.
