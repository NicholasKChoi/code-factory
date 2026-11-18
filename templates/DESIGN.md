# <milestone id>: Technical design

<!-- Written by the designer, approved by the owner before planning. It is loaded by the planner,
     every ticket author, spec-gate, the implementer, and review: prefer tables to prose. Decide shapes,
     seams, and behavior rules, not implementations. -->

## Summary

<!-- Two or three sentences: how the milestone's exit criteria will be met in code. -->

## Modules

| module (path) | owns | public functions or exports | used by |
|---------------|------|-----------------------------|---------|

## Contracts

<!-- Every name more than one ticket or a caller outside the milestone will depend on: types, fields,
     endpoints, request and response shapes, error formats, config keys, function signatures. Exact
     names. Tickets copy these; they do not rename them. For each new or changed contract, list every
     caller or launch site, the inputs each has, and the rule for any input a caller lacks. -->

## Criteria map

<!-- One row per `code` exit criterion. Each contract has exactly one owning module. The planner
     splits outlines along this table. -->

| criterion | lands in (files) | owning module | contracts it defines | how it is tested (level, harness, fixture) |
|-----------|------------------|---------------|----------------------|--------------------------------------------|

## Layouts

<!-- Every new file or directory, and the shape of each data file or fixture (one sample row or
     object). -->

## Behavior rules

<!-- For each operation of an engine, state machine, or pipeline: ordering, conflicts, repeats, no
     valid target, pause/cancel/failure, and for each name-addressed target what can already be there
     (nothing, same kind, different kind, stale leftover, concurrent occupant, two-form name). For a
     UI: what each state visibly changes, invalid input per control, keyboard behavior. One row per
     case. Tickets copy these; they never invent one. -->

| operation | case | rule |
|-----------|------|------|

## Data flow

<!-- Mermaid flowchart when data crosses modules or components; otherwise one sentence. -->

## Extension points

<!-- For each later milestone, out-of-scope item, or owner-named future direction this milestone's
     code would sit under: what must stay possible, and the seam that keeps it additive (an options
     argument, an open enum, a per-step function). Do not build the extension. -->

| future direction | seam that keeps it additive |
|------------------|-----------------------------|

## Defaults

<!-- Choices the doc settled that the owner might want to see: one line each, what was picked and the
     alternative given up. Approved with the design; a reply that overturns one moves it to Owner
     decisions. -->

## Owner decisions

<!-- Only choices the doc leaves open, each with a recommended option. Removed once answered; the
     answer is written into the section it affects. -->

## Left to tickets

<!-- Choices a single ticket can make without affecting another ticket or an observable result. -->
