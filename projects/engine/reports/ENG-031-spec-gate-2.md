# ENG-031 spec gate 2

Verdict: READY

Read at origin/main (95c4177) after `git fetch origin`. Re-spec 1 closes all five gaps from gate 1:

1. Checkouts table row (manage.md line 463, "every branch in the batch") is now in Scope, and the diff criterion allows it.
2. Base-only applies to update tasks only; new tasks wait for `integrated`, and step 1 is to say the Graph rule is unchanged. A criterion pins it.
3. Tech-lead's combined diff, no-commits-ahead check, flags, all-`low` check, hotspots, and stack check are specified for a base-only branch.
4. One marker, `**base** (open PR #<n>, not pushed)`, is fixed verbatim and checked in both files.
5. The recorded-head fill (existing "Recorded PR head" paragraph is inside the Batch gate section, so the diff criterion holds) and the unsettled-tip outcome (task stays unbatched) are stated.

Spot-checks passed. The quoted statements exist at the base: manage.md lines 463, 668, 755, and tech-lead's description and Load items 2 and 3. The grep terms find only those. `checkout.sh scratch` fetches a listed branch from its task checkout, else `origin/<branch>`, so a base-only branch whose tip equals its PR head resolves even when its checkout is gone. Risk `high` is correct (control loop, order of operations, Rules-agree invariant). No tests depend on this prose.

## Notes (non-blocking)

- Two update tasks resting on different base-only branches (a fork below the batch) is not covered; the tech-lead stack check (base-only tip must be an ancestor of the member above it) fails it and asks for linearizing, which is acceptable.
- Criterion 1 and 2 are prose-review checks; fine for a prose-only ticket.
