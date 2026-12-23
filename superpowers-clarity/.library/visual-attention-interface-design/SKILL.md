---
name: visual-attention-interface-design
description: Design or review information-dense business interfaces using visual attention, scan paths, local anchors, perceptual grouping, alignment, clutter control, spatial memory, and hierarchical expansion. Use when the request concerns finding, comparing, verifying, relocating, or understanding ownership in dense operational data, especially when a page feels scattered, tiring, too wide, flat, or unclear after expansion. Do not use for brand-only, illustration, marketing-page aesthetics, or backend performance work without a perceptual interface problem.
---

# Visual Attention Interface Design

Design dense interfaces around how people find, compare, verify, and relocate information. Treat visual hierarchy as attention architecture, not decoration.

## Workflow

1. **Recover the real task.** Write the user's reading or verification chain in order. Separate primary verification fields, secondary trace fields, actions, and technical-only fields. Do not infer business priority from database order.
2. **Inspect realistic density.** Use several representative records, including multi-item, long-label, exception, and expanded states. Compare variants with the same data.
3. **Map the scan path.** Mark the intended first fixation, repeated comparison axes, longest horizontal jumps, and where the gaze can rest and return. Diagnose “looks strange” in terms of task, distance, grouping, alignment, crowding, or competing salience before changing decoration.
4. **Build a compact information cluster.** Keep fields used in one decision within a short visual path. Leave unused width after the cluster. Avoid `space-between`, opposing floats, and full-width cards that insert empty space between related fields.
5. **Assign a salience budget.** Give each semantic group one stable local anchor. Use contrast, weight, region, or boundary deliberately; do not assume a dark header is always correct. Keep secondary metadata and routine actions quieter.
6. **Create comparison infrastructure.** Reuse stable columns. For quantities and amounts that users compare by magnitude, prefer right alignment and tabular numerals; treat numeric identifiers as labels. Keep units and decimal behavior stable. Define content-aware min/max widths and preserve column semantics across summary, aggregate, and detail rows.
7. **Express ownership through grouping.** Use proximity, common region, shared alignment, light connection, and group spacing so a child is visibly owned by its parent. Do not rely on decorative color alone.
8. **Reveal hierarchy in place when the detail remains part of the same comparison task.** Insert that detail inside the parent's structure and inherit its columns. Use a drawer or detail page for an independent complex task only when it preserves clear source context. Distinguish product-level and document-level targets. “Expand all” must yield a complete accessible result; virtualization may optimize rendering but must not create repeated “continue” decisions.
9. **Preserve spatial memory.** Keep semantic fields stable across refresh, filter, status, and expansion states. If movement is unavoidable, retain a parent anchor or provide immediate transition feedback.
10. **Validate with the user and independently.** Ask where the gaze first lands, where it rests after reading another field, and whether parent-child ownership is obvious without reading labels. Then test keyboard, selection, action-event boundaries, realistic widths, heavy data, 200% zoom, focus order, contrast, non-color status cues, and screen-reader semantics. When practical, compare search time, verification errors, relocation time, task completion, or misclick rate.

## Guardrails

- Never hide quantities, totals, error states, or other critical verification data merely to make the page cleaner.
- Never turn a successful project-specific color, field order, or interaction into a universal rule. Generalize the perceptual mechanism and revalidate the business priority.
- Do not display technical identifiers as fallback business content. Preserve them internally when they are needed for keys, links, or associations.
- Do not change calculations, aggregation keys, units, permissions, approval flows, or navigation semantics during a visual audit unless explicitly authorized.
- Treat one strong anchor per group as a default salience budget, not an invariant. Temporary critical exceptions may outrank it.
- Do not add multiple persistent high-contrast anchors inside one group without a task reason. If everything is strong, nothing is a landmark.
- Do not evaluate only an empty or idealized mockup. Dense interfaces must be judged with repeated realistic data and multiple simultaneous expansions.

## Reference Routing

- Read [references/visual-cognition-principles.md](references/visual-cognition-principles.md) when explaining why a layout feels scattered, choosing an anchor, or reasoning about distance, grouping, clutter, and spatial memory.
- Read [references/evaluation-playbook.md](references/evaluation-playbook.md) when auditing an existing page, comparing variants, or writing acceptance criteria.

## Deliverable

Return:

1. the task-centered reading chain;
2. the diagnosed attention failures with evidence;
3. the proposed hierarchy, cluster, anchor, columns, grouping, and expansion rules;
4. business behavior explicitly preserved;
5. realistic-data and interaction acceptance checks.
