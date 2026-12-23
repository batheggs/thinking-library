# Dense Interface Evaluation Playbook

## 1. Build a realistic comparison set

Use the same data for every design variant. Include at least:

- one simple record;
- one record with several products or subitems;
- one with long names and large numeric values;
- one exception or missing-business-data state;
- several adjacent expanded groups;
- the largest credible record.

Do not judge variants with different examples; data differences contaminate the visual comparison.

## 2. Write the reading chain

Complete this sentence:

> To complete this task, the user identifies ___, verifies ___ against ___, then inspects ___ only when needed.

For every visible field, label it primary, secondary, action, or technical. Challenge fields without a clear task role.

## 3. Trace the gaze route

For each task, mark:

- first fixation;
- next three required fixations;
- longest required horizontal and vertical jump;
- return landmark after reading a remote field;
- repeated comparison axis.

Flag any route that crosses large unrelated whitespace or repeatedly traverses actions and status decorations.

## 4. Audit the salience landscape

Squint or blur the page mentally and ask:

- Which blocks remain visible first?
- Are they task-relevant?
- Is there one stable anchor per semantic group?
- Do exception colors remain exceptional?
- Does the page become flat because everything has equal contrast?
- Does it become noisy because everything is emphasized?

## 5. Audit grouping and ownership

Without reading text, check whether users can tell:

- where one record ends and the next begins;
- which summary owns which product rows;
- which aggregate row owns expanded children;
- whether multiple open groups remain distinct;
- whether spacing within groups is smaller than spacing between groups.

## 6. Audit comparison infrastructure

Check:

- stable text and numeric axes;
- right alignment and tabular numerals for quantities and amounts;
- consistent units and decimal precision;
- column continuity through expanded rows;
- content-aware width caps;
- no flex spacer separating values that must be compared together.

## 7. Audit interaction boundaries

Test single click, double click, keyboard activation, selection, Shift selection, links, buttons, menus, and nested rows. Confirm one action cannot accidentally trigger another through event propagation. Confirm expansion feedback is immediate and full content remains accessible without repeated continuation clicks.

## 8. Test spatial stability

Compare before and after:

- filter changes;
- refresh or live update;
- expand and collapse;
- status changes;
- missing optional fields;
- viewport widths.

Record any semantic field that jumps position or changes visual role.

Also test 200% zoom, keyboard-only use, visible focus, contrast, color-independent states, screen-reader structure, and any supported right-to-left or alternate reading direction.

## 9. Ask perceptual questions, not taste questions

Prefer:

- “第一眼落在哪里？”
- “看完数量后，靠什么找到下一条？”
- “核对客户、数量和金额时，眼睛跨了多远？”
- “不读字，能看出展开内容属于哪一行吗？”
- “哪一块最抢眼？它值得吗？”

Avoid only asking “好不好看？” or “喜欢 A 还是 B？”. Record the reason behind the preference and promote the mechanism, not the chosen surface style.

Whenever practical, compare at least one behavioral measure: search time, verification error rate, time to regain position after expansion, task completion, or misclick rate.

## 10. Acceptance evidence

The final specification should state:

- task-specific field order;
- anchor and salience limits;
- grouping and spacing rules;
- column alignment and width behavior;
- expansion ownership and complete-access behavior;
- preserved business calculations and interactions;
- realistic data cases and viewport widths;
- performance feedback threshold for heavy expansion;
- explicit project-specific choices that must not be generalized.
- accessibility conditions and at least one behavioral success measure when feasible.
