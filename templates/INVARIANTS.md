# <Project title>: Invariants

Rules no change may break. Spec-review blocks on a violation; tech-lead escalates one to a human.
Write each as a checkable statement plus the most likely way it gets broken.

<!--
Example:

## Refunds never exceed the charge
The total refunded on an order is at most the amount captured.
Likely break: a partial refund that checks only its own amount, not the running total.
-->
