# Visual Cognition Principles for Dense Interfaces

Use these principles as causal hypotheses to test, not as style recipes.

## Attention has multiple guides

Visual search is guided by task goals, bottom-up salience, scene structure, selection history, and learned value. A design can therefore fail even when its contrast is technically sufficient: the strongest visual element may conflict with the user's goal, or the page may lack a learned structural cue.

Design implication: put the strongest stable cue on a semantically useful structure. Reserve exceptional salience for states that truly demand action.

Primary overview: [Five Factors that Guide Attention in Visual Search](https://pmc.ncbi.nlm.nih.gov/articles/PMC9879335/).

## Peripheral vision is compressed and vulnerable to crowding

Outside the current fixation, nearby similar items are not represented as a crisp inventory. Their features can be pooled or confused, especially when spacing is small and grouping is ambiguous.

Design implication: users should be able to perceive group shape and likely target location before reading every label. Separate groups, not every cell; keep key comparison fields aligned; avoid placing many equally salient controls beside primary data.

Evidence:

- [A Summary-Statistic Representation in Peripheral Vision Explains Visual Crowding](https://pmc.ncbi.nlm.nih.gov/articles/PMC2923917/)
- [Investigating Visual Crowding of Objects in Complex Real-World Scenes](https://pmc.ncbi.nlm.nih.gov/articles/PMC8822316/)
- [Individual Differences in Crowding Predict Visual Search Performance](https://pmc.ncbi.nlm.nih.gov/articles/PMC8164367/)

## Grouping and attention interact

Proximity, similarity, common region, connection, and continuation influence which elements become one perceptual object. Attention is then distributed partly according to those object boundaries.

Design implication: whitespace is relational, not merely decorative. Use smaller spacing within a group than between groups, inherit columns across hierarchy, and attach expanded content to its parent.

Evidence:

- [Attentional Modulation of Perceptual Grouping](https://pmc.ncbi.nlm.nih.gov/articles/PMC6871716/)
- [Object Attention and Perceptual Organization](https://pmc.ncbi.nlm.nih.gov/articles/PMC4873047/)

## Stable layouts become search memory

Repeated spatial and temporal regularities guide attention. People learn where relevant information usually appears and can orient toward it before fully re-reading the page.

Design implication: stable column positions and local landmarks act as external memory. Avoid gratuitous reordering between states. Insert detail in place or preserve a visible parent reference.

Evidence:

- [Global Scene Layout Modulates Contextual Learning in Change Detection](https://pubmed.ncbi.nlm.nih.gov/24575065/)
- [Right Place, Right Time: Spatiotemporal Predictions Guide Attention in Dynamic Visual Search](https://pmc.ncbi.nlm.nih.gov/articles/PMC8920297/)
- [Memory Shapes Visual Search Strategies in Large-Scale Environments](https://pmc.ncbi.nlm.nih.gov/articles/PMC5847537/)

## Clutter is task-dependent

Clutter is not equivalent to item count. The same display may be easy for one task and difficult for another, depending on target similarity, grouping, user knowledge, and where relevant information lies.

Design implication: do not optimize for blankness. Remove competing structure and unnecessary travel while retaining the information required for verification.

Evidence:

- [Display Clutter: A Review of Definitions and Measurement Techniques](https://pubmed.ncbi.nlm.nih.gov/25790571/)
- [Toward an Integrated Measure of Visual Clutter in Real-World Scenes](https://pubmed.ncbi.nlm.nih.gov/29099336/)

## A visual anchor is a navigation device

A local anchor gives the gaze a repeatable place to land and helps the user regain orientation after a long saccade or interruption. It works through stable contrast and structure, not darkness alone.

Possible anchors include a restrained header band, a consistent first column, a strong semantic label, a common-region boundary, or a persistent parent row. Choose the least forceful anchor that survives realistic density.

## Alignment externalizes comparison

When repeated values share axes, the page carries part of the comparison burden. Users do not need to remember a value while searching for its counterpart.

Conditional implementation defaults:

- text begins on stable left axes for left-to-right reading contexts;
- quantities and amounts end on stable right axes when magnitude comparison matters; numeric identifiers remain labels;
- tabular numerals stabilize digit widths;
- units remain adjacent and consistently formatted;
- summary and detail reuse the same semantic column order;
- mixed units are not visually or mathematically merged without a business rule.

## Use a salience budget

Allocate contrast intentionally:

1. task entry and true exceptions;
2. one local structural landmark per group;
3. primary verification values;
4. secondary metadata;
5. routine actions.

When several elements compete at levels 1–2, lower the least task-relevant one instead of adding another highlight.

## Accessibility tests the structure, not a separate skin

If the hierarchy disappears at 200% zoom, under keyboard focus, without color, or through screen-reader reading order, it was partly encoded in presentation rather than meaning. Verify contrast, focus visibility, non-color status cues, semantic table and hierarchy relationships, and reading-direction assumptions.
