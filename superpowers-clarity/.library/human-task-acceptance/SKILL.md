---
name: human-task-acceptance
description: Design and validate task completion through a user interface without relying on implementation knowledge. Use for new or changed user workflows, confusing screens, unclear next steps, or repeated UX failures despite passing functional tests. Distinguish business decisions from system work; trace entry, action, outcome, and recovery. Not for backend-only work, branding alone, or replacing established expert workflows with generic simplicity.
---

# Human Task Acceptance

Judge whether the intended user can finish the job with the information and controls actually available. The user may know their business well without knowing the implementation.

## Scope and preparation

- Read applicable project interaction rules, the user's accepted behavior, and protected workflows. Project facts and permissions remain authoritative.
- When a user term has more than one plausible meaning (e.g. "font" = field label vs value; "N per page" = exact vs maximum), confirm it back with a small picture or example before building.
- For a UI built from an approved design, the acceptance record shows the approved design, the real page, and the side-by-side (plus pixel diff when produced), with the interaction-state checklist; the owner judges these images, not a "done" report.
- State the task in the user's words: actor and relevant business knowledge, starting situation, desired result, and environment. Do not define the task by database entities, API names, or the existing menu structure.
- Reuse an existing accepted design or task record. Do not create an extra approval ceremony. For a small edit, a short before/after task note is sufficient; scale evidence to the changed behavior.
- Investigate implementation as needed for delivery, but separate that knowledge from the later interface-only evaluation.

## Design the complete task

Trace: entry → recognition/evidence → decision or input → action → observable result → failure/recovery when relevant.

For each required user intervention, answer:
- What business judgement or missing input does the user supply?
- Is the necessary evidence present and recognizable?
- Can this actor perform the action with their actual permissions?
- How will they know it succeeded, is pending, or failed?

Mechanical reading, bounded retries, and waiting normally belong to the system. Durable blockers remain visible as system status with a real resolution path; removing a task from a queue does not resolve it. Do not automatically retry uncertain external writes or change domain rules.

A handoff is real only when the responsible role, usable destination, and next action exist. The current user may also be the administrator. “Contact an administrator” and “check configuration” are not substitutes for an unfinished flow.

When the user is confused, inspect task boundaries, information needed for the decision, ownership, and the next action before editing labels or adding explanations. Fold technical detail only after ensuring the necessary task is still discoverable. Keep errors, material consequences, and verification data available at the decision point.

Preserve expert efficiency: do not impose universal click, word, field, or screen limits. Required business complexity, keyboard flows, and dense comparisons can be appropriate. Simplification must not remove capabilities or add ceremonial confirmations.

## Evaluate without coaching

For a changed primary flow, use realistic relevant states, not only the empty or successful screen. Include the error or pending state that this change can produce, plus the user's actual permissions and environment.

Run an interface-only attempt before using implementation shortcuts:
1. Give the evaluator only the task, necessary business background, starting page, and permitted actions. Credentials stay in the approved secure mechanism.
2. Do not provide intended clicks, element selectors, internal state names, known defects, or the proposed fix. Browser accessibility information is legitimate UI evidence; code, hidden state, and API calls are not substitutes for discovering the flow.
3. Record the actual path, guesses, backtracking, unexplained labels, and the point of success or failure. If help is needed, retain that failure evidence instead of calling the helped attempt a pass.
4. After recording the attempt, inspect implementation to diagnose and fix the cause. Recheck the failed task and affected neighboring behavior, not every unrelated workflow.

Use an independent evaluator when the task warrants it and delegation is authorized. Do not inherit design discussion into an allegedly uninformed review. If only the implementer evaluates, label it a self-check; if the environment cannot exercise the operation, label that part unverified. AI evaluation is a useful screening step, not evidence of a human participant's experience.

Do not manufacture a pass by giving the evaluator more instructions. Do not require the owner to run routine acceptance steps the agent can perform. Request owner input only for unresolved business preference or required authorization.

## Decision and evidence

Do not call a primary task usable when it requires:
- invisible implementation knowledge to choose the action;
- evidence the screen does not provide;
- an absent or inaccessible completion/recovery path;
- manual work that only compensates for a missing system mechanism;
- hiding required work behind an apparently empty queue;
- interpreting an unverified, stale, or blocked state as success.

Record only meaningful evidence: task, actor/environment/version, actual UI path, observed outcome, remaining blocker, and evidence link if available. Separate code/tests, UI self-check, independent AI review, actual user feedback, and deployment. A screenshot proves appearance, not the whole workflow.

When constrained by deployment or authorization, complete the permitted work and report the concrete limitation. Do not change permissions, external data, or scope merely to obtain a passing result.

Preserve the smallest regression that catches the demonstrated failure (behavioral test, task scenario, or before/after evidence). Do not add brittle tests that merely match explanatory wording or count controls. Stop when the agreed tasks work with the required evidence; flag unrelated opportunities separately.
