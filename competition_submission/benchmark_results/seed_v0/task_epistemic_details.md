# Task Epistemic Details

## Task: `auto_causal_disentanglement_00485b1e`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
At a cognitive level, this task isolates three intertwined abilities:

1. Causal reasoning in the presence of confounders. The grid presents multiple candidate 'explanatory' structures: large rectangles, multiple colors, varying positions. Only a single, small L-shaped corner actually controls the output; the rest are spurious. To succeed, a solver must infer that across training examples, the shapes and positions of large rectangles vary freely, yet the upper-left output pattern is perfectly predicted by just one consistent feature: the unique isolated L-corner's color and orientation. This is an instance of causal disentanglement: separating the variable that truly generates the effect from variables that merely co-occur visually.

2. Selective attention and executive inhibition. The distractor rectangles are designed to be visually dominant—large solid blocks of color—while the causal feature is a tiny, partially embedded 3-cell motif. A naive perceptual system will attend to and attempt to explain the output in terms of these salient rectangles. The task requires executive inhibition: suppress attention to the large but irrelevant structures in favor of the small, structurally distinctive pattern.

3. Figure/ground segregation. The seed motif is defined not only by its nonzero cells but also by their relationship to surrounding absence (zeros). It must be recognized as a coherent 'figure' against the ground: exactly three same-color cells in a 2x2 window, isolated from any other nonzero neighbors. Solving the task requires parsing the grid into meaningful figures vs. ground, and distinguishing the small, isolated L-shape from the background and from larger shapes whose connectivity and local statistics differ.

Overall, the task tests whether a system can infer that the structural role of a pattern (isolated 3-cell corner) is what matters causally, not raw salience or frequency, and then exploit that insight to ignore irrelevant complexity.

### Epistemic Chain of Custody
Across the three training pairs, the following facts hold:

- The output pattern is always a 3-cell L-shape, located in the top-left 2x2 block, with some color k and one of four orientations.
- The input always contains exactly one isolated 3-cell L-corner (same color k, same orientation) somewhere in the grid, surrounded locally by zeros, plus several large, fully filled rectangles of other colors that vary in size, position, and color, and cannot form an isolated 3-cell L-corner.

Over the training distribution, seed color and orientation are perfectly correlated with output color and orientation, while seed location and all distractor properties are uncorrelated with the output. Any rule that ties the output to distractor size, color, or position is inconsistent with at least one training example.

Because the generator is defined so that the output Y is a deterministic function of the seed S alone (Y = f(S)), and distractors D are sampled independently after S, we have P(Y | S, D) = P(Y | S). Thus I(Y; D | S) = 0. Any solver whose output depends on D will, by construction, fail on some grids where D is resampled while S is held fixed.

Moreover, the defining property of the seed involves local geometry and adjacency—three same-color cells in a 2x2 block, with no other nonzero 4-neighbors. This cannot be inferred from coarse global statistics like color histograms or bounding boxes; a solver must explicitly inspect local windows, segment figures from ground, and identify the unique isolated L-corner. Simple shortcuts such as 'use the rarest color' or 'use the largest object' are broken by design: in the test grid, for example, the rarest color is not the seed color, and the largest rectangles are irrelevant to the output.

Therefore, any method that aims to generalize across instances of this generator must (1) detect and segment the isolated L-corner amid distractors, (2) inhibit spurious associations with large salient shapes, and (3) map the figure's intrinsic properties (color, orientation) to the canonical output. This ensures the exercise of causal reasoning, selective attention, and figure/ground segregation, rather than mere rote pattern replay.

---

## Task: `auto_causal_disentanglement_04f4e548`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to evaluate an agent’s ability to perform causal disentanglement under strong perceptual distraction.

The input grids contain large, colorful shapes that strongly attract bottom-up attention. These “objects” are big, coherent, and visually salient, matching the kinds of features that many pattern-recognition systems latch onto. However, these shapes are causally irrelevant to the transformation: they have no systematic relation to the output.

Instead, the true causal mechanism is hidden in a subtle, globally defined property: the identity and positions of the unique color that appears exactly twice. This color is not visually dominant; it occupies only two pixels. Using only those two pixels, the output is formed by drawing a fixed L-shaped connection between them.

To solve the task, an agent must inhibit the natural inclination to explain the output in terms of the large, colorful rectangles, and must selectively attend to a sparse, distributed pattern (the doubleton color) that is not strongly emphasized perceptually. The agent must perform global counting/reasoning over the grid to identify the unique doubleton color and infer the causal process that takes these two occurrences and deterministically constructs the L-shaped path in the output.

The task therefore operationalizes causal reasoning, executive control and inhibition, and figure/ground segregation. By forcing a choice between highly salient non-causal features and subtle yet truly causal features, it probes a core component of general intelligence: the ability to identify and track causal structure beyond superficial correlational regularities.

### Epistemic Chain of Custody
1. Formal definition of the causal mechanism.
The generator first samples a non-zero color k and two distinct coordinates p, q in the grid. The output is then fully determined by these values: the grid with zeros everywhere except for the L-shaped path between p and q painted with color k. No other aspect of the grid (no other colors, shapes, or statistics) plays any role in determining the output. Thus, the function from input to output is extensionally a function of only the “doubleton tuple” (k, p, q).

2. Formal generation of distractors.
After (k, p, q) and the output are fixed, the generator adds several non-overlapping rectangles of colors in {1,…,9} \ {k}, each of area at least 3, and optionally a few single-pixel noise cells, again from colors not equal to k. These cells never overwrite p or q. Randomness in choice of colors, rectangle sizes, and positions is independent of the output. This guarantees that the doubleton color k occurs exactly twice in the input and every other non-zero color occurs either once or at least three times.

3. Zero mutual information between distractors and output.
Because the output depends only on (k, p, q) and distractors are added by an independent random process that does not read or modify (k, p, q), the conditional distribution of distractors given (k, p, q) is independent of the output. Any apparent patterns between distractors and outputs in a small training set are therefore spurious and not supported by the data-generating process.

4. Necessity of using the doubleton-based causal feature.
Any candidate solver that does not effectively compute the mapping “identify the unique color that appears exactly twice, extract its two coordinates, and draw an L-shaped path of that color connecting them” must either ignore the identity or positions of the doubleton color, rely on some property of the distractors (e.g., largest rectangle, most frequent color, topmost object), or use an ad hoc pattern that only fits a finite subset of distractor configurations. Because the generator can produce many instances with the same (k, p, q) but different distractor layouts, all such non-doubleton-based strategies will disagree with the ground truth on some generated inputs. The held-out test example, with new distractor configuration and new doubleton color and positions, specifically breaks simple salient heuristics.

5. Impossibility of pure memorization on this task family.
Memorizing input-output pairs does not scale to new instances sampled from the same generator, because the distractor patterns and the causal color/positions vary combinatorially. A solver that generalizes correctly from the three training examples to the held-out test must have induced a rule that maps the abstract pattern “unique doubleton color → L-path between its occurrences” rather than memorizing particular shapes.

6. Non-bypassability by narrow local pattern matching.
The critical information (the doubleton property) is global, abstract, and disentangled from distractors. Local texture-based or patch-based pattern matching cannot, in general, distinguish the unique doubleton color from other colors that appear in large patches, nor can it reconstruct the L-path deterministically, because the direction and length of the L-path depend on the relative positions of the two doubleton cells, which may be far apart and arbitrarily oriented. Any successful strategy must integrate information across the whole grid and implement a structured, causal transformation based on the doubleton.

---

## Task: `auto_causal_disentanglement_07bae3a3`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task probes causal reasoning under conditions where the perceptually most salient parts of the scene are in fact causally irrelevant to the output. The grid is divided into a distractor region filled with large, colorful shapes and a signal region containing only a sparse pattern of color-1 cells. The output depends solely on which rows contain at least one signal cell and is completely insensitive to the sizes, colors, and arrangements of the distractor shapes.

To solve the task, a system must selectively attend to the subtle signal pattern while actively inhibiting the influence of the more visually prominent distractors. This embodies the cognitive capacity for figure/ground segregation: the true figure is the distribution of color-1 cells across rows, while the colorful rectangles and bars are ground with respect to the causal relationship being learned. The learner must discover that the only stable law linking inputs to outputs is the row-wise presence of color 1, not any property of the distractor region.

This setup mirrors real-world cognitive challenges in which salient but irrelevant events compete with subtle but causally efficacious signals. An AGI that overfits to salience or spurious correlations will misattribute causal power to the distractors. Only a system that can separate causal structure from nuisance variation—by testing which aspects of the input systematically change the output—will generalize correctly to new instances generated by the same process.

### Epistemic Chain of Custody
The generator defines four random variables: D (distractor pattern in the left region), S (signal pattern of color-1 cells in the right region), X (the observed input grid), and Y (the output grid). The generation process is as follows: (1) sample grid dimensions; (2) sample a signal pattern S by choosing several rows and placing one or more color-1 cells in the right region; (3) independently sample a distractor pattern D by placing large rectangles or bars of colors 2-9 in the left region; (4) construct X by combining D and S in disjoint column ranges; (5) compute Y by marking each row with a 1 in the output column iff that row in X contains at least one color-1 cell.

Because S and D are sampled independently and occupy non-overlapping column sets, they are independent random variables. The output Y is a deterministic function of S alone: it depends only on which rows contain color-1 cells and is unchanged by any modification to D. Formally, P(Y | D, S) = P(Y | S) and P(Y | D) = P(Y), so the mutual information I(D; Y) is exactly zero. Conversely, Y is sensitive to changes in S: altering which rows contain color-1 cells necessarily alters Y, so I(S; Y) > 0.

This means no rule that bases predictions on the distractor region alone can reliably succeed across the generator's support. For any fixed distractor pattern d, the generator allows many different signal patterns S that yield different outputs Y, all co-occurring with the same d. Therefore, any predictor that ties Y to D will be contradicted on other samples. Likewise, memorizing whole input grids or a small library of local patches cannot generalize: the number of possible S and D patterns is combinatorial in grid size, so three training examples cover only a vanishing fraction of the support.

To perform well on unseen test inputs from this generator, a solver must infer the abstract rule that the output encodes the row-wise presence of color 1 and that all other colors and shapes are causally irrelevant. This requires a genuine form of causal disentanglement: the system must separate the latent variable encoding signal-row membership from the latent variables encoding distractor geometry and color, and must direct its predictions solely by the former. This cannot be bypassed by superficial pattern-matching on salient shapes because those shapes are, by construction, in stochastic and causal disconnection from the output.

---

## Task: `auto_causal_disentanglement_0ae56eb3`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task measures the system's ability to perform executive inhibition. The agent must ignore salient, high-entropy distractors (large colorful shapes) that have zero mutual information with the target, and instead focus on subtle relational features (Manhattan distance between two specific pixels). This distinguishes causal reasoning from heuristic pattern matching.

### Epistemic Chain of Custody
The distractors are generated independently of the causal logic. In Train 1 and 3, even distances produce the same Cross pattern despite totally different distractor shapes (Block vs L-shape). In Train 2 and the Test, odd distances produce the Square pattern. The agent cannot solve the Test case without identifying that only the color-1 pixels are relevant, calculating their distance parity, and mapping that parity bit to the correct 3x3 template.

---

## Task: `auto_causal_disentanglement_1067e171`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal disentanglement under conditions where perceptual salience conflicts with causal relevance.

The grid explicitly juxtaposes large, colorful rectangles that are strongly attention-grabbing but causally irrelevant for determining the output, with a small, low-salience cluster that is the true source of the output.

A system that simply follows salience or superficial pattern-matching will tend to focus on the large rectangles and search for a mapping from those structures to the output. In contrast, a system that performs causal reasoning must:
1. Hypothesize candidate causes for the transformation from input to output.
2. Test invariance of these hypotheses across examples: the large rectangles vary unpredictably across training cases while the outputs do not track them, whereas the rare small cluster is always closely mirrored by the output, up to cropping.
3. Suppress misleading correlations: the distractor rectangles are placed in arbitrary positions with arbitrary colors and sizes, making them extremely tempting as explanations; the system must actively inhibit attention to those structures once they are recognized as non-predictive.
4. Reconstruct the hidden mechanism: the system must infer that the operation involves a global property (rarest color) rather than a local property (e.g., shape, adjacency, position). This requires integrating information over the entire grid and then applying a geometric operation (bounding box crop) conditioned on that abstract property.

Cognitively, the task targets selective attention, executive inhibition, figure/ground segregation, and causal reasoning. A purely correlational learner tuned to short-range pixel statistics or frequent patterns is unlikely to converge on the correct rule, because the rule is specifically tied to a rarity-based global statistic that runs counter to local frequency and visual dominance. This pulls the learner toward a more causal, mechanism-oriented representation.

### Epistemic Chain of Custody
The epistemic chain of custody here describes why, given the geometry of the generator, a solver must effectively exercise causal-disentanglement skills to solve the task, and why simple memorization or narrow pattern-matching is not a viable strategy in principle.

1. Formal dependency of the output:
By construction, for every generated input grid G, the output G' satisfies: G' = T(G) = CropBoundingBox(RarestColorCluster(G)), where RarestColorCluster(G) returns the set of cells whose color has minimal non-zero frequency, and CropBoundingBox restricts the grid to the minimal axis-aligned bounding box and zeroes everything else. Importantly, G' is a deterministic function only of the rarest color and its cell positions.

2. Independence of distractors from the output:
The generator guarantees that the core (rarest-color cluster) is chosen and fixed first, and the output is logically determined once the core is fixed. Distractors are sampled after core creation and are constrained only by not overwriting any core cell, not using the core color, and having sufficiently large area. Therefore, conditioned on the core, the distribution over distractors does not depend on any property of the output. The large rectangles are epiphenomenal: they co-occur with the output but cannot influence it.

3. Uniqueness of the causal feature:
The generator enforces that exactly one color has the minimal positive count of cells, while all other non-zero colors occur in strictly more cells and are placed as large rectangles. No additional non-zero colors appear. Consequently, the property 'rarest non-zero color' uniquely singles out the causal cluster; there is no alternative non-zero color with equal rarity that could form a competing explanation.

4. Systematic destruction of spurious hypotheses:
Any hypothesis of the form 'The output is derived from the largest rectangle' or 'the leftmost shape' or 'the most frequent color' is systematically falsified by the training distribution: distractor rectangles change color, position, and size across training instances and never line up systematically with the output, whereas the causal cluster moves around the grid and changes its size slightly but always maps to the output via the same 'rarest-color bounding box' rule.

5. Why narrow pattern matching is insufficient in principle:
In the full generative family, the space of possible distractor layouts is combinatorially huge. For any fixed mapping that relies on particular distractor patterns, the generator can produce many grids that violate that mapping but preserve the same core/output relationship. Therefore, any strategy that memorizes particular global pixel configurations rather than the abstract rarest-color mechanism will fail to generalize across the generator's support.

6. Forced engagement of causal-disentanglement capacities:
The only stable feature that is present in all training instances, matches the output across all those instances, and is robust under arbitrary variation of distractors, is exactly: 'Find the globally rarest non-zero color and crop its bounding box.' Recognizing this requires global statistical reasoning, abstraction from local visual salience to higher-order rarity, and causal inference. Therefore, the geometric and probabilistic structure of the generator enforces that any general solution must engage the causal disentanglement skill the benchmark intends to measure.

---

## Task: `auto_causal_disentanglement_14da1c74`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal disentanglement: the ability to distinguish causally relevant structure from highly salient but irrelevant patterns.

At the cognitive level, solving this puzzle requires:

1. Causal reasoning

   The system must infer that the output is derived from a specific subset of grid cells (those forming the 1/2 anchor-path structure), not from the entire visual field. Because distractor shapes systematically vary while the mapping from the thin path to the cropped output remains consistent, the solver must treat the anchor-path as causally responsible and everything else as epiphenomenal.

2. Selective attention and executive inhibition

   The distractor structures are intentionally designed to be larger and more colorful than the causal structure. A system that uses naive salience heuristics ('the biggest bright shape must be important') will attend to the wrong elements. Efficient performance requires selecting the subtle 1 and 2 cells as targets of attention and actively inhibiting responses to the more striking but irrelevant 3–9 colored regions.

3. Figure/ground segregation

   The grid enforces a competition of interpretations: either treat the large colored rectangles as figures, or treat the faint path as the figure and everything else as ground. The correct interpretation can only be recovered by recognizing that the output isolates and re-presents the anchor-path structure, transforming it into a standalone figure.

Philosophically, the task encodes a minimal version of scientific causal inference: many patterns co-occur in the 'world' (the grid), but only some patterns systematically generate the observed outcomes (the outputs). A genuinely general intelligence is not just a pattern recognizer; it must be capable of counterfactual reasoning ('If the distractors changed, would the output change?') and of learning which dimensions of variation matter. Here, the only dimension that matters is the configuration of 1 and 2, and the construction guarantees that any variation in distractors is causally inert.

In this way, the task operationalizes causal disentanglement: the solver must discover the hidden causal mechanism (crop around 1/2 and binarize), despite misleading visual evidence.

### Epistemic Chain of Custody
The mapping from input to output is a deterministic function only of the cells with values 1 or 2. Formally, define C = {(r,c) | G[r][c] in {1,2}} for input grid G. The output is the minimal axis-aligned bounding box around C, with cells in {1,2} mapped to 1 and everything else mapped to 0.

The generator constructs each input in two phases: (A) it places two border anchors of color 1 and a connecting 4-connected path of cells of color 2, thus fixing C; (B) it injects distractor structures of colors 3–9 at random positions on cells that are currently 0, never overwriting cells in C. The output is conceptually determined by phase A alone and is invariant under any legal variation in phase B.

Hence, for any two inputs G and G' with the same configuration of 1/2 cells (so C(G) = C(G')), the outputs are identical, regardless of how the distractors differ. This guarantees that the distractors have zero mutual information with the output conditional on C; they are causally screened off.

To solve a new instance, an algorithm must identify C, compute its bounding box, and binarize that region. Distractors do not provide reliable cues about the bounding box or which structure to crop: they can appear inside or outside the bounding box, be larger or smaller than the path region, and vary arbitrarily in color and shape. Any heuristic based on salience, majority color, size of the largest blob, or overall non-zero extent fails across the support of the generator.

Therefore, successful generalization requires selective attention to cells of value 1 and 2 and active inhibition of information from 3–9. The solver must effectively discover the rule 'only 1 and 2 matter; crop them and binarize', abstracting away from all spurious regularities in the distractors.

Because the generator can produce many different anchor positions, path shapes, and distractor configurations, no finite lookup table or narrow pattern-matching strategy can scale across the task family. The only robust solution is to recover the underlying causal mechanism that maps the subtle anchor-path structure to the cropped output. This enforces the exercise of causal reasoning, selective attention, and figure/ground segregation.

---

## Task: `auto_causal_disentanglement_1a3de289`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task challenges the 'Salience Bias' inherent in both biological and artificial neural systems. In the presence of high-entropy, large-scale visual features (the distractors), the system must exercise executive inhibition to focus on low-saliency, sparse features (single pixels). It evaluates causal reasoning by requiring the agent to identify that the large structures have zero mutual information with the output mapping, effectively performing a 'causal intervention' in its internal logic to isolate the two-pixel vector relationship. True AGI must prioritize causal consistency over perceptual dominance.

### Epistemic Chain of Custody
The task is designed with a strict information bottleneck. The distractor structures vary in color, shape, and position across all training examples, while the output is consistently derived from the spatial vector between color 5 and color 9. Mathematically, the mutual information I(Output; Distractor) is 0, while I(Output; RelativeVector(5, 9)) = H(Output). Because the distractor varies across every available training dimension, any model relying on pattern matching the 'loudest' visual features will fail on the test set, as the test distractor presents a new combination of color and shape. Success proves the model has performed causal disentanglement by identifying the sparse, invariant causal mechanism amidst dense noise.

---

## Task: `auto_causal_disentanglement_21063713`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal disentanglement under strong perceptual distraction.

Human and AGI-level reasoning both require the ability to distinguish causes from merely correlated or salient features. In everyday cognition, large and vivid stimuli draw attention, but they are often epiphenomenal. Here, the large monochrome corner squares play exactly that role: they are visually dominant and systematically varied across examples but have no causal influence on the output.

To succeed, a solver must inhibit attention to salient distractors, identify a subtle causal regularity in a tiny 2x2 patch (three cells of one color and one of another), and infer a mapping from that micro-configuration to the 3x3 output. This is not reducible to simple color counts or bounding boxes; it requires reasoning about a specific local configuration and how its minority cell position maps to a structured shape.

Such a capacity is central for AGI. A general system will encounter cluttered environments where spurious correlations abound. Being able to systematically ignore salient but non-causal structures and instead recover the underlying causal micro-structure is necessary to avoid brittle, overfit behavior and to support robust generalization.

### Epistemic Chain of Custody
The generative process for this task family proceeds in two conceptually separate stages: causal code selection and distractor construction.

First, a 2x2 micro-code is chosen by selecting a majority color, a distinct minority color, and a minority-corner position. This fully determines the abstract causal variable C = (m, p). The 3x3 output O is then computed deterministically from C: the minority color m is used to draw one of four possible line or diagonal patterns, depending solely on the minority corner p. At this stage, the output is fixed.

Second, independent of (m, p) and O, the generator populates the rest of the grid with large, visually salient distractor blocks: monochrome rectangles (here, 3x3 corner squares) separated by zeros from the micro-code and from each other. Their colors and arrangements may vary across instances, subject only to the constraint that they never create another 2x2 all-non-zero block with a 3:1 color split. This ensures the micro-code is unique while leaving the distractor layout informationally independent of the output.

Formally, if C denotes the micro-code parameters and D denotes all distractor features, then O = f(C) for a fixed function f, and D is sampled from a distribution independent of C. Hence P(O | C, D) = P(O | C) and P(O | D) = P(O), so the mutual information between O and D is zero. Any decision rule that relies only on D—such as functions of the largest block, global color histograms, or other purely distractor-based statistics—cannot predict O better than chance over the family of instances generated by this process.

Therefore a solver that robustly succeeds on this task family must, at least implicitly, locate the unique 2x2 region with a 3:1 split of two non-zero colors, extract both the minority color and its corner position, and apply the correct mapping to the 3x3 output. This requires genuine causal disentanglement of the subtle micro-code from the salient but non-causal distractors and cannot be reduced to memorizing a finite set of example grids or to narrow pattern-matching over superficial visual features.

---

## Task: `auto_causal_disentanglement_22aa4b86`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task targets the 'Salience Bias'—the cognitive tendency to prioritize large, colorful, and complex patterns over small, muted, but causal ones. In ARC-like reasoning, an AGI must demonstrate executive inhibition: the ability to suppress attention to the 'Behemoth' distractor in the center. While the distractor has high perceptual complexity, it has zero mutual information with the output. Causal disentanglement is proven when the agent ignores the salient noise and identifies the subtle relative geometry of the Anchor and Pointer pixels.

### Epistemic Chain of Custody
The task is designed such that the central 6x6 block (D) varies significantly across all examples while the transformation rule remains invariant to its content. Formally, for any input I and output O, the conditional entropy H(O|D) = H(O), proving that D is information-theoretically irrelevant. The output is uniquely determined by the triple (A, P, S) where A is the position of color 5, P is the position of color 9, and S is the color of the pixel at A's northern neighbor. The relationship is f(A, P, S) -> O, where orientation(A, P) maps to shape and S maps to color. Memorization is impossible as the distractor and spatial locations of the anchor fluctuate, requiring the extraction of an abstract relative-geometric rule.

---

## Task: `auto_causal_disentanglement_23afbb49`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task evaluates the capacity for executive inhibition and selective attention. In high-dimensional reasoning, agents are often confronted with 'perceptual traps'—features that are visually dominant (large, high-contrast, colorful) but logically vacuous. To solve this, the agent must treat the salient shapes as background noise and identify the 'causal' signal: the relative coordinates of subtle, single-pixel anchors. This mimics real-world causal discovery where the actual mechanism is often hidden beneath layers of salient environmental distractors.

### Epistemic Chain of Custody
The geometric construction guarantees the necessity of disentanglement through three layers: 1. Information Deprivation: The colors and shapes of the large distractors have zero mutual information with the output color (as shown by the random shifting of distractor colors across train/test). 2. Structural Subtlety: The only invariant is the relative positioning of color-1 pixels, which occupy only 2% of the input grid. 3. Invariant Logic: The mapping from (Row-Aligned/Col-Aligned/Diagonal) to (Color 1/Color 2/Color 3) is the only hypothesis that survives all training examples. A solver relying on salient pattern matching (e.g., 'output the color of the square') will fail immediately.

---

## Task: `auto_causal_disentanglement_30afec2a`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal disentanglement in perception: the ability to separate causally relevant features from salient but irrelevant background structure.

At a cognitive level, three skills are engaged:

1. Causal reasoning about feature–outcome relationships.
   The agent must infer that 'being the rarest color in the entire grid' is what causes a region to be selected, rather than properties like being largest, centrally located, a particular digit value, or a particular orientation. The causal rule is abstract and global: the relevant variable is a count over the whole grid, not a simple local template.

2. Selective attention and executive inhibition.
   The distractor structures are deliberately made more salient: they occupy a large fraction of the cells, use multiple bright colors, and form big, coherent regions that are easy to latch onto. Solving the task requires inhibiting attention to these strong visual attractors and selectively attending to a much smaller, less visible 'rare-color' configuration. This mirrors the human ability to ignore loud but irrelevant stimuli when reasoning about subtle cues.

3. Figure/ground segregation under misleading salience.
   The 'figure' is not the most visually dominant structure. Instead, the figure is defined by a global statistical property (rarest color), while the ground consists of prominent but causally inert regions. The task explicitly misaligns perceptual salience and causal relevance, forcing the agent to construct a causal figure/ground decomposition rather than a purely perceptual one.

From an AGI perspective, such tasks are important because real‑world environments are full of distractors: large, frequent, and vivid events that correlate poorly with the outcomes we care about. Robust intelligence must be able to ignore these and track hidden but causally potent variables. In this task, any system that simply associates 'biggest shape' or 'brightest color' with the output will fail on new instances, whereas a system that identifies 'rarest color -> crop and isolate' will generalize.

Thus, this benchmark specifically targets the capacity to discover that a global counting property (rarest color) is the driver of the transformation, to suppress interfering salience from unrelated features, and to build an internal generative story: 'The generator first selects a rare color and structure, then adds random distractors that I must ignore.'

### Epistemic Chain of Custody
This section explains why, given the formal structure of the generator, a solver that generalizes must exercise the specified causal skill and cannot succeed through superficial pattern-matching alone.

1. Definition of the data-generating process.
   For each instance, the generator chooses a rare-color digit r in {1,...,9}, constructs a small connected set of 3–5 cells of color r at an arbitrary location, then fills all other cells with distractor colors from {1,...,9} \ {r}, ensuring each distractor color appears at least f(r)+1 times. This guarantees f(r) < f(d) for every distractor color d. Finally, it outputs O using the 'rarest color crop' rule.

   The choice of r varies across examples, the shape and location of its component vary, and the distractor field (colors, placements, shapes) is sampled independently of the output, subject only to not using color r.

2. Output depends only on the rare-color structure.
   There exists a function F such that for any full grid G, O = F(G) = F(S_r), where S_r is the set of rare-color cells; the distractor field is irrelevant. If we hold S_r fixed and resample all distractors, the output is identical: for all S_r and all D1, D2, F(S_r, D1) = F(S_r, D2). Thus the conditional distribution P(O | S_r, D) is a point mass, and the mutual information I(O; D) is zero.

3. Why local pattern-matching is insufficient.
   Purely local heuristics like 'take the largest component', 'take the leftmost region', or 'take a fixed color' fail under this generator. The largest components are usually distractors, the rare-color component can appear anywhere, and the identity of the rare color changes between examples. As grid size, rare-color choice, and distractor patterns vary combinatorially, any fixed local template or fixed-color strategy will fail on a non-negligible fraction of new instances.

4. Necessity of global counting (causal feature identification).
   To reliably identify the relevant color across examples, the solver must compute or approximate the global frequencies f(c) of each non-zero color and determine r as the argmin of these counts, with tie-breaking by smallest digit. This is inherently a global operation; no bounded-radius local filter can distinguish the rarest color without aggregating information across the entire grid. Once r is identified, the solver must compute the bounding box of all cells of color r and construct a new grid with that bounding box in which only r is preserved and all other values are set to 0.

5. Why simple memorization cannot explain generalization.
   The training set contains only 3 examples, but the combinatorial space of possible instances (different rare colors, shapes, locations, and distractor arrangements) is enormous. A strategy that memorizes input-output mappings for observed grids cannot extend to unseen grids unless it infers a general rule. Because r changes across training examples, distractor shapes change arbitrarily, and the rare-color structure's shape and location change, the only low-complexity hypothesis consistent with all training data and robust under perturbations is: 'find the rarest color, crop it, and zero everything else.'

6. Alignment with the 'causal_disentanglement' family.
   The agent must discover that an abstract, global property (rarity) governs the outcome, must suppress interference from large, vivid distractors to focus on a tiny minority pattern, and must perform a figure/ground segregation where the figure is not the most salient shape but the rare-color cluster. The geometry and generator design together ensure that a successful solver is not merely correlating local appearance with outputs; it must disentangle the causal feature (the rare color's structure) from nuisance variation (the distractors).

---

## Task: `auto_causal_disentanglement_33eb590c`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task probes causal disentanglement in a minimalist, combinatorial setting. The grid is deliberately structured so that perceptually salient structures (large rectangles, bars, plus-shapes) are not causally relevant, while a subtle, globally-defined property (a color that appears exactly four times forming a tight 2×2 patch) is causally relevant. A solver must thus distinguish between features that are merely correlated with salience (size, vivid color, central location) and features that are causally predictive of the output.

In human cognition, this corresponds to causal reasoning, selective attention, and executive inhibition. The agent must suppress the natural pull of large, bright shapes and instead focus on a tiny, statistically special structure. The key causal feature is not defined by a simple local template alone; it is defined by a global numerical property (exactly four occurrences) and a geometric constraint (those four cells form a 2×2 block). To solve the task, the agent must integrate global counting with spatial reasoning.

Critically, the distractors’ locations, shapes, and colors vary across training examples without affecting the output. This variation emphasizes that superficial salience is not predictive; only the subtle causal rule survives across instances. The task therefore assesses whether a system can learn an abstract causal law, generalize it to a novel input with a new distractor configuration, and actively disregard perceptually overwhelming but causally irrelevant features. In a broader AGI context, this mimics real-world scenarios where conspicuous events are sometimes irrelevant, and successful reasoning requires tracking a sparse, structurally-defined cause that hides beneath the sensory foreground.

### Epistemic Chain of Custody
The output is a deterministic function of the input: let c be the unique color with frequency 4 forming a 2×2 block; the output is a 2×2 grid filled with c. This means the output depends only on the identity of c. The generator enforces that exactly one color satisfies this property and no other color has frequency 4, so the mapping from inputs to outputs is well-defined and unambiguous.

Grid construction proceeds in two logically distinct stages. Stage A (causal): choose a key color c and place its 2×2 patch; this fully determines the correct output. Stage B (distractors): independently place large shapes of other colors that never reuse c and never yield total frequency 4 for any other color. Because the distractor stage does not condition on c or its position, the random variables representing distractors and the output are independent; the mutual information between distractors and output is therefore zero.

Any algorithm that uses only properties of the distractors to predict the output will fail systematically on the full distribution of generated instances, since changing distractors while keeping the same key color leaves the output unchanged, and changing the key color while leaving distractor statistics similar changes the output. Thus a successful solver must base its decision on the key color property (unique 4-count 2×2 block), not on irrelevant but salient structures.

The key feature is defined by a global constraint (count = 4) and a geometric relation (forming a 2×2). Simple pattern-matching strategies that rely on the largest connected region, the center-most shape, the most frequent color, or a fixed local template at a fixed coordinate will not generalize, because the generator moves the key patch, varies which color is key, and alters distractor shapes, sizes, and colors. A memorized mapping from specific layouts to outputs can only succeed on particular seen examples; as new instances are drawn from the same generator, only a solver that has abstracted the causal rule—find the unique 4-count 2×2 color—will continue to perform correctly.

Therefore, the geometric and probabilistic structure of this task family forces a competent solver to exercise causal reasoning, selective attention, and figure/ground segregation, rather than relying on superficial pattern-matching.

---

## Task: `auto_causal_disentanglement_3e7de0be`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe a system’s ability to perform causal disentanglement under strong perceptual distraction. The surface structure of each input grid is dominated by large, bright rectangles that are visually salient but mechanistically irrelevant. The true cause of the output is a small, numerically defined configuration: the unique 2×2 block whose entries strictly increase in clockwise order. Successful performance therefore requires the system to go beyond mere correlation with salient features and instead isolate the underlying causal mechanism.

From a cognitive perspective, solving this task demands several specific abilities:

1. Causal reasoning under confounding:
   The distractor rectangles act as analogs of confounders or spurious correlates: they are large,    they vary systematically, and they compete for attention. A system that merely latches on to the    most salient patterns may incorrectly treat these rectangles as causally relevant. To infer the    correct transformation, the system must notice that only the small 2×2 relational pattern consistently    determines the output, regardless of how the rectangles change.

2. Selective attention and executive inhibition:
   The solver must actively inhibit responses to intuitive but incorrect cues—such as “output the dominant    color” or “focus on the biggest shape.” Instead, it must deploy a more deliberate search over the space    of local patterns, detect a subtle regularity (clockwise numeric ordering), and attend to that pattern    even though it is visually tiny compared to the distractors.

3. Figure/ground segregation and relational abstraction:
   The seed is a “figure” embedded in a complex “ground” of rectangles and background. Identifying it    requires treating the grid not just as isolated pixels but as an arrangement of local relations: the    property that one specific 2×2 neighborhood has a unique numerical ordering relation that no other    neighborhood shares. The system must extract this relational structure and separate it from the incidental    “ground” of rectangles.

Philosophically, this setup concretizes a central demand on general intelligence: the ability to discern which aspects of a scene are genuinely generative of downstream outcomes, and which aspects are merely epiphenomenal or distracting. A model that can solve these instances robustly demonstrates the kind of causal, relational, attention-guided processing that underlies scientific reasoning and everyday commonsense inference, not just surface-level pattern recognition.

### Epistemic Chain of Custody
1. Formal task definition:

   - Inputs: 8×8 grids over {0,…,9}.
   - Outputs: 2×2 grids over {0,…,9}.
   - Mechanism M:
     Given an input grid G, scan all 2×2 blocks B_{r,c}. Identify the unique block for which (i) all entries      are non-zero and (ii) the entries strictly increase along the clockwise cycle TL → TR → BR → BL. Return      that 2×2 block as the output.

2. Generator-level guarantees about causality:

   - The generator first samples or chooses a seed pattern S (a 2×2 block with values satisfying the inequality      constraint) and a location (r*,c*).
   - It fills the rest of the grid with background 0.
   - It then samples parameters of at most two rectangular distractors D: shapes, positions, and colors, under      the constraints that:
       1. Rectangles do not overwrite the seed cells.
       2. Rectangles do not overlap each other.
   - Given these constraints, any 2×2 block other than the seed contains at most two rectangle colors plus      background, hence at most three distinct values, and cannot satisfy the strict inequality chain that      requires four distinct non-zero values.

   Thus, for the distribution over inputs induced by the generator, the output depends only on the seed and    is independent of distractor parameters. This formally encodes the fact that the distractors are causally    irrelevant to the output.

3. Necessity of the targeted cognitive skill:

   - Any solver that achieves high accuracy on this task family must, on each new instance, (a) localize the      unique seed and (b) reproduce its values.
   - The seed’s location and values vary across instances. No low-dimensional summary of the grid (such as the      color histogram, largest connected component color, or position of the biggest rectangle) suffices to      determine the output.
   - Because the distractor parameters are independent of the seed, any strategy that partially or wholly bases      its output on rectangle features will necessarily fail to generalize across the full support of the generator      distribution.

4. Non-bypassability via memorization or narrow pattern-matching:

   - Memorizing specific input–output pairs (or simple templates like “the seed is always near the top” or      “the seed always uses color X”) cannot solve the general task, because the generator can place the seed at      any 2×2 location, choose seed values from a wide set of digits satisfying the inequality, and arrange      distractors in combinatorially many ways.
   - The only property that is invariant across all generated instances is exactly the defining relational property      of the seed: the unique 2×2 block with strictly increasing clockwise order and non-zero entries.
   - Therefore any algorithm that succeeds on unseen instances drawn from this generator must implement, either      explicitly or implicitly: (1) a scan over local 2×2 neighborhoods, (2) a test for the relational property      a<b<e<d, (3) a selection of the unique satisfying neighborhood, and (4) a mapping that copies that      neighborhood as the output.

5. Conclusion:

   The geometry of the generator, combined with the output rule, ensures that the only stable input–output    dependency is the local, relational property of the seed, while the distractors are both highly salient and    strictly irrelevant. Hence, to solve the task family in general, a system must exercise causal reasoning    (identifying the true generative factor) plus selective attention and inhibition (ignoring salient but    irrelevant rectangles) and figure/ground segregation (isolating the subtle seed from a noisy background).    This chain of constraints prevents a purely correlational shortcut from achieving reliable performance over    the generator’s full distribution.

---

## Task: `auto_causal_disentanglement_41fb1cbb`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task evaluates causal disentanglement in perceptual reasoning. Each input grid contains large, visually salient distractor rectangles alongside two tiny singleton 'anchor' cells. The output depends solely on the colors and geometric relation of the anchors, not on any properties of the distractors. A system must therefore resist the pull of salience and instead infer that the subtle anchor structure is the true cause of the transformation: the anchors define the corners of an implicit square, and the output explicitly renders this square as an X pattern using the anchor colors. This requires causal inference under confounding, selective attention to subtle signals, and executive inhibition of irrelevant but prominent structure—capacities that are central to robust, human-like general intelligence.

### Epistemic Chain of Custody
The generator proceeds in three stages. First, it places exactly two anchor cells with colors in {1,2,3,4,5} such that they are singletons and occupy opposite corners of an axis-aligned square. Second, it constructs the output grid deterministically from these anchors alone: the side length of the output equals the side length of the anchor square, and the output's main and anti-diagonals are colored by the two anchor colors, with their intersection (if any) set to the sum of those colors modulo 10. Third, it adds large rectangular distractors using colors in {7,8,9}, taking care never to overwrite the anchors. This factorization ensures that the output is a function only of the anchors, and hence is statistically and mechanistically independent of the distractors. Over the full space of possible instances, any strategy that attends to distractor properties (size, color, or position) will fail to generalize, because distractors can vary arbitrarily without changing the output. The only invariants linking inputs to outputs are the singleton anchors and the square they define. Thus a solver must identify these anchors as the minimal sufficient cause, infer their geometric relation, and ignore the salient but epiphenomenal rectangles. This guarantees that successful performance reflects genuine causal disentanglement, not rote memorization or narrow pattern-matching.

---

## Task: `auto_causal_disentanglement_443c08e1`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed as a microcosm of scientific causal reasoning under distraction. The input grid combines a small, causally relevant structure (the 3-pixel L-motif) with large, visually dominant but causally irrelevant rectangles. Superficially, the rectangles are more salient: they have greater area, strong color presence, and often occupy central regions. The L-motif, by contrast, is small and easily lost in the clutter.

To succeed, a solver must perform several interlocking cognitive operations:

1. Causal reasoning over hypotheses.
   The solver must infer which aspects of the input are systematically linked to the output across examples. This process is structurally analogous to causal inference: many candidate “causes” (largest rectangle, dominant color, border patterns, etc.) are available, but only one hypothesis—the unique 3-pixel L-motif—explains all training pairs and generalizes to the test. Any rule that makes the output depend on distractor rectangles will be falsified by some training example, because the rectangles vary independently of the output.

2. Selective attention and executive inhibition.
   The rectangles are intentionally constructed to be more perceptually salient than the causal L-motif. A purely saliency-driven or pattern-matching strategy is naturally drawn to them. The solver must inhibit attention to these salient distractors and instead deploy selective attention toward rare, subtle structures (low-frequency color, 3-pixel configuration). This directly engages executive control: the system must not just attend to what “pops out” but must systematically search for features that maintain a stable relationship with the target output.

3. Figure/ground segregation under conflicting cues.
   Traditional figure/ground segregation tends to treat large coherent shapes as figure and sparse pixels as ground. Here, that heuristic is misleading: the rectangles are “figure-like” but irrelevant, whereas the true figure is an atypically small, sparse pattern. The solver must build a representation where “figure” is defined not by size or visual dominance, but by causal relevance for predicting the output. This is conceptually close to how cognitive agents learn to treat a small instrument readout as more important than the large but decorrelated background on a screen.

4. Abstraction and normalization.
   The output always normalizes the causal structure into a 2×2 mask of 0s and 1s, discarding the absolute position and color of the motif. Solving the task requires recognizing the equivalence class of L-motifs under translation and recoloring, and abstracting away from instance-specific details. This abstraction step is characteristic of general intelligence: the agent must discover that “orientation of the L, not its absolute location or color, is what matters.”

Collectively, this task probes a system’s ability to (a) privilege causal relationships over perceptual salience, (b) inhibit seductive but spurious regularities, and (c) represent structure in an abstract, normalized form.

### Epistemic Chain of Custody
This section argues that, given the generator’s formal structure, any successful solver must exercise causal disentanglement rather than mere memorization or narrow pattern-matching.

1. Formal definition of causal vs. distractor variables

Define:

- Let G be the random variable describing the entire input grid.
- Let Y be the output 2×2 pattern (encoding which corner of the 2×2 L-block is missing).
- Let M be the “motif parameters”: color c, the 2×2 block location (r_min, c_min), and which of the four positions is missing.
- Let D be the “distractor configuration”: a multiset of rectangles, each with its color, size, and top-left coordinate.

The generator can be factorized as:

1. Sample M from some distribution over valid positions, colors, and orientations.
2. Construct the three pixels of color c in an L configuration determined by M.
3. Sample D (number, positions, sizes, colors of rectangles) from a distribution independent of M, subject only to non-overlap with motif and with each other.
4. Render rectangles from D onto the zero background (avoiding motif cells).
5. Compute Y as a deterministic function of M (the 2×2 L mask; distractors are ignored).

Thus:

- Y = f(M).
- G = g(M, D).

By construction, M and D are sampled independently and Y is a deterministic function of M.

2. Zero mutual information between distractors and output

Because M and D are sampled independently and Y is a deterministic function of M:

- For all y, d: P(D = d | Y = y) = P(D = d).

Therefore:

- I(D; Y) = 0.

That is, the distractor configuration carries no information about the output. Any solution procedure that ties Y to features of D is, in expectation over the generator, no better than chance when faced with unseen instances.

3. Uniqueness of the causal feature

The generator enforces several structural properties that guarantee exactly one viable causal candidate per grid:

- Exactly one color c has global count = 3.
- Those three pixels of color c form an L inside some 2×2 block.
- Distractor rectangles:
  - Use colors different from c.
  - Have area ≥ 4 and do not overlap each other or the motif.
  - Hence, each distractor color appears ≥ 4 times and in a fully filled rectangle (no missing cell inside a 2×2 patch of that color).

Consequently:

- There is exactly one non-zero color c such that:
  - It appears exactly three times in the entire grid.
  - Its three pixels are contained in a 2×2 bounding box whose fourth cell is 0.

Therefore, any procedure that aims for perfect accuracy must, implicitly or explicitly, detect this unique color and its geometric configuration.

4. Necessity of the specific cognitive skill (cannot be bypassed by cheap pattern matching)

Consider classes of potential “shortcut” strategies and why they fail under this generator:

- Local template matching on large shapes.
  A system that matches local templates of large rectangles or dominant colors might latch onto rectilinear structures, corners of rectangles, or the most frequent color in the grid. But, by design:
  - The shapes, sizes, and colors of rectangles vary freely across examples.
  - The mapping from these features to outputs is non-existent (mutual information zero).
  - For any hypothesized function from rectangle features to outputs, the generator can (and with non-zero probability will) produce examples that break it.

- Frequency-based heuristics.
  Using “most common color” or “largest connected component” as the basis for the output is inconsistent with the data:
  - The causal color c is deliberately not the most frequent.
  - Large connected components (rectangles) have nothing to do with the 2×2 output.
  - Over multiple training examples, these heuristics will lead to contradictory predictions relative to the labeled outputs.

- Literal memorization of input-output patterns.
  The space of possible grids is huge:
  - Even with fixed size 7×7, there are 10^49 possible grids.
  - The generator explores a non-trivial subset of this space via varying positions/orientations/colors of the motif and varying numbers/locations of rectangles.
  - With only 3 training examples and a novel test instance, exact memorization of pixel-level patterns cannot generalize. Only a rule that factors out the invariant (unique 3-pixel L-motif) over all inputs can succeed.

- Superficial pattern association (e.g., “output pattern depends on where the smallest shape is”).
  Even if a heuristic tries to rely on “smallest object,” it must still:
  - Segregate figure from ground (detect discrete objects).
  - Notice that the only consistently predictive small object is the 3-pixel L-motif, not any incidental 1–2-pixel noise (which can be absent or vary entirely).
  - Use the internal orientation of that structure, not its absolute position. This is already very close to the intended mechanism.

Because the generator ensures:

- The only stable dependence between input and output is via the motif parameters M.
- Distractor patterns are explicitly decorrelated from Y.
- There is a large combinatorial variety of distractor configurations and motif placements.

any reliably successful solver must discover and exploit the causal structure encoded by M; simplistic pattern matching on distractors or trivial global statistics will almost surely fail on unseen instances.

5. Why executive inhibition and selective attention are required

Although an algorithm need not be conscious, its internal computation must mimic the functional role of executive control:

- It must suppress spurious hypotheses tied to salient but irrelevant rectangles.
- It must attend to a low-salience feature (the rare color forming the L-motif).
- It must re-represent that feature in an abstract, normalized form (2×2 mask) that discards irrelevant positional context.

In this sense, the geometric and probabilistic structure of the task enforces the use of causal disentanglement and attention/inhibition-like processes as the only viable path to robust generalization.

---

## Task: `auto_causal_disentanglement_474856e8`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
A core requirement for general intelligence is the ability to distinguish causal structure from mere correlation or salience. In natural scenes, large or vivid objects often dominate perception but are not always the cause of outcomes; conversely, small, subtle features can be the true drivers of change. This task is designed to probe exactly that ability in an abstract, fully specified setting.

In the 'Hidden Plus Extraction' task, the grid is dominated by large, bright horizontal and vertical bars—patterns that are simple to detect and strongly attract any bottom-up visual system. The actual transformation, however, is governed entirely by a small, five-cell plus shape made of a single color that appears nowhere else. The system must learn that:
1. The output does not preserve the bars or their geometry at all.
2. Across training instances, the only stable relation is: identify the unique five-cell plus, extract its color, and output a canonical 3×3 plus of that color.

Thus the task requires selective attention (finding the relevant pattern), executive inhibition (suppressing the influence of the more salient but irrelevant bars), and figure/ground segregation (treating the tiny plus as figure and the large bars as ground). The causal feature (the plus color and shape) is intentionally subtle, and its effect on the output is crisp and deterministic, forcing a shift from superficial salience to structured, causal reasoning over the compositional geometry of the grid.

### Epistemic Chain of Custody
This task's generator and geometric constraints are designed so that only a solver that identifies the true causal mechanism—namely, the unique five-cell plus of a single color—can systematically succeed.

1. Generator steps (formal):
   1. Sample grid dimensions (H, W) from a small range (e.g., 7–10).
   2. Sample a plus color c in {1,...,9}.
   3. Sample a center (i*, j*) uniformly from interior cells {1,...,H-2} × {1,...,W-2}.
   4. Write the plus cells at color c: center and its four orthogonal neighbors.
   5. Compute the output grid O: a 3×3 plus of color c with zeros elsewhere.
   6. Sample a random number of distractor bars.
   7. For each distractor bar, choose an orientation (horizontal or vertical), choose a distinct distractor color d ≠ c, choose a row/column that does not overwrite the plus, and fill that row/column with d wherever the cell is currently background.
   8. Emit the final input grid G and the previously fixed output O.

2. Determinism and isolation of the causal feature:
   Given c, the output O is fully determined; the plus position (i*, j*) and all distractors are irrelevant. Even if two grids have completely different distractor bars, as long as they share the same plus color c, they produce the same output. Conversely, if c changes, the output color changes—even if distractor bars are identical. This makes c the unique causal mediator.

3. Zero mutual information between distractors and output:
   The generator samples distractor orientations, colors, and positions after the output is fixed, subject only to the constraint that they do not overwrite plus cells and they never use color c. Because distractors do not affect c and never appear in the output, they cannot change O. Over the generator’s distribution, the random variables describing distractor geometry (rows, columns, colors, number of bars) are statistically independent of O.

4. Why shallow heuristics fail in expectation:
   Heuristics such as 'use the color that covers the most cells', 'pick the color forming full rows or columns', or 'map global color histograms to outputs' cannot reliably succeed because the large bars are randomly varied and carry no consistent relation to the output. The only stable relation across instances is that there is exactly one color that appears in a five-cell plus and nowhere else, and the output is the canonical 3×3 plus of that color.

5. Necessity of causal reasoning and figure/ground segregation:
   To solve the task, a system must attend to the small plus, treat it as figure, and inhibit the distracting influence of large, colorful bars. Thus, over the generator’s distribution, success requires disentangling the causally important feature (the tiny plus) from the causally irrelevant but salient context (the bars), which directly tests causal disentanglement, selective attention, executive inhibition, and figure/ground segregation.

---

## Task: `auto_causal_disentanglement_56d2cd57`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task probes the cognitive ability of 'Executive Inhibition' and 'Selective Attention' within a causal framework. In human intelligence, the 'Cocktail Party Problem' describes the need to isolate a signal from overwhelming noise. Here, the 'noise' consists of high-entropy, perceptually salient objects (large colorful rectangles) that naturally draw the eye and provoke search for patterns (e.g., color frequency, shape area). However, the underlying causal law is governed by 'structurally subtle' elements—lone pixels whose spatial relationship is the sole determinant of the output. To solve this, an agent must inhibit the instinct to model the salient distractors and instead perform a disentangled search for invariant features that maintain zero mutual information with the distractors while perfectly predicting the output.

### Epistemic Chain of Custody
1. Feature Isolation: The solver must first realize that the large colorful rectangles vary randomly in color, size, and position across examples, yet do not consistently predict the output color (which is restricted to 1 and 2). 2. Subtlety Detection: The solver must identify the color-9 pixels as the only elements present in all inputs that are not part of large blocks. 3. Causal Hypothesis: The solver must hypothesize a relationship between these pixels. Possible hypotheses (count, location, color) are narrowed down to spatial distance. 4. Parity Mapping: By comparing the training pairs, the solver observes that a Manhattan distance of 2 (even) maps to color 1, while a distance of 5 (odd) maps to color 2. 5. Verification: The third training example (even distance) confirms the parity rule. 6. Execution: The solver applies this distance-parity-color mapping to the test input, ignoring the irrelevant large shapes.

---

## Task: `auto_causal_disentanglement_5bcde3d8`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe a core component of general intelligence: the ability to disentangle causally relevant structure from salient but irrelevant patterns.

On the surface, each grid is dominated by large, colorful rectangles. These rectangles are perceptually compelling: they occupy substantial area, have uniform color, and often appear closer to what a naïve perceptual system might consider a “figure.” By contrast, the true causal signal consists of just two singleton pixels of the same color, separated in a straight horizontal or vertical line. These two cells are statistically rare and visually unremarkable.

To succeed, a system must do more than detect correlations between “what looks big or bright” and “what appears in the output.” The task demands identification of a discrete causal mechanism: the output line is entirely determined by the unique color that occurs exactly twice and by the precise relative positions of those two cells. The rectangles are deliberately engineered so that they are numerous, varied, and visually dominant, yet mathematically non-diagnostic of the output.

This creates a cognitive situation analogous to causal reasoning in noisy real-world environments. Many features of a scene may be attention-grabbing but irrelevant; the genuine cause of an effect can be subtle, statistically rare, or counterintuitive. The agent must exercise selective attention (to attend to rare singleton structures), and executive inhibition (to suppress the pull of distractor rectangles) in order to identify the mechanism that consistently explains the input–output mapping.

Figure/ground segregation is also directly engaged. The “figure” in the causal sense (the beacons and the resulting line) is not the figure in the visual sense (the big rectangles). An intelligent system must dynamically redefine what counts as “figure” depending on the explanatory task at hand, not on raw salience. This dissociation between perceptual prominence and causal relevance is a hallmark of higher-order reasoning.

In sum, the task embodies causal disentanglement: the agent must (i) infer that outputs depend only on a particular relational property of a rare color (exactly two occurrences in a straight line), (ii) ignore abundant distractor structure that is statistically independent of that relation, and (iii) generalize this inferred mechanism to a novel configuration where the distractor landscape changes but the causal rule remains the same.

### Epistemic Chain of Custody
We now argue that, given the precise geometric and probabilistic structure of these grids, a solver that reliably produces correct outputs must, in effect, exercise the targeted causal reasoning skill rather than succeed via mere memorization or narrow pattern-matching.

First, consider the hypothesis space available to a pattern-matcher that does not reason causally. Such a system might look for:
- The most common color,
- The largest connected component,
- The center of mass of non-zero pixels,
- Simple templates like “copy the biggest rectangle” or “draw something where the densest cluster is.”

By construction, the generator breaks any statistical link between such features and the output. Rectangles are generated independently of the beacon positions and can vary arbitrarily across training examples: their count, shape, color, and placement are unconstrained, except for not overwriting the beacons. Therefore, any function that depends only on the large blocks will fail to generalize, as their configurations differ in ways that do not track the line’s position or orientation.

Second, the beacons are statistically and structurally characterized by two invariants that no distractor satisfies:
1. Their color appears exactly twice in the grid.
2. Those two occurrences are aligned perfectly horizontally or vertically.

Because distractors are rectangles of area at least 4 and never overlap, any distractor color appears either zero times or at least four times. Thus, there is exactly one color with frequency 2, and its two cells always lie on the same row or column. This makes the beacon color mathematically identifiable from the input alone.

From this, we get a strong necessity argument: any function that maps inputs to correct outputs on all valid instances must in effect:
- Detect the color that appears exactly twice,
- Locate its two instances,
- Compute the straight segment between them.

If it failed to use the “exactly twice” property, it would have no principled way to distinguish the causal color from distractor colors. If it failed to use the alignment property, it would not know whether to draw a horizontal or vertical line or where to place it. The generative design eliminates alternative consistent rules.

Third, memorization is ruled out by combinatorial diversity and independence. Even with only three training examples, the number of possible distractor configurations for a fixed beacon placement is enormous, and the generator is capable of producing combinatorially many such grids. The training instances share only the beacon pattern and its induced line as a stable invariant. Because distractors are placed independently of the causal mechanism, any narrow pattern that attempts to associate, say, “a red rectangle in the top-left” with “a horizontal line in the middle” will fail as soon as those independent variables change in a test example. Only a rule that abstracts over the accidental differences and latches onto the structural regularity—the rare color and its alignment—will systematically succeed.

Finally, note that the beacons are not marked by a simple local template (e.g., a specific surrounding pattern); they can appear in arbitrary contexts, sometimes adjacent to distractors, sometimes not. What defines them is a global relational property (uniqueness of color frequency and pairwise alignment). This ensures that solving the task requires a form of global causal reasoning about the generative process, not purely local template matching.

Therefore, the “chain of custody” from grid geometry to required reasoning skill is tight: the only robustly generalizable solution is to identify the unique, causally efficacious structure (the rare aligned color pair) and ignore the statistically and visually dominant but causally irrelevant distractors. That is exactly the cognitive skill of causal disentanglement that the family is intended to test.

---

## Task: `auto_causal_disentanglement_5e7a4f2c`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal reasoning under distractive correlation—a key ingredient of general intelligence.

A naive pattern recognizer is naturally drawn to the most salient structure: large colored rectangles in the interior of the grid. These rectangles are visually prominent and vary richly in color, size, and placement. They invite interpretations such as ‘the output is the color of the largest rectangle’ or ‘the output encodes the overall color balance of the interior.’

However, the true causal driver of the output is a small, structurally subtle code: four cells along the border whose colors are restricted to {1,2}. These four cells determine the entire 4×4 output by a simple replication rule. Crucially, the distractors are not merely irrelevant—they are systematically decorrelated from the output by construction.

To succeed, a solver must hypothesize and test mechanism-level explanations, identifying which features consistently predict the output across multiple examples. It must discover that only the border code, not the conspicuous interior rectangles, covaries reliably with the output. This requires selective attention to the subtle causal structure, and executive inhibition of the misleading, yet salient, distractors.

In this way, the task operationalizes the philosophical distinction between merely noticing patterns and understanding the underlying generative structure—between correlation and causation. A generally intelligent system is expected to discount visually dominant but statistically inconsistent patterns as noise, and instead latch onto the small, structurally consistent causal motif that actually produces the output.

### Epistemic Chain of Custody
The generator defines a distribution over input–output pairs with a precise independence structure. In every instance, there is exactly one 4-cell border code S, with values in {1,2}, and several distractor rectangles using only colors {3,…,9}. The output Y is a deterministic function of S: a 4×4 grid where each row equals S. Distractors are sampled independently of S and never overwrite its cells.

Because Y depends only on S and S is probabilistically independent of the distractor configuration D, the mutual information I(D; Y) is exactly zero under the generator. Any rule that predicts Y from D alone is therefore unsound relative to the task distribution: for a fixed S and Y, one can resample D arbitrarily without changing Y.

Moreover, the spatial location of S is varied across examples: the 4-cell code appears on different borders (top, left, bottom in training; right in testing). A heuristic that looks only at a fixed region of the grid cannot reliably generalize. To succeed on the test case, a solver must identify the property of the causal structure—being a contiguous length-4 segment on some border in {1,2}—rather than memorizing an absolute coordinate.

With only three training examples and a combinatorially large space of possible distractor configurations, whole-grid memorization or narrow pattern matching is brittle. The specific arrangements of interior rectangles in the training data will not recur in the test input. Thus, any strategy that uses global appearance or particular distractor patterns will fail to generalize.

The only feature that is consistently predictive across the generator’s distribution is the border code S. A solver that systematically succeeds must (i) detect that the 4×4 output’s rows are identical, (ii) match that row to a unique 4-cell sequence on the border in the input, and (iii) learn to ignore the changing interior rectangles. This requires selective attention to causally relevant structure and inhibition of salient but irrelevant features—precisely the cognitive skill of causal disentanglement that the task is designed to test.

---

## Task: `auto_causal_disentanglement_5fd8cf1e`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task measures the ability of an agent to ignore high-saliency, high-variance distractors in favor of subtle, low-variance causal anchors. It tests executive inhibition—the capacity to suppress processing of 'loud' features that provide zero information about the transformation rule.

### Epistemic Chain of Custody
The generator explicitly decouples the generation of large shapes from the placement of the two Azure (color 8) pixels. The output is a deterministic function of the spatial vector between the two Azure pixels. Because the large shapes are generated via random noise after the anchors are set, they share zero mutual information with the output. Therefore, any successful solver must isolate the Azure pixels as the causal features.

---

## Task: `auto_causal_disentanglement_6652fccb`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task probes the core of causal reasoning: the ability to distinguish between spurious correlation and causal mechanism. In complex environments, salient features (large, colorful, structured) often demand attention but may be irrelevant 'noise' (distractors). A truly agentic AI must exercise executive inhibition to suppress the impulse to process high-entropy, salient distractors and instead isolate subtle, low-entropy invariants that actually govern the system's transition function. This mimics real-world scientific discovery where the causal 'signal' is often hidden behind overwhelmingly obvious but irrelevant environmental data.

### Epistemic Chain of Custody
1. Structural Invariant: The distractors (large blocks) are generated using a random seed and their geometric properties (area, color, position) are mathematically independent of the causal pixels (color 5). 2. Mutual Information: Because the output only changes when the relative orientation of color-5 pixels changes, and the distractors change significantly across training examples without altering the output logic, there is zero mutual information between the distractor features and the output grid. 3. Necessity of Inhibition: Any pattern-matching algorithm focused on the largest objects or most frequent colors will fail, as those objects are randomized. The solver MUST identify the specific, rare color (color 5) and analyze its spatial relationship (alignment) to determine which 3x3 kernel to produce.

---

## Task: `auto_causal_disentanglement_689db40e`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task evaluates the ability of an agent to perform 'executive inhibition'—the cognitive process of suppressing attention to salient but irrelevant stimuli. In biological intelligence, the bottom-up visual system is naturally attracted to large, bright, high-contrast shapes (the distractors). A general intelligence must override this instinct using a top-down causal model that identifies the minimal sufficient features (the sparse pixels) responsible for the transformation. This mimics real-world scientific discovery where the causal mechanism is often hidden beneath layers of noisy, larger-scale phenomena.

### Epistemic Chain of Custody
1. Structural Invariance: The distractor blocks are generated with random colors, positions, and sizes sampled independently of the target color. This ensures they have zero mutual information with the output.
2. Figure-Ground Segregation: To solve the task, the solver must distinguish 'figure' (sparse pixels 1 and 2) from 'ground' (the colorful blocks and background 0). Failure to do so results in a search space explosion involving thousands of irrelevant permutations of the blocks.
3. Causal Necessity: Only the row-alignment property of the sparse pixels provides a consistent mapping to the output across all training instances. Any heuristic based on 'most frequent color', 'largest shape', or 'central object' will fail, as those features are randomized in the distractors.

---

## Task: `auto_causal_disentanglement_6b8933b6`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe whether a system can identify true causal structure in the presence of salient but irrelevant confounders. The grid encodes a miniature world where many visible events happen at once: large, bright blocks and bars of color dominate perception, while a small, rare pattern instantiated by the least-frequent color is the only factor that actually determines the output.

The cognitive challenge is to disentangle what merely co-occurs in the input from what actually controls the output. To solve the task, a system must perform causal reasoning over the training pairs and infer that the mapping from input to output is stable only when defined as: locate the globally least-frequent color, crop its bounding box, and erase everything else. Any rule that tries to use a more salient feature such as the largest blob, the most central object, or the brightest color will fail on some examples, because those features are explicitly decorrelated from the outputs by the generator.

Solving the task further requires selective attention and executive inhibition. The most visually salient structures are the distractors, but they have no effect on the output. The system must inhibit the natural tendency to treat those structures as informative and instead systematically compare multiple training pairs, noticing that large shapes change arbitrarily while the output consistently follows a small minority pattern. This calls for a controlled shift of attention from salient features to statistically stable but subtle features.

Finally, the task hinges on figure/ground segregation under misleading salience. In many perception tasks, the figure is what stands out. Here, the true figure is the least-frequent color, often surrounded by large distractor shapes. Correctly recovering the mapping demands treating most of the vivid scene as ground and elevating a small, rare pattern to the status of figure because it alone consistently predicts the output. In philosophical terms, the generator's manipulation of distractors approximates interventions: distractors are varied while the causal structure is held fixed. A solver that infers the correct rule is implicitly respecting the causal structure of this miniature domain rather than merely its accidental regularities.

### Epistemic Chain of Custody
The epistemic chain of custody begins with a precise formal specification of the mapping from inputs to outputs. For any grid, we compute the non-zero color counts n(c), select c* as the color with minimal count (breaking ties by smallest color index), collect the set S of cells colored c*, compute the tight bounding box around S, and output that rectangle with only c* preserved and all other cells set to 0. The complete causal state determining the output is thus the pair (c*, S).

The generator first constructs this causal state by choosing a grid size, randomly selecting c* from 1-9, and growing a small connected blob of c* of size k in {3,4,5}. This blob is always small compared to the grid, making it structurally subtle. Given (c*, S), the generator then adds distractors: it picks 2-3 other colors, and for each color it randomly paints horizontal bars, vertical bars, or rectangles until that color's count strictly exceeds k. These distractor structures are chosen without reference to the detailed geometry of S beyond the constraint that they do not overwrite cells of c*.

As a result, conditional on (c*, S), the distractor configuration is effectively random. The transformation function f uses only which color is least frequent and where that color appears. All distractor colors are generated to have larger counts than n(c*), so changing distractors cannot change which color is least frequent, cannot alter S, and cannot affect the bounding box around S. For any fixed (c*, S) and any two distractor realizations D1 and D2, we have f(G(c*, S, D1)) = f(G(c*, S, D2)). This establishes functional independence: distractors are epistemically inert with respect to the output.

Any solver that bases its prediction purely on distractors would implement a function h(G) = g(G_distract), where G_distract encodes large shapes, dominant colors, or global layout. Because the generator varies distractors freely while holding (c*, S) fixed, no such function g can coincide with f on all inputs in the generator's support. Although the benchmark exposes only a finite sample, the training examples already show large distractor structures changing while outputs follow a different pattern that tracks the least-frequent color's cropped shape.

Likewise, trivial memorization or narrow pattern-matching is inadequate. The space of possible inputs under the generator is enormous; the chance that the test grid is close to a training grid in any naive pattern sense is negligible. The small blob S varies in color, position, and shape; only the abstract property 'least-frequent color cropped and isolated' is stable. Local surface patterns such as fixed output size or fixed output color are explicitly varied. Thus, any heuristic that ignores the causal role of the least-frequent color will fail on some inputs from the same distribution.

Therefore, to perform well on this task, a solver must identify and track the causal feature (the least-frequent color and its shape) and actively suppress the tempting but irrelevant distractor information. This enforced reliance on the true causal mechanism, rather than on spurious correlations, is what guarantees that the task genuinely evaluates the cognitive skill of causal disentanglement.

---

## Task: `auto_causal_disentanglement_70598662`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal reasoning and selective attention under heavy visual distraction. The grid is dominated by large, colorful structures that are statistically irrelevant to the output. A pattern-matching agent is likely to overfit to these salient patterns. A generally intelligent system must infer what aspects of the input cause the output, not just co-occur with it. By comparing multiple input–output pairs where the distractors change unpredictably, the system must search for stable invariants; only the relative positions of the digits 1 and 2 exhibit such invariance. Attention must be directed away from the large rectangle/line structures and toward two small singleton pixels, paralleling human executive function where irrelevant but salient stimuli must be suppressed. The agent must perform figure/ground segregation, treating the two anchors as figure and the distractors as ground, and must also abstract the relational structure of ‘left/right/same’ and ‘above/below/same’ into a compressed symbolic output.

### Epistemic Chain of Custody
Each input grid is decomposed into a causal component C (the positions of digits 1 and 2) and a distractor component D (shapes made from digits 4–9). The generator first fixes C, then computes the output Y as a deterministic function f(C) that encodes the relative displacement between 1 and 2. Only after Y is fixed does it sample D from a distribution independent of C and Y, rendering these distractors into the remaining cells without overwriting the anchors. Thus P(Y | C, D) = P(Y | C), and P(Y | D) = P(Y): the distractors have zero mutual information with the output. The training set provides only three examples, while distractor configurations are combinatorially large and randomized, so memorization of full-grid patterns or heuristics based on distractor shapes cannot generalize to the test case. The only robust signal that covaries with Y across training and test is the relative spatial configuration of 1 and 2. To succeed, a solver must localize these anchors, compute their displacement, and map it to the abstract categorical codes. Any algorithm that instead relies on the distractors will fail under the distribution shift to new distractor layouts, forcing the agent to exercise causal reasoning, selective attention, and figure/ground segregation.

---

## Task: `auto_causal_disentanglement_7076f1e6`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal reasoning under distractor pressure, a core ingredient of general intelligence. The solver must infer that the output is determined solely by the minority color in a tiny 2x2 corner key, not by the numerous, visually dominant rectangles. The task requires discovering a stable, counterfactually robust mapping: if the key changes, the output changes predictably; if only the distractors change, the output does not.

Large, brightly colored rectangles are intentionally more salient than the key. A naive or purely bottom-up visual system will heavily weight these rectangles. To solve the task, the system must selectively attend to subtle but systematically predictive features and inhibit attention to distractors that are statistically irrelevant to the output. This models executive control: the ability to override what is perceptually dominant when such information is not predictive.

The small 2x2 key is embedded in a field of background plus large contiguous shapes. Solving the task involves parsing the grid into ground (background + irrelevant blocks) and figure (the key pattern that carries the signal). The correct figure is the minimal structure needed to explain the regularities linking inputs to outputs. This miniature, fully controlled environment requires recovering the causal link between the key and the output bar while ignoring the distractors, mirroring real-world demands where salient correlations often fail to be causally relevant.

### Epistemic Chain of Custody
Formally, each instance is generated by first sampling a 2x2 key K in the top-left corner, then sampling a set of distractor rectangles D independently, with the only constraint that they do not overlap the key. The minority color C in {1,2,3,4} is a deterministic function of K. The output Y is a deterministic function of C: a 4x4 grid with a bar whose orientation and position are determined by C; D never enters this computation.

Consequently, P(K, D) = P(K) P(D), C = g(K), and Y = f(C). Thus I(D; Y) = 0 and I(D; C) = 0: the distractors carry zero mutual information with the output or the causal variable C. Any method that attempts to predict Y using only D (or global properties dominated by D) cannot systematically outperform chance over the task distribution. Across different draws from the generator, distractor colors, shapes, and positions vary arbitrarily while Y is fully determined by K.

Therefore, a solver that generalizes across many instances must identify and use the key region: it must detect the 2x2 structure in the corner, extract the minority color, and map it to the appropriate bar in the output. This enforces genuine causal reasoning: the solver must approximate the function Y = f(g(K)) and inhibit reliance on salient but statistically irrelevant features induced by D. The geometry also induces figure/ground segregation: the key is small, fixed in location, and uses a restricted color set, while distractors are large, variable, and use a different color set. The only stable predictive pattern across instances is the minority-color rule, so narrow pattern-matching to distractor configurations cannot reliably solve novel instances of this task type.

---

## Task: `auto_causal_disentanglement_731bc6b9`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
In natural environments, the most visually salient patterns are not always the ones that matter causally. Human reasoning often requires suppressing attention to large, flashy but irrelevant features, while homing in on small, structurally diagnostic cues. This task is designed to probe that same capacity.

The input grid presents:

- Large colored rectangles and bars (visually dominant distractors).
- Exactly one small, structurally precise “quiet cross” that actually determines the output.

A purely associative or salience-driven learner could easily latch onto the big rectangles and lines, because:

- They cover many more cells.
- They use strong colors.
- They vary dramatically across examples.

However, those structures contain no information about the output: changing them arbitrarily (while preserving the quiet cross) leaves the output unchanged. The only stable regularity connecting inputs to outputs is:

- “Find the unique plus-shaped pattern of identical color whose diagonals are all zero, then return its 3×3 neighborhood.”

To infer this rule, a solver must effectively ask:

- What change in the input would change the output?
- If I move or recolor this large rectangle, would the output change?

Only the quiet cross satisfies the counterfactual dependency: if its color or location were changed, the 3×3 extracted patch would change. This is a causal notion, not a purely correlational one.

In cognitive terms, solving the task exercises:

- Causal reasoning: The solver must infer that the “quiet cross” is the causal ancestor of the output. It is the minimal, structurally precise pattern whose properties are mirrored in the output.
- Selective attention and executive inhibition: The system must avoid being hypnotized by the highly salient rectangles and lines, and instead allocate attention to small, local configurations and their logical constraints.
- Figure/ground segregation: The quiet cross is a small “figure” embedded in a noisy ground. Distinguishing a single structurally coherent figure from a heterogeneous background is central to perceptual organization.

An agent that successfully generalizes on this task family has demonstrated that it can:

- Filter irrelevant features.
- Identify causal structure from underdetermined examples.
- Apply a discovered structural rule to novel inputs.

These abilities are necessary for any general intelligence that must operate in richly structured environments full of spurious correlations and irrelevant salience.


### Epistemic Chain of Custody
The epistemic chain of custody specifies why a valid solution must implement causal-disentangling reasoning and cannot rely on brittle memorization or narrow pattern matching, when evaluated over the family of instances produced by the generator.

1. Formal latent-variable structure:

   The generator defines three random variables:

   - Z = (center position of the quiet cross (i*, j*), color c).
   - D = full distractor pattern (rectangles and lines) initially stamped on the grid.
   - G = final grid after overlaying the quiet cross and forcing zeros on its diagonals.

   The data-generating process is:

   1. Sample D from a broad distribution over rectangles/lines on an empty grid.
   2. Sample Z independently: choose a random interior cell and color.
   3. Form G by overwriting:
      - Center and 4 cardinal neighbors at (i*, j*) with color c.
      - 4 diagonal cells around (i*, j*) with 0.

   The target output Y is a deterministic function of Z and the grid content in its 3×3 neighborhood:

   - Y = f(G) = crop_3x3(G, (i*, j*)).
   - Equivalently, Y = g(Z) because that 3×3 neighborhood is fully defined by Z under the generator.

   Since Z and D are sampled independently, and Y depends only on Z, we have:

   - Y is independent of D (no dependency between output and distractors in the latent generative model).

2. Uniqueness constraint enforces identification:

   The generator enforces exactly one quiet cross by:

   - Constructing G.
   - Running a full grid scan to detect all quiet crosses.
   - Rejecting and regenerating any grid where the quiet cross is not unique.

   Thus:

   - There exists exactly one cell (i*, j*) such that the defining pattern holds.
   - All other candidate crosses either:
     - Have mismatched diagonal values, or
     - Have non-uniform cross colors, or
     - Are thicker or broken.

   So the mapping from G to (i*, j*) is well-defined and unambiguous.

3. Why shallow pattern-matching cannot generalize over the generator:

   Over the entire distribution of tasks produced by this generator (not just the 3 training cases in the sample JSON):

   - The position (i*, j*) varies across almost all interior cells.
   - The color c is uniformly drawn from 1–9.
   - Rectangles and lines vary in:
     - Number.
     - Sizes (including large blocks and long bars).
     - Colors.
     - Positions (intersecting or not with the eventual cross area).
   - There is no fixed relation between:
     - Global color histograms and the output.
     - Global shape counts and the output.
     - Any fixed position in the grid and the output.

   Any heuristic like:

   - “Take the most common color.”
   - “Take the color of the largest rectangle.”
   - “Always crop near the center of the grid.”
   - “Always crop around the topmost non-zero cell.”

   will succeed on only a negligible fraction of future samples, because the generator is explicitly designed so that:

   - Those global or low-level cues are not systematically correlated with the 3×3 output.
   - The only pattern that is invariant across samples is the structural definition of the quiet cross.

   In other words, any classifier that does not explicitly (or implicitly) implement the quiet-cross detection algorithm cannot capture the mapping G → Y across the task family.

4. Necessity of structural, causal reasoning:

   To map any G generated by this process to the correct Y, a solver must:

   - Examine local neighborhoods.
   - Check logical constraints on neighbors and diagonals to identify the unique quiet cross.
   - Use that location as the cause of the output crop.

   This is equivalent to executing the following reasoning:

   - “The output is always a 3×3 patch that contains a plus-shaped pattern of some color c, and all its immediate diagonals must be zeros.”
   - “Everything else in the grid—even if much larger or brighter—is irrelevant, because altering those regions does not alter the 3×3 patch.”

   The requirement to ignore salient rectangles and lines despite their greater visual weight reflects executive inhibition and figure/ground segregation:

   - The solver must treat the quiet cross as the figure and the rest as ground.
   - Its decision boundary must be based on structural relationships (who is surrounded by what), not just color frequencies or location biases.

5. Non-bypassability by memorization in principle:

   While a particular finite dataset can always be memorized, the designed generator:

   - Can produce arbitrarily many distinct instances with:
     - Different grid sizes (within a range).
     - Different cross colors and positions.
     - Different configurations and combinations of distractors.
   - Maintains the same underlying causal rule for all of them.

   Therefore, any system that reliably solves new samples from this generator must:

   - Represent the rule “find the quiet cross and crop around it,”
   - Or instantiate an equivalent structural algorithm.

   A system that relies only on narrow, task-specific pattern matching to the exact training inputs cannot succeed on out-of-distribution samples drawn from this same generator, because the distractor configuration and the cross location/color will be essentially unbounded.

   This establishes a clear epistemic chain: the only robustly generalizable solution is one that detects the causal feature (quiet cross) and ignores distractors, i.e., one that exercises the intended causal-disentanglement skill.


---

## Task: `auto_causal_disentanglement_88c2d88b`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
The task is designed to evaluate causal disentanglement: the ability to distinguish features that are genuinely responsible for an outcome from those that are merely correlated or visually salient.

In this grid world, the two singleton cells (colors 1 and 2) are the causal variables. Their positions uniquely determine the output via a precise geometric rule: construct the minimal 8-connected path between them in color 5. The large colorful rectangles are non-causal distractors; they are intentionally more conspicuous and more numerous, but they have no influence on the output.

An intelligent system that solves this task must exercise:

1. Causal reasoning
   The system must infer that the path in the output is not just any arbitrary line, but is tightly    constrained by the positions of two special cells in the input. The relation is: if either    singleton moves, the path changes accordingly; if distractors change arbitrarily while the    singletons remain fixed, the path remains the same. This asymmetry under interventions is    precisely what distinguishes cause from mere correlation.

2. Selective attention and executive inhibition
   The distractors are designed to be perceptually dominant: large, high-contrast rectangles that    fill much of the grid. The causal seeds are tiny (one cell each). The agent must inhibit the impulse    to base its hypothesis on the largest or most frequent patterns, allocate attention to the subtle    anomaly (colors that appear exactly once), and maintain a working memory of those positions while    discarding other visually salient but irrelevant structure.

3. Figure/ground segregation
   Here, 'figure' is not defined by size or salience but by functional role. The conventional figure    (large shapes) is actually ground, and the conventional ground (small anomalies) is figure. The task    therefore measures whether the agent can dynamically re-assign figure/ground roles based on predictive    relevance rather than sensory prominence alone.

4. Generalization beyond surface similarity
   The specific rectangles and color combinations differ across examples. A purely correlational learner    that memorizes specific patterns of colored blocks cannot reliably extrapolate to new grids with novel    distractor configurations. Successful performance requires isolating the abstract structural dependency:    the output is a digital straight segment connecting the two unique colors.

In essence, the task concretizes philosophical debates about causation and perception: it asks whether the system treats explanation as 'finding the generative mechanism that would survive under counterfactual changes' rather than 'finding whatever pattern currently stands out in the data'.

### Epistemic Chain of Custody
This task family is defined over grids that contain exactly two singleton cells (colors 1 and 2) and a collection of large, colorful distractor rectangles. The singletons are the causal seeds: their positions determine the output, which is a Chebyshev-shortest 8-connected path in color 5 connecting them on a zero background.

Formally, for each instance we select seed positions s1 and s2, compute the output Y by drawing the path between them, and only then sample distractor rectangles D independently of the seeds. The input X is constructed by placing the seeds and distractors on a zero background. Thus Y = f(s1, s2), and D is independent of (s1, s2). Consequently, any function of D alone is independent of Y, and the mutual information I(D; Y) is zero.

Given the full input X, the minimal sufficient statistic for predicting Y is precisely the pair of seed positions (s1, s2). Any solver that fails to identify these seeds cannot, in general, reconstruct Y: for a fixed distractor configuration D, many different seed placements yield different outputs. Conversely, once (s1, s2) are known, Y is uniquely and deterministically determined by the path-drawing rule.

A memorization or narrow pattern-matching strategy that attempts to map raw inputs X to outputs Y without isolating (s1, s2) will not scale over the task family. The space of possible distractor patterns is large, and small changes in seed positions systematically alter the output while distractors may remain similar. Thus, any low-capacity pattern-matcher that does not effectively extract the singletons must fail on many instances.

To succeed robustly, a solver must:
1. Identify that colors 1 and 2 are unique singletons across the grid.
2. Compute their coordinates and relative displacement.
3. Apply the counterfactually stable rule: draw the minimal 8-connected path between them in color 5.

Any alternative hypothesis that ties the output to distractor properties (such as the sizes, positions, or colors of the large rectangles) will be falsified by other members of the task family where these properties vary independently of the seeds. Therefore, the solver is epistemically compelled to discover the causal mechanism linking the two singleton seeds to the output path, exercising causal reasoning, selective attention, and figure/ground segregation.

---

## Task: `auto_causal_disentanglement_9c298114`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task probes whether a system can separate causal relevance from perceptual salience in a highly structured but visually cluttered environment.

At an intuitive level, the grid presents a 'scene' composed of several large, colourful objects and one small, easily-overlooked object. The transformation rule asks: 'Which object actually matters for the outcome?' The correct answer is always the smallest connected component, regardless of its colour or position, and regardless of the sizes, colours, or placements of the other objects.

Solving the task requires:

- Causal reasoning: The system must infer that the output is determined by an abstract relational property (being the uniquely smallest component) rather than by low-level coincidences such as 'brightest colour,' 'central location,' or 'largest object.' Only by hypothesizing and testing that size-minimality of a component is the determinant can it explain all training input–output pairs consistently.

- Selective attention and executive inhibition: The large rectangles are deliberately more visually salient (they span many cells and use strong colours). A naïve pattern recognizer is attracted to these features, yet they do not causally affect the output. The system must selectively attend to all components, compute their sizes, and inhibit the instinct to prioritise the largest or most colourful structures.

- Figure/ground segregation: The system must parse the grid into distinct connected components (figures) against a zero background (ground). Only after successfully segmenting objects can it reason about their relative sizes and crop the correct one.

By forcing the solver to focus on a small, structurally defined figure while ignoring large distractors that share the same colour palette and visual style, the task operationalizes the notion of causal disentanglement in a minimal, discrete setting that still captures essential ingredients of real-world causal perception.

### Epistemic Chain of Custody
1. Formal mechanism and invariants

- The output is defined purely as the bounding-box crop of the uniquely smallest 4-connected non-zero component in the input grid.
- The generator first constructs this small component and then overlays multiple large rectangular components (distractors) that:
  - do not overlap the small component,
  - are strictly larger in cardinality,
  - can share colours with the small component,
  - can vary arbitrarily in position, size, and colour without affecting the output.

Therefore, for any fixed small component, the mapping from full grid to output is invariant under all modifications of the distractors that preserve non-overlap with the small component. This makes the distractors formally causally irrelevant.

2. Necessity of identifying the causal feature

- Across the three training examples, the large distractors:
  - differ in spatial configuration,
  - differ in colours,
  - sometimes share colours with the small component.
- Yet the outputs always:
  - isolate the smallest component,
  - match its local shape and colour pattern exactly,
  - ignore all distractor placements and colours.

Any hypothesis that ties the output to a particular colour, location, or large shape is immediately falsified by at least one training pair. The only consistent explanation is that the smallest connected component is causal.

3. Why simple pattern memorisation fails

- The training set contains only three input–output pairs, while the space of possible distractor configurations is combinatorially vast.
- For each training input, there exist many alternative inputs obtained by altering only distractors (e.g., moving or recolouring one rectangle). All such counterfactual inputs would, by construction, share the same output according to the ground-truth rule.
- A solver that merely memorises pixel-wise input–output correspondences cannot assign a unique output to these unseen but structurally admissible variants. To succeed on the test example—which uses a new spatial configuration of distractors—it must have internalised an invariant rule that ignores distractors and attends to the smallest component.

4. Why narrow pattern-matching is insufficient

- Shape templates tied to specific positions or colours fail because:
  - The smallest component changes shape, colour, and location across training examples.
  - At least one distractor shares the colour of the small component, so 'crop the region of colour X' is incorrect.
- The only pattern that generalises is an abstract structural one: 'Find all connected components; pick the one with minimum size; crop its bounding box.'

Implementing this pattern requires:
- Segmenting the grid into objects (figure/ground segregation).
- Computing and comparing component sizes (relational, not purely local).
- Ignoring visually larger and sometimes same-colour components (executive inhibition of salient but non-causal features).

5. Causal reasoning as the unique explanatory model

- The mapping from inputs to outputs can be explained compactly by a causal story: the smallest object in the scene causes the output; everything else is noise.
- Any alternative model that treats distractors as relevant must introduce arbitrary, brittle conditions to fit all training examples, and will predict different outputs under simple counterfactual modifications of distractors, contradicting the generator’s definition.
- Thus, a system that robustly solves this task must, implicitly or explicitly, perform causal disentanglement: it identifies the minimal structural cause of the output and suppresses attention to salient but irrelevant distractors.

---

## Task: `auto_causal_disentanglement_9e5cbcbc`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task family evaluates causal disentanglement by forcing a solver to treat a small region of the minimal non-zero color as the only causally efficacious structure in an otherwise cluttered scene. Each grid is dominated by large, visually salient colored regions (rectangles of higher color values) that are systematically irrelevant to the output. The correct transformation isolates the comparatively tiny cluster of the minimal color, crops its bounding box, and suppresses all other colors to background.

To succeed, a system must resist natural but misleading perceptual heuristics such as 'attend to the largest blob,' 'attend to the most frequent color,' or 'attend to the brightest color.' Instead, it must discover that a subtle, low-contrast minority pattern is the invariant cause of the output across differing contexts. This directly exercises selective attention (focusing on a small set of pixels), executive inhibition (actively ignoring highly salient distractor structures), and figure/ground segregation (identifying the small causal figure against a noisy ground).

Because the generator can produce arbitrarily many variants in which the distractor rectangles vary widely in size, color, and location while the underlying transformation rule remains fixed, the only stable explanation that aligns all input–output pairs is the one that attributes causal significance to the minimal-color cluster and none to the distractors. This makes the task a targeted probe of causal reasoning and disentanglement, rather than a test of rote pattern association or template matching.

### Epistemic Chain of Custody
1. Formal causal rule. For any input grid, define the set of non-zero colors C. Let c* = min C. Let S be the set of all cells whose value equals c*. Let B be the minimal axis-aligned bounding box enclosing S. The output grid is exactly the subgrid corresponding to B, with all cells inside B that are not equal to c* replaced by 0. Thus the output is a segmentation-and-crop of the minimal-color structure.

2. Generator factorization. The generator constructs each instance in two logically separated stages: it first samples a small configuration of cells with value 1 (the causal layer), constrained so that their bounding box occupies only a small portion of the full grid; it then samples one or more large, high-contrast rectangular regions with colors strictly greater than 1 and paints them into currently empty (0-valued) cells (the distractor layer), never overwriting any 1-valued cell. The output is computed from the full grid by the rule in (1), but this rule depends only on the positions of the minimal-color cells.

3. Zero mutual information of distractors with the output. By construction, the minimal non-zero color is always 1. The mapping from input to output depends exclusively on the set of positions where the grid equals 1. Given any fixed 1-pattern S, varying the number, positions, shapes, and colors of the distractor rectangles leaves S and its bounding box B unchanged, and therefore leaves the output invariant. Formally, conditional on S, the output is deterministic and the distractor layer is independently sampled; the mutual information between the distractor layer and the output is therefore zero.

4. Subtlety vs. salience. The generator constrains the 1-pattern to occupy a small bounding box (for example, at most 3×3 cells) inside a larger grid that may be dominated by large rectangles of other colors. Visually, the distractors are both larger in area and use higher numeric color codes, making them far more salient under simple heuristics (largest blob, most frequent color, brightest color, etc.) than the 1-pattern. This ensures that naive attention mechanisms are drawn toward features that are causally irrelevant.

5. Necessity of causal disentanglement for generalization. Across diverse training examples drawn from this generator, the distractor layer changes arbitrarily while the rule relating the 1-pattern to the output remains fixed. Any hypothesis that ties the output to properties of the distractors (their size, color, position, or relation to the borders) will inevitably be falsified by some other sample from the same generator, because the distractors are sampled independently of the 1-pattern. The only hypotheses that remain consistent across the full support of the generator are those that (a) identify the minimal non-zero color and (b) crop its bounding box while ignoring all other structures.

6. Infeasibility of narrow pattern-matching as a universal solution. Although any finite benchmark can be memorized, the generator defines an unbounded family of instances: the 1-pattern can appear at many locations, with varying shapes within its small bounding box, and the distractors can vary combinatorially in number, size, location, and color (subject only to not overwriting 1s). There is no finite template library that can cover this space. A policy that simply memorizes input–output pairs or matches superficial patterns of the largest or most colorful regions cannot extend to all grids consistent with the generator. To systematically succeed on the distribution, a solver must implement a form of causal reasoning: discover which subset of features (the minimal-color cluster) is invariantly predictive of the output and actively ignore the rest. This is exactly the cognitive skill of causal disentanglement that the task is designed to measure.

---

## Task: `auto_causal_disentanglement_a800db64`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal reasoning under distraction and the associated cognitive operations of selective attention, executive inhibition, and figure/ground segregation. The puzzle presents a cluttered scene full of large colorful shapes, but only a tiny configuration of cells with color 1 is actually responsible for the output. A solver must discover that these subtle 1-colored cells are the causal drivers of the transformation, while the prominent shapes are irrelevant noise.

The task targets the distinction between mere correlation and causation. It does so by varying the distractor structures arbitrarily while keeping the transformation rule based on color-1 cells fixed. Any hypothesis that bases the output on the size, location, or color of the distractors will fail on some instances, because the output is invariant under perturbations of these salient objects. The only stable, counterfactually robust explanation is that the output is the minimal bounding box containing all color-1 cells, preserving their pattern and ignoring everything else.

This requires the agent to treat the tiny 1-colored pattern as the figure and the large colorful rectangles as ground, despite their higher visual salience. In human cognitive terms, solving the task robustly requires controlled attention, inhibition of distraction, and an understanding of which features are causally relevant to the observed transformation.

### Epistemic Chain of Custody
The task's epistemic chain of custody rests on a formally specified generative process that ensures only a specific subtle feature (the color-1 cells) is causally linked to the output, while all other salient structures are causally irrelevant.

Each example is generated in three stages. First, a small set of 2–3 cells is chosen and colored with value 1. From these cells, the minimal axis-aligned bounding box is computed. Second, the output grid is defined exactly as the crop of this bounding box from the input, keeping the pattern of 1s and turning any non-1 cells inside the crop to 0. Third, multiple large, colorful distractor rectangles with colors 2–9 are added at random locations with the sole constraint that they never overlap the seed bounding box. These steps guarantee that the output depends only on the geometry of the 1-colored cells and never on the distractors.

Formally, let S be the set of positions of color-1 cells and D be the configuration of all distractor rectangles. The generator ensures O = f(S) for some deterministic cropping function f, and for any D consistent with the non-overlap constraint, the output remains f(S). Thus P(O | S, D) = P(O | S), and the mutual information I(O; D | S) is zero. Any strategy that bases its predictions on properties of D (such as the size, color, or placement of large rectangles) will fail under interventions on D, which are exactly what occur across different instances from the generator.

Moreover, trivial memorization or narrow pattern-matching is not a reliable solution strategy. Local or global pixel patterns involving distractors are not stable across instances, and the test example changes distractor configurations in ways that break such heuristics while preserving the rule based on color 1. To succeed on unseen inputs drawn from this generator, a solver must identify color 1 as the causal feature, compute its minimal bounding box, and crop accordingly. This necessarily involves selective attention to the subtle causal structure, inhibition of the salient but irrelevant distractors, and a form of causal reasoning that distinguishes which input features actually determine the output.

---

## Task: `auto_causal_disentanglement_a8eef22f`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task probes an agent's capacity for causal reasoning with selective attention and executive inhibition. The grid is constructed so that the visually dominant elements—large, colorful interior rectangles—are entirely non-causal with respect to the output. Instead, the true causal determinants are two subtle border 'seed' cells of a shared color: one on a horizontal border and one on a vertical border. These seeds jointly determine the color and center of a cross that must be drawn in the output.

To succeed, a learner must discover that the border seeds, not the salient interior structures, govern the transformation. This requires forming and testing hypotheses about which features are sufficient to explain the input-output relation across examples. As distractor shapes, sizes, and colors vary arbitrarily while the seed rule remains invariant, any model that confuses salience with causality will misgeneralize. The task thus mirrors real-world causal inference, where highly visible events may be irrelevant and subtle cues can be the true drivers.

Philosophically, the task operationalizes the distinction between appearance and explanation: the agent must treat attention-demanding interior patterns as epistemically secondary and focus instead on minimally sufficient structures at the periphery. This embodies causal sufficiency and minimality: the border seeds fully determine the output, and no additional information from the interior contributes. An agent that solves the task demonstrates not only pattern recognition but the capacity to reject compelling but spurious regularities in favor of a lean, explanatory mechanism that survives counterfactual variation.

### Epistemic Chain of Custody
The generator enforces a strict separation between causal features and distractors. Each input grid is decomposed into border cells S and interior cells D. Two border cells of a shared color c are placed: one as a unique singleton on a horizontal border (top or bottom), and one as a unique singleton on a vertical border (left or right). These 'seed' cells determine the output Y: the row of the vertical seed and the column of the horizontal seed define the center of a cross, and the cross is drawn entirely in color c. Formally, Y is a deterministic function of S alone: Y = f(S).

Interior distractor rectangles D are then generated independently of S, constrained only not to touch the border. They may vary arbitrarily in number, size, location, and color, and may even include the causal color c, but never alter the border configuration. Because the output depends only on S, the mutual information I(D; Y) induced by the generator is exactly zero. Changing D while holding S fixed leaves Y unchanged. Consequently, any strategy that treats properties of D —such as the largest rectangle, most frequent color, or centroids of blobs—as predictive of Y will fail under distributional variation.

To generalize, a solver must discover that: (1) the color of the output cross is the unique color that appears exactly once on some horizontal border and exactly once on some vertical border; and (2) the cross's row and column are given by the row of the vertical-border seed and the column of the horizontal-border seed. This requires integrating information across entire edges, not just local patches, and combining orthogonal evidence (horizontal and vertical) to infer a single intersection point. Such reasoning cannot be captured by purely local pattern-matching or by memorizing specific grid configurations, because grid sizes, colors, seed positions, and distractor arrangements vary.

The only stable hypothesis consistent with all training examples and guaranteed to extend to new instances is the border-seed mechanism. The epistemic chain of custody is therefore clear: the geometry and generation process collectively guarantee that the solver must isolate and exploit the causal border features while inhibiting the influence of salient but statistically and causally irrelevant interior structures. Any successful solution embodies genuine causal disentanglement rather than reliance on incidental correlations.

---

## Task: `auto_causal_disentanglement_ad88d996`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
The cognitive skill targeted here is causal disentanglement under distraction.

Inputs contain many large, colorful shapes that are visually salient but causally irrelevant, and a single subtle relational cue: a unique color that appears in at least one diagonally adjacent pair. The output depends only on the color participating in this diagonal adjacency. To solve the task, a model must infer that this small relational pattern, and not any large shape, frequency, or positional feature, is what determines the output across examples.

This setup directly exercises causal reasoning: the solver must search for a feature whose presence and identity systematically co-vary with the output color under wide variation of other grid properties. It also tests selective attention and executive inhibition, because the solver must ignore more salient but non-predictive aspects of the grid (like the biggest object or the rarest color) in favor of the structurally subtle diagonal relation. Finally, it demands figure/ground segregation: the solver must treat the unique diagonal relation as the 'figure' and the large distractor structures as 'ground' and discard them when forming the mapping from input to output.

### Epistemic Chain of Custody
The epistemic chain of custody specifies how the generator enforces that a successful solver must exercise causal disentanglement rather than exploit superficial patterns.

1. Formal causal mechanism:
   Each grid G is a matrix over digits 0–9. The generator enforces that there is exactly one color c* such that G contains at least one pair of diagonally adjacent cells of color c*, and no other color has any diagonal same-color adjacency. The task mapping f(G) is to output a 2×2 grid uniformly filled with c*. Thus, by construction, the only invariant link between input and output is the identity of the color that participates in diagonal adjacency.

2. Independence of distractors from the output:
   The generator first selects the causal color c* uniformly and independently, then selects a distinct decoy color d. It plants a diagonal pair of c* and a non-diagonal pair of d. It then samples several large distractor shapes (rectangles, bars, plus-shapes) with colors drawn from all digits except d, placing them without reference to c*. Finally, it rejects any grid where some color other than c* has diagonal adjacency. Because the distractor generation process depends only on d (which is itself sampled independently of c*), the distribution over distractor configurations is the same for every possible c*. Hence, the distractors have zero mutual information with the output color in the generative sense: no statistic of the distractors can reliably predict the output.

3. Disallowing shortcut rules:
   The generator also constructs decoy regularities that explicitly break cheap heuristics:
   - A decoy color d appears exactly twice but is never diagonally adjacent, so the rule 'pick the color that appears twice' fails.
   - Large objects in the grid are distractors with arbitrary colors; the largest-area color changes across instances and is typically not c*, so 'pick the color of the largest shape' fails.
   - The rarity or frequency of c* is unconstrained beyond its involvement in at least one diagonal pair, so 'pick the rarest color' or 'pick the most frequent color' are not stable across examples.
   - The location of the diagonal pair of c* varies across grids, and distractors can appear anywhere, so location-based heuristics like 'topmost nonzero color' or 'leftmost large object color' also fail.

4. Necessity of relational reasoning and inhibition:
   Because the only grid feature that consistently determines the output is the presence of diagonal adjacency for a unique color, and because distractors are generated independently and vary widely, any solver that generalizes from the three training examples to the held-out test must infer this relational property. Memorizing the training inputs is infeasible for generalization because the test grid introduces new distractor arrangements and potentially different grid sizes and locations of the diagonal pair. Template matching on raw pixel patterns fails for the same reason: the combinatorial space of distractor configurations far exceeds what can be covered by finite templates. Only a representation that explicitly captures and reasons about the diagonal adjacency relation can reliably map inputs to outputs.

Thus, the task construction guarantees that success requires identifying the causally relevant micro-pattern (diagonal adjacency of a unique color) and inhibiting attention to the more salient but irrelevant distractor structures, directly operationalizing the targeted cognitive skill of causal disentanglement.

---

## Task: `auto_causal_disentanglement_b0782fe0`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal disentanglement: a system’s capacity to separate truly generative features from merely correlated—or more dangerously, more salient—features.

Ordinary perceptual systems are biased toward high contrast, large shapes, and frequently occurring patterns. In this grid family, those biases are intentionally made misleading: the most visually prominent elements (the large colored rectangles) are causal dead ends, while the actual mechanism is driven by two small, easily overlooked anchor pixels.

To solve the task reliably, a learner must:

1. Perform causal reasoning over features.
   The learner is not merely asked to compress input to output but to identify which features systematically affect the output. Given multiple training pairs, the only stable functional dependency is from the positions of the two cells of color 1 to the output’s shape (orientation and length). Every other visible property—rectangle colors, sizes, positions—is deliberately randomized, ensuring that no robust functional mapping can be built on them.

2. Exercise selective attention and executive inhibition.
   Because distractors are large, bright, and numerous, they attract any naive pattern-matching scheme. A model that simply correlates salience with relevance will overfit to irrelevant rectangles. Successful performance requires a kind of executive control: the capacity to inhibit these salient, but uninformative, signals and to attend to the sparse, low-salience anchor pixels that actually drive the outcome.

3. Perform figure/ground segregation under adversarial conditions.
   The task reverses normal figure/ground expectations. The “ground” (background plus big colorful shapes) visually dominates while the “figure” (two small anchors) is minimal. To succeed, the learner must reconstruct a figure that is defined relationally (two points and a connecting segment) from a cluttered scene, while treating the large decorative blocks as part of the irrelevant ground.

4. Infer invariances and canonical forms.
   The output normalizes away absolute position, retaining only relative orientation and distance. This demands an understanding that what “matters” is not where in the grid the anchors appear, but how they are related. Such invariance is a hallmark of higher-level causal understanding: the learner grasps the transformation as a structural mapping, rather than memorizing pixel-level coincidences.

In human cognitive terms, the task stands at the intersection of causal discovery and attentional control: it rewards explanations that are sparse and invariant and penalizes those that are overfitted to surface salience. Any competent AGI should be able to isolate such deep regularities despite adversarial clutter; failure here would indicate a fragile reliance on pattern-matching without genuine causal abstraction.

### Epistemic Chain of Custody
Formal task definition

- Input: a finite grid G: {0,...,H-1} × {0,...,W-1} → {0,...,9}.
- There exist exactly two positions a1, a2 such that G(ai) = 1 and all other positions of value 1 are absent.
- Either:
  - Horizontal case: a1 = (r, c1), a2 = (r, c2), c1 ≠ c2, distance |c1 - c2| ≥ 2, or
  - Vertical case: a1 = (r1, c), a2 = (r2, c), r1 ≠ r2, distance |r1 - r2| ≥ 2.

The output mapping f is:

- Horizontal: output grid O has shape 1 × L, where L = |c1 - c2| + 1, and O(0, j) = 1 for all j in [0, L-1].
- Vertical: output grid O has shape L × 1, where L = |r1 - r2| + 1, and O(i, 0) = 1 for all i in [0, L-1].

Distractors: colored rectangles of values in {2,...,9} placed independently of the anchors (subject only to not overwriting them).

Why the causal skill is required, not optional

To solve the task in general—not just for a fixed finite set of examples—a solver must infer the function f that maps anchor positions to outputs. The key epistemic facts are:

- The output uses only color 1, never colors 2–9.
- The dimensions and orientation of the output are determined solely by:
  - whether the two anchor cells share row or column, and
  - their distance along that shared axis.
- The locations, sizes, shapes, and colors of distractors are random and uncorrelated with:
  - whether the case is horizontal or vertical,
  - the distance between anchors,
  - the final output size.

Thus, for any two inputs that share the same two anchor coordinates but differ arbitrarily in distractors, the generator will always produce the same output.

Formally, let:

- A denote the random variable encoding anchor positions,
- D encode all distractor parameters (rectangle colors, sizes, placements),
- O encode the output grid.

By construction:

1. O = f(A), a deterministic function of A only.
2. D is sampled conditionally independent of O given A:
   P(D | A, O) = P(D | A)
3. Therefore:
   P(O | A, D) = P(O | A)
   ⇒ I(D; O | A) = 0
   and marginally, I(D; O) = 0 under the generator’s distribution.

Any solver that meaningfully generalizes beyond the training examples must therefore exploit a dependency of O on A, not on D.

Why narrow pattern-matching or memorization cannot suffice

- The training set contains only 3 examples, but the generator’s support includes many more:
  - multiple grid sizes (within a range),
  - arbitrary anchor positions subject to alignment constraints,
  - exponentially many combinations of distractor rectangles.

- A pattern-matcher that encodes relationships between distractor shapes and outputs will be brittle:
  - Changes in rectangle colors or sizes will break any such heuristics.
  - Since distractors are sampled randomly and independently of the output, no fixed rule involving them can be both simple and consistently correct on the generator’s full support.

- The only compact rule that fits all possible inputs is:
  “Find the two cells of color 1; determine if they share row or column; compute their Manhattan distance along that axis; output a canonical line of that length and orientation at the top-left.”

This rule is precisely what a causal explanation of the data would produce: it identifies a minimal set of variables (the anchor positions) that deterministically generate the output and declares everything else noise.

Inhibition of irrelevant but salient features

Because rectangles are large, contiguous, and colorful, any naive spatial heuristic (e.g., “the longest rectangle determines the length of output”) will appear plausible on some samples but will fail catastrophically on others. A system that solves the task must override these tempting but invalid correlations and restrict attention to the small, scattered anchor pixels. This is exactly the functional role of executive inhibition in human cognition.

Figure/ground segregation is structurally encoded

The distinction between “figure” (anchors) and “ground” (rectangles + background) is not given directly by low-level salience but by functional necessity: only figure elements affect the outcome. The generator guarantees that anything large and obvious is, by design, functionally irrelevant. Therefore, a solver that achieves robust performance must reconstruct this figure/ground structure from the causal role of features, not from raw appearance, thereby exercising the skill of figure/ground segregation guided by causal reasoning.

---

## Task: `auto_causal_disentanglement_bcf8c9c2`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task probes the ability of a system to perform causal disentanglement under distraction. The grid is constructed so that visually salient, large rectangles of bright colors dominate the scene, while the true causal signal is a single color that appears exactly twice. To produce the correct output, a solver must ignore the large, highly visible distractor structures and instead detect the unique rare-pair color, determine the coordinates of its two occurrences, and compute the axis-aligned span between them. The output grid's size and content depend solely on this span and the rare-pair color, not on any of the distractor shapes.

Philosophically, this setup models the difference between correlation and causation. Large distractor blocks are tempting candidates for naive correlational rules, yet they are systematically uninformative about the output across instances. The only invariant predictive relationship is between the rare-pair pattern and the output. A system that solves this task must therefore form and test a hypothesis akin to: 'the mechanism depends on whichever color appears exactly twice, and on the geometry between those two cells.' This demands causal reasoning, selective attention, and executive inhibition over salient but misleading cues.

### Epistemic Chain of Custody
The epistemic structure of the task can be decomposed into three components: the causal signal A (rare-pair color and its two coordinates), the distractor configuration D (large rectangles of unrelated colors), and the output O. The generator first samples A, then samples D independently of A (except it cannot overwrite the two rare-pair cells), and finally defines O as a deterministic function of A alone: O = f(A). Thus, conditional on A, the distractors are statistically independent of the output: P(O | A, D) = P(O | A). This guarantees that any apparent correlation between distractors and outputs in a finite sample is spurious and will break under distributional variation.

To succeed generically, a solver cannot rely on simple correlational heuristics such as 'use the color of the largest rectangle' or 'use the most frequent non-zero color'. By construction, the largest rectangles and most frequent colors belong to the distractor set and are independent of the rare-pair color. Similarly, cropping around salient blocks or scanning for the top-most color fails, because rare-pair positions are not constrained to occupy any consistent extremal location. Over the combinatorially large space of possible distractor configurations, memorizing input-output pairs or matching templates for entire grids is intractable and non-generalizable.

The only stable rule that explains all instances is: identify the unique non-zero color that appears exactly twice, compute the axis-aligned span between its two occurrences, and fill a new grid of that size with that color. Implementing this rule requires global counting (to detect the rare pair), geometric reasoning (to compute the span), and selective inhibition of salient distractors. Therefore, under the intended task distribution, any system that reliably solves new instances must exercise the targeted cognitive skills of causal reasoning and causal disentanglement.

---

## Task: `auto_causal_disentanglement_bf7c54be`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task evaluates 'executive inhibition' and 'selective attention'. In complex environments, salient stimuli (large, colorful blocks) often capture bottom-up attention but may be causally irrelevant to the goal. A general intelligence must suppress the impulse to model the high-variance distractors and instead isolate the subtle, invariant causal anchor (the blue pixel) that determines the transformation logic. This mirrors the scientific challenge of signal extraction from noise.

### Epistemic Chain of Custody
The task is constructed such that the output grid is a deterministic function solely of the 1x3 horizontal triplet containing the color 1 (the anchor). The distractors are generated via a stochastic process independent of the [C1, 1, C2] triplet. Mathematically, the mutual information I(Output; Distractors) is zero. A solver cannot succeed by pattern-matching the large blocks, as their properties vary randomly and provide no predictive power. The solver is forced to identify the unique, small anchor (color 1) and learn the relative spatial extraction rule.

---

## Task: `auto_causal_disentanglement_c5431201`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task isolates the cognitive faculty of executive inhibition. In real-world causal inference, agents are often overwhelmed by 'loud' features—variables with high variance and visual saliency (like the large blocks here) that are nevertheless non-causal. AGI requires the ability to disentangle the 'signal' (the subtle 1x1 beacons) from the 'noise' (the salient blocks), even when the noise consumes a majority of the bandwidth. It tests if a model can suppress the heuristic of 'transforming the largest object' in favor of 'modeling the consistent relationship'.

### Epistemic Chain of Custody
1. The distractor blocks are generated using a stochastic process (random colors, sizes, and locations) that is statistically independent of the beacon coordinates.
2. Mutual Information Check: Given the distractors, the probability of any output state is uniform (P(Output|Distractors) = P(Output)), fulfilling the zero mutual information invariant.
3. Geometric Uniqueness: The 3x3 output dimensionality is a compressed representation that cannot be derived from the distractors without arbitrary scaling or cropping, whereas the beacon relationship provides a precise, minimal logical mapping.
4. Deterministic Causal Core: The relationship between the two beacons (row, column, or diagonal alignment) exhaustively determines the 3x3 output configuration.

---

## Task: `auto_causal_disentanglement_c7ae2b6d`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal disentanglement under attentional distraction.

A general intelligent system faced with these grids is confronted with two competing hypotheses about what determines the output:
1) a salience-based hypothesis, in which the output is derived from the largest or most visually prominent structures (the big colored rectangles), and
2) a causal-structure hypothesis, in which the output is derived from a small, non-obvious structure that systematically explains the mapping from inputs to outputs across examples.

Because the distractors are large, colorful, and occupy much of the grid, they exert strong bottom-up visual salience. However, in this task, those salient features are causally inert with respect to the output.

To solve the task, a system must engage selective attention (searching beyond the dominant rectangles to detect the minority 3-pixel L), exercise executive inhibition (suppressing initially plausible but wrong hypotheses involving large rectangles), and perform causal reasoning (inferring from multiple examples that the only consistently explanatory feature is the unique color that appears exactly three times in an L-shape). It must also perform figure/ground segregation, treating the sparse L-pattern as figure against the large rectangular ground.

Philosophically, this mirrors scientific inference: salient patterns can be spurious, while the true causal mechanism can be subtle and hard to perceive. Discovering the true rule requires looking past what is most visually or statistically prominent and isolating the minimal structure that is both necessary and sufficient to explain the outcomes.

### Epistemic Chain of Custody
The generator defines a precise causal structure that forces a solver to identify the minority L-pattern and ignore distractors.

1) Generative model:
- Start with a 7x7 grid of zeros.
- Choose a key color c* in {1,...,9}.
- Place exactly three cells of color c* in an L configuration at positions (r, c), (r+1, c), (r, c+1), ensuring count(c*) = 3 and no other cell has color c*.
- Add distractor rectangles with colors different from c*, each rectangle covering at least 4 cells (e.g., 2x2, 2x3, 3x3). These rectangles do not overlap the L, and each distractor color appears at least 4 times in total.
- The output is then defined as the 2x2 grid fully filled with color c*.

2) Independence:
Write the input grid G as (L, D), where L encodes the minority L (its color and location) and D encodes all distractor rectangles. The output Y is a deterministic function of L alone: Y = f(L), obtained by finding the unique color with count 3 and completing the 2x2 block. The distractors D are generated independently of c* (aside from avoiding overlap and excluding c* from distractor colors) and their positions, sizes, and colors do not affect the definition of Y. Thus, I(Y; D) = 0 under the generative model.

3) Failure of distractor-based heuristics:
Any heuristic that bases the output on the largest rectangle, the most frequent color, or other salient distractor features has no stable justification: for a fixed L, distractors could be rearranged arbitrarily without changing Y. Therefore, any rule that depends on D will fail on some inputs from the same generator.

4) Necessity of identifying the minority L:
The only invariant across examples is the presence of a unique color with exactly three instances forming an L-shape, and the output is always the completed 2x2 square of that color. To generalize beyond the training examples, a solver must detect the frequency constraint (count=3), the geometric L pattern, and the completion rule. That is exactly the causal feature the generator uses.

5) Memorization insufficiency:
Because there are many possible choices of c*, L positions, and distractor layouts, the input space is large. Memorizing a few training pairs cannot cover this space. A robust solution must learn the underlying causal rule rather than overfitting to particular distractor configurations.

---

## Task: `auto_causal_disentanglement_cb71b422`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe causal disentanglement in a visual domain. Each input grid contains large, perceptually salient rectangles that are non-causal distractors, and a single subtle 2x2 checkerboard motif that fully determines the output. The mapping from input to output requires the solver to identify which structure is causally responsible for the output and to inhibit attention to salient-but-irrelevant distractors. The output always encodes only the colors and arrangement of the checkerboard motif, while the rectangles vary independently of the output. This forces a system to distinguish genuine causal structure from spurious correlations. By requiring the solver to ignore the large rectangles and instead focus on the small motif that consistently predicts the output, the task directly targets causal reasoning, selective attention, and figure/ground segregation.

### Epistemic Chain of Custody
Formally, the generator first samples the colors and position of a unique 2x2 checkerboard motif, then deterministically defines the output as a demixed 2x2 grid that depends only on these two colors. After fixing the output, the generator independently samples multiple large, solid-colored rectangles and places them on the grid with a one-cell zero margin around all non-zero regions. This ensures that the rectangles never touch each other or the motif, and that any 2x2 subgrid fully inside a rectangle is uniform in color, while any 2x2 subgrid involving background contains at least one zero. Consequently, the only 2x2 subgrid with four non-zero cells and two distinct values arranged as a checkerboard is the unique motif. Because the rectangles are chosen independently of the motif colors, their pixels have zero mutual information with the output. Across the full task distribution, grid sizes, motif positions, motif colors, and distractor configurations vary widely, making memorization of global patterns or salience heuristics insufficient for generalization. The only hypothesis stable across instances is: locate the unique 2x2 checkerboard and map it to a 2x2 grid of homogeneous rows. Any solver that succeeds on unseen instances must therefore implement a mechanism equivalent to identifying the causal motif, ignoring the distractors, and applying the demixing rule, thereby exercising causal reasoning and selective attention.

---

## Task: `auto_causal_disentanglement_cbea55b8`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe a system’s ability to distinguish causal relevance from perceptual salience in a controlled micro-world.

In natural cognition, agents are constantly faced with scenes rich in irrelevant but salient detail. Robust reasoning requires:
- Causal reasoning: identifying which features of the environment actually generate observed outcomes.
- Selective attention: focusing on those causal features while suppressing attention to distractors.
- Executive inhibition: actively ignoring patterns that are eye-catching but mechanistically inert.

In this task, the agent sees large, bright rectangles and two tiny low-colored pixels. The rectangles are compelling candidates for a rule-based mapping to outputs: they are big, structured, and regular. Yet the true rule ignores them entirely and depends only on the relative positions and colors of the two small pixels.

By forcing the solver to discover that the output is a code for the direction and color-difference relation between these two low-colored markers, the task instantiates a microcosm of causal inference: the agent must reason that the correct explanatory variables are the locations and colors of the markers, not the dominant structures in the scene.

The representational scheme of the output (a 1×3 code encoding vertical direction, horizontal direction, and color difference) is intentionally abstract. It is not a straightforward “copy” or “mask” of any visible shape. Instead, it functions as a compact causal summary: “From the lower-colored marker to the higher-colored marker, go up/down/same and left/right/same, and here is how their colors differ.” Thus the task interrogates not just perception, but the ability to map visual relations into an abstract code, a hallmark of higher-order causal reasoning in structured environments.


### Epistemic Chain of Custody
The epistemic chain of custody is the formal argument that:
1. The only stable regularity linking inputs to outputs across the task family is the causal rule over the two markers.
2. Any method that solves the task across novel instances must, in effect, recover and use this rule (or an equivalent one), not some spurious pattern over distractors.

(1) Controlled generative structure:
- The generator first chooses the two low-colored causal markers (positions and colors), then deterministically computes the output from them, and only then samples and inserts distractor rectangles.
- The rectangles are chosen with independent random parameters (positions, sizes, colors) subject only to non-overlap with the markers and grid bounds.
- Thus the data-generating graph has the structure:
  Markers → Output
  Markers → Input ← Distractors
  where the Input is the visual superposition of markers and distractors. There is no arrow from distractors to the output.

(2) Formal invariance and variability:
- For fixed marker positions and colors, the output is invariant under any change to the distractor rectangles.
- Conversely, changing markers (positions/colors) while keeping distractors fixed typically changes the output.
- The family of possible distractor configurations is combinatorially huge compared to the number of training examples, providing ample capacity to vary distractors while holding outputs fixed.

(3) Suppression of alternative hypotheses:
- Any distractor-based hypothesis (for example, encoding the color or geometry of the largest rectangle) will be unstable under the generator’s distribution, because distractor colors, positions, and shapes vary freely and are not tied to the code [v, h, d].
- Under the generator, there exist many grids with identical distractor structures but different marker relations, and hence different true outputs. Such hypotheses would be falsified by additional samples from the same distribution.

(4) Necessity of marker-based reasoning:
- The only global invariant linking input to output across this family is:
  (a) Extract the two cells whose colors lie in {1,2,3}.
  (b) Order them by color value.
  (c) Compute the sign of the row and column displacement and the color difference mod 3.
  (d) Emit [v, h, d].
- Any method that generalizes correctly to new instances drawn from this generator must extract the locations of these two special pixels, their relative positions, and their color ordering.

(5) Resistance to pure memorization / narrow pattern matching:
- Because distractors vary freely and occupy most of the visible structure, two inputs can be arbitrarily dissimilar at the pixel-level while sharing the same causal code.
- Memorization of specific distractor patterns cannot be extended to unseen inputs, since the space of possible distractor configurations is immense compared to the training set.
- The only regularities that extend beyond individual examples are those relating the subtle causal markers to the abstract 1×3 code.

Therefore, within the formal task family, genuine competence requires disentangling the causal mechanism (markers → code) from a sea of non-causal variation (distractors), exercising exactly the cognitive skills the family is designed to evaluate.


---

## Task: `auto_causal_disentanglement_cfc8e71d`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe whether a system can perform causal disentanglement between genuinely relevant and merely salient features.

In everyday cognition, agents constantly encounter scenes filled with attention-grabbing but irrelevant structure. A competent reasoner must:
1. Form causal hypotheses about which aspects of a situation actually determine a downstream outcome.
2. Test those hypotheses across varying contexts, especially where distractors change but outcomes do not.
3. Inhibit attention to stable yet irrelevant correlations or to visually dominant but uninformative features.

In this grid setting, the large rectangles instantiate visually dominant “objects” that change shape, position, and color across instances. They mimic real-world distractors: big, obvious, and tempting as candidate explanations. The minority triple (three cells of a color that appears nowhere else exactly three times) is structurally subtle but is the only factor that reliably explains the output across all examples.

A system that genuinely understands the transformation must infer that the output is always a minimal crop of exactly three same-colored cells forming a straight bar, and that the color, location, size, and orientation of the distractor rectangles do not explain the variation in outputs.

This requires a kind of miniature scientific reasoning: treat each training pair as a data point, seek a rule that is stable across changing distractors, and reject hypotheses that fail under these variations. It operationalizes causal reasoning, selective attention, and executive inhibition: the solver must focus on the sparse, task-relevant subset of pixels and actively suppress the misleading salience of large rectangular patterns. A system that succeeds here demonstrates more than pattern-matching: it shows an ability to privilege explanatory power over perceptual prominence.

### Epistemic Chain of Custody
Formally, the generator for each instance follows this structure:

1. Sample grid dimensions (H, W).
2. Choose a signal color c_s.
3. Place a contiguous triple of c_s (horizontal or vertical) so that it fits inside the grid and is the only occurrence of that color.
4. Define the output grid as the bounding-box crop around these three cells. This crop depends only on the signal triple.
5. Add distractor rectangles: for each, choose dimensions (>= 2x2), a color c_d != c_s, and a top-left position where it fits without overlapping the signal cells or previous rectangles, then fill that region.

Let T denote the signal configuration (color, orientation, placement), D denote the distractor configuration (rectangles), and Y denote the output grid. Then Y is a deterministic function of T alone (Y = g(T)); D is sampled subject only to simple geometric constraints and has no influence on Y.

By construction:
- Exactly one color has count 3 in the final input grid (the signal color).
- Its three cells are contiguous and collinear.
- Each distractor rectangle uses a different color and covers at least 4 cells, and rectangles do not overlap, so no distractor color can appear exactly 3 times.

Therefore, any correct solver must exploit the unique “3-cells-in-a-line” pattern to recover the output: it must identify the color with frequency 3 and crop its bounding box. No heuristic based on largest object, most frequent color, or centrality can reliably solve the task over the distribution induced by the generator, because the distractor rectangles vary arbitrarily in size, color, and placement while the output remains determined solely by the minority triple.

Because the generator can produce arbitrarily many different configurations (with varying sizes, placements, orientations, and distractors), any strategy based on memorizing particular layouts or overfitting to the training examples will fail on new samples. Robust performance requires isolating the causal pattern—“unique 3-cell collinear bar -> crop”—and treating all other structure as noise. This enforces the exercise of causal reasoning, selective attention to the subtle signal, and inhibition of attention to large but irrelevant distractors.

---

## Task: `auto_causal_disentanglement_d8df6155`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
The core cognitive competence targeted by this task is causal disentanglement under distraction. The grid is deliberately constructed so that the most visually salient structures (large colored rectangles) are not causally responsible for the output, while a small, structurally defined configuration (the border plaque) is. A successful solver must therefore move beyond simple salience-driven heuristics and identify which aspects of the input are genuinely explanatory.

This maps closely to human causal reasoning. In the real world, large or vivid events often draw attention, yet the true causes can be small and subtle. The solver must learn that 'what stands out' is not necessarily 'what matters,' and must instead search for consistent patterns that reliably generate the outcome across different contexts. Here the only such consistent pattern is the unique 3×3 block whose border is color 1 and whose center color matches the output.

The task also stresses selective attention and executive inhibition. The solver must actively ignore the large, bright distractor rectangles when forming a hypothesis. This is not mere feature extraction; it requires suppressing plausible but incorrect rules (e.g., 'take the color of the biggest rectangle') after they are falsified by the training examples. The small plaque is embedded in a cluttered environment, so solving the task requires controlled allocation of attention to the subtle, invariant feature that truly explains the output.

Finally, the transformation enforces figure/ground segregation in an abstract sense. The border plaque plays the role of 'figure': a structured pattern with a coherent internal organization and a stable relationship to the output. The distractor rectangles and background constitute 'ground': they fluctuate arbitrarily and carry no predictive value. To generalize to the test case, the solver must internalize this separation between causal 'figure' and non-causal 'ground,' a hallmark of robust general intelligence.

### Epistemic Chain of Custody
1. Formal characterization of the causal structure
- In every grid, the only cells with value 1 appear in a single 3×3 block.
- Within that block, all 8 border cells are 1, and the center cell has value c ∈ {2,…,9}.
- This configuration exists exactly once in each grid.
- The output is a deterministic function of c alone: a 3×3 grid, all entries equal to c.

2. Formal characterization of distractors
- Distractors are filled rectangles of colors from {2,…,9}, never 1.
- They are placed so as not to overlap the border plaque.
- Their positions, sizes, and colors are sampled independently of c and of one another (modulo the non-overlap constraint).
- Because no other cell uses color 1, no distractor can masquerade as a border plaque.

3. Independence and necessity of the causal feature
- Let X be the input grid, P the plaque center color, D the distractor configuration, and Y the output.
- The generator ensures: X is a function of (P, D); Y is a function only of P; and P and D are independent.
- For any two inputs with the same P but different D, the output Y is identical. Thus any rule that uses D nontrivially will fail on some pair of such inputs.

4. Why the target skill cannot be bypassed by memorization
- The input space is combinatorially vast: even for a fixed grid size, the possible distractor configurations are exponential in the number of cells, and center color c can vary across {2,…,9}.
- The training set provides only a tiny sample of this space (three examples), while the test instance is structurally different (different distractor layout, different plaque position, possibly different grid size).
- A rote memorizer that stores entire input-output pairs cannot generalize to the unseen test grid; the probability that the test grid coincides with a training grid is effectively zero under the construction process.
- A narrow pattern-matcher keyed to specific global layouts (e.g., 'if there is a big rectangle at the top, output color k') will be falsified by at least one training example or by the test example, because distractors are free to vary arbitrarily while the causal rule remains fixed.

5. Why the solver must home in on the causal pattern
- Across training examples, the position, size, and color of large rectangles vary. If the solver hypothesizes that some function of these rectangles controls the output, it will confront counterexamples: changing rectangles while the output remains determined solely by the plaque center color.
- The only invariant relationship is: 'Find the unique 3×3 patch with border 1, read its center color, and output a solid 3×3 of that color.' Any hypothesis not functionally equivalent to this rule will disagree with at least one training example or with the test example.

6. Enforced selective attention and figure/ground separation
- Because color 1 appears only in the causal plaque, a solver that recognizes this fact can sharply restrict its attention to the relevant 3×3 subgrid, treating everything else as noise.
- The large rectangles are deliberately chosen to be more perceptually prominent than the plaque, forcing the solver to inhibit an initial bias toward attending to them.
- Thus, any successful strategy implicitly implements a form of figure/ground segregation: the structured 3×3 plaque is 'figure'; distractor rectangles plus background are 'ground'.

---

## Task: `auto_causal_disentanglement_db4099bb`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task assesses an agent's ability to perform selective attention and executive inhibition. In a complex environment, the most visually salient stimuli (the 'distractor' blocks) are often causally decoupled from the target objective. A truly agentic system must demonstrate 'causal discovery' by ignoring these high-magnitude features and identifying the subtle, low-saliency invariants (the anchor pixels) that actually govern the transformation logic. Failure to disentangle these features suggests a reliance on brute-force pattern matching or saliency-weighted heuristics rather than genuine causal reasoning.

### Epistemic Chain of Custody
The geometric structure guarantees the necessity of causal disentanglement through two formal properties: 1. Independent Variation: The distractor blocks vary in color, position, and dimensions across all training examples with zero correlation to the output, ensuring the Mutual Information I(Distractor; Output) = 0. 2. Minimal Signal Invariance: The only feature with I(Feature; Output) > 0 is the orientation of the color-5 pixels. Because the distractor block is perceptually dominant (covering 9-25 pixels vs 2 pixels), a solver must explicitly inhibit its primary attention mechanism to find the subtle causal agent. Memorization is impossible as the distractor configuration in the test set is a novel combination of parameters never seen in training.

---

## Task: `auto_causal_disentanglement_e3d62d16`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task assesses the ability of an agent to distinguish between 'causal' features (the sparse signals determining the transformation) and 'distractor' features (high-salience noise). In a complex environment, intelligence is not just about pattern recognition, but about 'executive inhibition'—the ability to ignore salient stimuli that are irrelevant to the goal. A system that over-indexes on visual area or color frequency will fail here, as the output depends entirely on single-pixel 'anchors' that define a latent coordinate system, independent of the colorful shapes dominating the visual field.

### Epistemic Chain of Custody
The generator is explicitly structured to satisfy the Structural Invariant of causal disentanglement. 1. The 'distractor' (large blocks/lines) is generated using a random process that has no access to the 'pin' coordinates or 'seed' color. 2. The output dimensions and content are calculated solely from the 'pin' distance and the 'seed' color. 3. Across the training set, the distractor color and shape vary randomly while the causal logic remains fixed. 4. There is zero mutual information between the distractor's position/color and the output grid's dimensions/color, ensuring that any statistical model attempting to correlate the salient shapes with the output will fail to generalize to the test set. The solver MUST identify the four pixels of color 1 and the single pixel of a unique color to determine the solution.

---

## Task: `auto_causal_disentanglement_e7b4468b`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task probes an agent's ability to perform causal disentanglement in the presence of salient distractors. The input grids contain many large, colorful rectangular shapes that naturally attract bottom-up attention. However, these distractors are constructed to be statistically independent of the output: changing their positions, sizes, or colors does not affect the correct answer.

The true causal feature is a structurally subtle 'signal domino': a color that appears exactly twice and forms a 1x2 or 2x1 adjacent pair. The output encodes only the color and orientation (horizontal vs vertical) of this unique doubleton as a 3x3 line in the middle row or middle column.

To succeed, a solver must inhibit the temptation to base its decision on the dominant shapes or colors, and instead discover that the unique, small domino is what matters. This requires causal reasoning (identifying which variable actually controls the output), selective attention (focusing on the rare doubleton), and figure/ground segregation (treating the domino as the figure and the large rectangles as background).

### Epistemic Chain of Custody
The geometric structure of the task guarantees that the solver must exercise causal disentanglement to solve it robustly.

1. By construction, there is exactly one color s that appears twice, and those two cells are adjacent, forming a 1x2 or 2x1 domino. All other non-zero colors appear in larger rectangular blocks (area at least 4), and no distractor uses the signal color s.

2. The output depends solely on the color and orientation of this unique domino: the 3x3 output has its middle row filled with s if the domino is horizontal, or its middle column filled with s if the domino is vertical. The position of the domino and the configuration of distractors are irrelevant.

3. Distractor rectangles are generated independently of the signal domino's color and orientation. Their positions, sizes, aspect ratios, and colors do not encode any information about the output. This enforces zero mutual information between distractors and output under the generator distribution.

4. Across training examples, the orientations and colors of distractors vary in ways that would lead to contradictions if a solver treated them as causal. For instance, examples can have mostly horizontal rectangles but a vertical signal domino (and thus vertical output), and vice versa. This blocks heuristics based on 'dominant orientation' or 'largest shape'.

5. The training set is too small, and the space of possible grids too large, for a solver to succeed by memorizing input-output pairs. The test example uses a new arrangement of rectangles and a new signal color, ensuring that only a rule over relational structure (unique color with count 2, adjacency orientation) can generalize.

6. Any function that achieves high accuracy across such generated tasks must effectively implement the following: identify the color with exactly two occurrences, verify the two cells are adjacent, read whether they form a horizontal or vertical pair, and then draw the corresponding line in the 3x3 output. All simpler correlational heuristics are broken by design. Consequently, successful performance requires the intended causal reasoning, selective attention to the signal, and inhibition of the salient but irrelevant distractor structures.

---

## Task: `auto_causal_disentanglement_e9009d5b`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task evaluates an agent's ability to overcome the 'Saliency Bias'—a common failure mode in both biological and artificial systems where attention is captured by large, complex, or vibrant stimuli regardless of their causal relevance. By placing the causal logic (the Sentinel's vertical parity) in a subtle 1x1 pixel and the ground-truth data (the Target) in a medium-sized block, while filling the grid with a larger, high-entropy 'Mondrian Distractor', we test the agent's capacity for executive inhibition. The agent must functionally segregate the 'Signal' from the 'Noise' by identifying that only the Target and Sentinel share mutual information with the output transformation, whereas the Distractor—despite being the most visually dominant feature—has zero predictive power.

### Epistemic Chain of Custody
The geometric structure guarantees the necessity of causal disentanglement through three mechanisms: 1. Spatial Independence: The 5x5 Distractor, 3x3 Target, and 1x1 Sentinel are placed in non-overlapping coordinates. 2. Information Erasure: The Distractor is generated via a random color-sampling process that is statistically independent of the Target's transformation; hence, P(Output | Target, Sentinel, Distractor) = P(Output | Target, Sentinel). 3. Subtle Causality: The transformation rule (Identity vs. Rotation) is toggled by the 'even/odd' property of a single pixel's row index. To solve this, a model cannot rely on convolutional priors alone, as the most 'meaningful' part of the input is also the smallest. It must explicitly identify the sentinel as the causal switch and inhibit the features of the distractor.

---

## Task: `auto_causal_disentanglement_e978a45a`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task is designed to probe a form of causal disentanglement that requires:

- Causal reasoning about which property of the input actually produces the output.
- Selective attention to a subtle, statistically defined feature.
- Executive inhibition of highly salient but irrelevant structures.
- Figure/ground segregation where the 'figure' is extremely small and the 'ground' is
  filled with tempting but spurious regularities.

At the conceptual level, the agent faces a world (the grid) in which large, colorful
structures (distractors) dominate the visual scene, while the true generative rule
concerns a small, non-obvious statistic: the least-frequent non-zero color and its
bounding box. The mapping from input to output cannot be explained by obvious geometric
invariants of the biggest shapes, nor by local pattern similarity to the output.

To succeed, a system must engage in something akin to scientific inference on miniature
examples: it observes a series of input-output pairs, confronts multiple candidate
explanations (largest block, central object, brightest color, etc.), and must select the
hypothesis that both fits all the training examples and correctly predicts the test
output under a new arrangement of distractors. The winning hypothesis is that the causal
determinant is the least-frequent non-zero color.

This mirrors real-world causal discovery, where we often face confounds that are more
salient than the true cause. Effective reasoning requires constructing abstract features
like 'least frequent color' that are not directly given as perceptual primitives, and
testing whether these features reliably explain outcomes across varied contexts while
ignoring spurious correlations. Thus the task operationalizes causal disentanglement as
the ability to infer that the output is a function of a hidden statistic over colors,
recognize that the highly visible shapes are epiphenomenal, and systematically focus on
the rare color as the true cause.

### Epistemic Chain of Custody
1. Formal dependence of the output

By construction, the output is mathematically defined as the bounding box of the
least-frequent non-zero color in the input grid. The output is a deterministic function
O = f(G) = bbox(argmin_{c>0} count(c), G). Therefore, any solver that reliably maps from
G to O for the whole task distribution must in some way track global frequency statistics
of colors and spatial relationships among occurrences of the chosen color.

2. Formal independence from distractors

Distractors are random rectangles of colors not equal to the causal color. Their
locations, sizes, and colors (except 'not C*') are sampled independently of the causal
structure. We enforce that each distractor color appears with count at least 5, while the
causal color appears with count at most 4 and is never overwritten. Hence, the identity of
the least-frequent non-zero color and its bounding box are invariant under any change to
distractors subject to these constraints. Conditioned on the causal cluster, the output is
statistically independent of all distractor details.

3. Why naive pattern-matching cannot suffice

Local or superficial strategies such as 'crop around the largest block', 'crop around the
most central rectangle', 'choose the color that forms the largest contiguous cluster', or
using fixed local templates cannot generalize. The generator varies distractor shapes,
sizes, and positions arbitrarily; varies which color is causal; and varies the geometry of
the causal cluster. The property 'least-frequent' is a global statistic, not a local
template. Two colors can look locally identical (single pixels) but differ globally only
in count. Thus, any heuristic that does not compute or approximate global frequencies will
fail on some generated instances.

4. Why memorization cannot solve the general task

While a trivial lookup table could memorize a finite set of examples, the task generator
defines an unbounded distribution over grid sizes, causal colors, and distractor
configurations. Memorization of specific patterns cannot scale. The only way to maintain
high performance on new instances is to learn the abstract rule: find the least-frequent
non-zero color and output its bounding box.

5. Executive inhibition and figure/ground segregation

Distractors are deliberately large, contiguous, and visually dominant, while the causal
cluster is tiny and may appear as noise. A solver must recognize that these salient
structures lack predictive power for the output across examples, inhibit attention to
them despite their salience, and instead elevate the small, globally-defined figure (the
rare color) from a background saturated with misleading structure. This behavior is
constitutive of the intended causal disentanglement skill.

---

## Task: `auto_causal_disentanglement_ee7bfe6b`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task assesses an agent's ability to perform 'causal discovery' in the presence of high-energy noise. In real-world data, the most visually salient features (large, bright, frequent) are often distractors or 'nuisance variables,' whereas the causal mechanism is governed by a sparse, subtle structural relationship. Solving this requires executive inhibition—the capacity to suppress the prepotent response to process large colorful shapes—and selective attention to find the low-frequency geometric invariant (the horizontal dyad gap).

### Epistemic Chain of Custody
The geometric structure is strictly defined: the output color is a function f(x) = C, where C is the color of the unique pair of pixels P1, P2 such that distance(P1, P2) = 2 and all intermediate pixels are 0. The 'distractor structures' (3x3 blocks) are generated independently of this rule. Crucially, the mutual information between the presence/shape of the large blocks and the output is zero, because the blocks are randomized across examples while the dyad rule remains constant. A solver cannot succeed by color-counting (as distractor colors dominate) or by simple CNN-like spatial pooling (which would be overwhelmed by the salient blobs). It must specifically isolate the dyad relationship.

---

## Task: `auto_causal_disentanglement_f18d69f9`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
The core cognitive capacity probed here is the ability to distinguish causal structure from mere correlation under conditions of perceptual distraction.

In the human case, when we see a cluttered scene, not every salient object is causally responsible for the outcomes we care about. To act intelligently, we must:

1. Identify which features are causally efficacious.
2. Actively inhibit attention to highly salient but irrelevant stimuli.
3. Perform figure/ground segregation, extracting subtle but important patterns from an overwhelming background.

This task is a microcosm of that challenge. The grid contains:

- Large, colorful rectangles that are visually dominant and statistically irregular across examples.
- A tiny, structurally subtle pattern: two cells of color 1 whose relative orientation is the only causal driver of the output.

To succeed, a system must go beyond surface-level pattern recognition. It cannot simply note that “red rectangles are often present when the output is a main diagonal,” because the generator explicitly breaks such correlations. Instead, the system must treat each training example as a causal data point:

- When the orientation of the 1 pair flips, the output diagonal flips.
- When the rectangles’ positions, sizes, and colors change, the output does not systematically change.

By induction over these examples, a system that integrates them causally rather than superficially will infer that:

- Rectangles behave like noise with respect to the output.
- Orientation of the 1 pair behaves like a cause.

This mirrors scientific reasoning: we treat some variables as controlled (here, the orientation of the 1 pair) and others as confounders or noise (the rectangles). The correct hypothesized mechanism is one that respects these systematic invariances: a mapping from the subtle causal pattern to the output that generalizes when the distractors are altered arbitrarily.

Thus, the task evaluates:

- Causal reasoning: Inferring which latent variable (orientation) underlies the mapping from inputs to outputs.
- Selective attention: Discovering that only the two 1 cells matter for predicting the output.
- Executive inhibition: Actively suppressing the influence of salient but irrelevant structures (rectangles) on the internal decision process.
- Figure/ground segregation: Isolating the “figure” (minority-colored pair) from the “ground” (large colored regions) and realizing that the small figure is the locus of causality.

Any system that solves this task in a non-accidental way must implicitly be performing these operations.

### Epistemic Chain of Custody
This section explains, step by step, why the geometric structure of the task forces the solver to exercise causal reasoning and cannot be reliably solved by narrow pattern-matching or rote memorization (when considered as a task family).

1. Formal generative variables

For each instance, the generator samples or fixes:

- O ∈ {+1, -1}: the latent orientation.
- P: positions (r1,c1), (r2,c2) of the two 1 cells, constrained only by sign((r2-r1)*(c2-c1)) = O and grid bounds.
- R: a finite list of rectangles with parameters (top, left, height, width, color) where color ∈ {2,…,9}.

The input grid X is then a deterministic function of (P, R), and we construct the output:

- Y = f(O) where f(+1) is the main-diagonal 3×3 pattern and f(-1) is the anti-diagonal 3×3 pattern.

2. Independence structure

By construction:

- O is independent of R.
- P is chosen conditional only on O (and basic geometric constraints).
- Rectangles R are sampled without reference to O, other than the rule “do not overwrite cells with value 1.”

Therefore:

- Y depends only on O.
- R carries no information about O.
- Thus I(Y; R) = 0 in the generative distribution.

Any pattern between R and Y that appears in a finite sample is purely accidental, and the generator does not deliberately enforce any such correlation.

3. Necessity of attending to the subtle causal feature

Because Y is a function of O, and O is only recoverable from the input by:

- Identifying the two cells of color 1 (the only ones in the grid).
- Computing the sign of (r2 - r1)*(c2 - c1).

any solution that reliably generalizes must:

- Detect that 1 is a special, minority color.
- Isolate those two cells from the background and distractors.
- Infer their relative orientation.

There is no other input feature that systematically covaries with Y across the task family.

4. Inhibition of salient distractors

The rectangles are designed to be:

- Large (covering multiple adjacent cells).
- Colorful (non-zero, non-one values).

Visually and statistically, these features will dominate simple pattern detectors (e.g., “copy the color of the largest region,” “count how many rectangles touch the border,” etc.). However:

- For fixed O, R varies freely while Y is held constant.
- For different values of O, R still varies freely.

Hence, any mapping that relies on the properties of rectangles will be fragile: new instances will violate whatever accidental correlations might exist in a tiny training set.

To be robust, a system must actively inhibit reliance on these salient structures—effectively learning that they are epiphenomenal with respect to the output.

5. Why memorization or narrow pattern-matching is inadequate (as a family)

Consider a purely pattern-matching system that:

- Stores template associations between whole input grids and output grids, or
- Associates coarse visual features of rectangles with output diagonals.

Within this task family:

- Rectangles’ positions, sizes, and colors are sampled with high variability; two instances with identical rectangle structure but opposite O values exist in principle.
- The pair of 1s can appear anywhere on the grid, with many possible orientations.

Therefore, any strategy that:

- Ignores the two 1s, or
- Does not compute their orientation,

will eventually fail on some member of the family, because the only invariant mapping is:
“Extract the relative orientation of the unique minority-colored pair of cells; map positive slope to main-diagonal output, negative slope to anti-diagonal output.”

To approximate this mapping, an agent must construct an internal causal model: that orientation is the causal feature and rectangles are noise. This model-centric view is what prevents the agent from overfitting to irrelevant regularities in a small sample.

6. Figure/ground segregation as a prerequisite

In perceptual terms, the causal pair is the “figure” and the rectangles are the “ground.” The two 1s are:

- Sparse, isolated, and low-contrast relative to the multi-cell rectangles.
- Easy to lose among the rectangles unless the system explicitly searches for the minority color.

The requirement that the agent find and use this tiny structure in the presence of overwhelming distractors means figure/ground segregation is not optional. It is a necessary computational step in any algorithm that reliably recovers O from the input.

In sum, the geometric design and generative independence certify that solving this task family robustly requires causal disentanglement, selective attention, executive inhibition, and figure/ground segregation, and cannot be reduced to rote memorization of superficial patterns without failing on new instances.

---

## Task: `auto_causal_disentanglement_f3e06cd7`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task targets the 'Salience Bias' inherent in both biological and artificial neural systems. In typical pattern matching, models prioritize features with high 'energy'—large areas, bright colors, or complex geometries. Causal reasoning, however, requires 'selective attention' and 'executive inhibition': the ability to suppress the processing of salient but irrelevant stimuli (distractors) to uncover the latent causal variables. Here, the large red/blue structures act as cognitive noise. The system must perform figure/ground segregation not based on size, but on 'causal consistency' across examples. True AGI must distinguish between correlation (the presence of large shapes) and causation (the geometric relationship of rare anchors).

### Epistemic Chain of Custody
The task is designed with a strict formal separation between the distractor generation and the causal signal. 1. Salience Differential: Distractors occupy ~25-40% of the grid, while the causal signal (2 pixels) occupies <1.5%. 2. Structural Independence: The distractor shapes (rectangles, crosses, L-shapes) are generated using a randomized algorithm independent of the coordinates of the color-8 pixels. 3. Zero Mutual Information: The colors 1 and 2 (distractors) never appear in the output. The property of the output (length) is exclusively a function of the Manhattan distance between color-8 pixels. 4. Logical Necessity: To solve the task, the agent must hypothesize a rule. Any hypothesis involving the distractors will fail to generalize across the three training examples because their shapes and positions fluctuate randomly, while the Manhattan distance rule remains invariant.

---

## Task: `auto_causal_disentanglement_fb3b2e18`
- **Skill**: `Causal Disentanglement`

### Philosophical Motivation
This task evaluates the ability of an agent to perform selective attention and causal attribution in the presence of high-magnitude noise. In cognitive psychology, this relates to the 'Stroop effect' or 'executive inhibition', where a system must suppress a dominant response (the salient, large shape) to find a subtle but mathematically consistent rule. AGI requires this to distinguish between 'correlation' (the biggest shape in the room) and 'causation' (the underlying logic of parity).

### Epistemic Chain of Custody
1. Salience Manipulation: Distractor structures are designed to be larger (occupying 5-15 pixels) and form recognizable shapes (crosses, boxes), making them the 'perceptual ground'.
2. Structural Invariant: The only feature with mutual information with the output is the parity of the color count. All distractor colors appear an odd number of times. The target color appears an even number of times.
3. Variation: Across training pairs, the colors, shapes, and positions of distractors change randomly, ensuring that no spatial or color-based heuristic (e.g., 'always pick red') works.
4. Logical Necessity: To solve the task, the agent must count occurrences and recognize parity, thereby 'disentangling' the causal property from the salient perceptual structure.

---

## Task: `auto_control_0a7d41f9`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_10a8c371`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_22ae2e50`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_2387060f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_2670f740`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_26d0e348`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_26f31f37`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_38d9fdef`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_3ad13935`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_3dd4f01e`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_401cfb85`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_44f64b3b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_4660c09f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_51e85cdb`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_5704f862`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_5bed36d5`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_5bf1a4d3`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_5f6e3ff8`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_763ad77d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_78fdae13`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_7b9cb3b2`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_904968d7`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_a728fb56`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_aa6f2343`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_afa80243`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_b509f69a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_b670a1ff`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_cdba0831`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_d24ffc4c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_df2d489a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_e71292d2`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_eb4e0d32`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_eb5550ea`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_ebf35d7f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_f31af70a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_f5d261f4`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_f6efd3fb`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_control_fd6ddf8b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_02587caa`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_037e2453`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_038c9007`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_0b8af6a4`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_1152c977`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_15cf3c10`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_17a8c07d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_18d4664f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_206dd33a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_3849eb30`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_3c266c89`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_491f8005`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_8109887c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_838ea6d1`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_8ce7727d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_9bf7eb46`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_9f89bbca`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_a12896fc`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_a8f54ae7`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_b4a25dd9`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_b96f3073`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_bce14b55`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_bd1e4734`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_c2a1b20b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_c517bcb7`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_c55f25ea`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_cb3c2b27`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_cfa3fcec`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_d82f4f85`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_d8425e32`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_df0d8f59`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_e7e7677b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_ec37c9a7`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_f6df305f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_diversity_sensitive_fd495a7d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_hypothesis_revision_0486b2f8`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to test hypothesis revision under contradiction. The first two training examples are compatible with a simple global rule: after encountering the first colored cell in a row, fill every cell to its right with that color (a suffix flood). A learner that favors minimal, greedy patterns will naturally adopt this hypothesis.

However, the third example is engineered as a falsifying instance: the first colored cell now has multiple cells to its right, yet only the immediately adjacent right cell is filled in the output. This contradicts the global suffix-filling rule while remaining consistent with a more nuanced local rule: copy the first colored cell's value only into the next cell to the right if it is empty, and leave all other cells unchanged.

To solve the task, a system must detect that its initial, simpler hypothesis no longer fits all the data, abandon or refine that hypothesis, and adopt the local one-step duplication rule instead. The test case then requires applying this refined rule to a longer row with a new color, demonstrating that the system has internalized the abstract, revised rule rather than memorizing specific input-output pairs. In this way, the task operationalizes Popperian falsificationism and metacognitive monitoring: success depends on the ability to recognize and respond to explicit counterevidence by revising one's model of the transformation.

### Epistemic Chain of Custody
1. Initial underdetermination: From the first two training examples, at least two distinct rules explain the observed mappings: (a) the decoy rule D that fills all cells to the right of the first non-zero in each row, and (b) the true rule T that fills only the immediately right-adjacent zero cell. Both rules produce identical outputs on these examples, and D is the simpler, greedier rule.

2. Explicit falsification: The third training example introduces a row where the first colored cell has more than one cell to its right. Under D, all of those cells must be filled; under T, only the closest right neighbor is filled. The provided output matches T and contradicts D. Thus, any system that maintains D as a valid global hypothesis after processing example 3 will necessarily mis-predict that example.

3. Necessity of hypothesis revision: To accommodate all three training examples, the system must discard or downgrade D and adopt a refined hypothesis equivalent to T. This is a genuine hypothesis revision step, triggered by direct contradiction between prior expectations and new evidence.

4. Guard against local patching: The test example uses a longer row length and a new color. Simple memorization or ad-hoc patching based on the exact patterns in the training set cannot reliably determine the correct behavior for this new configuration. Only a rule that abstracts over row length and color, and that encodes the constraint 'copy the first non-zero value into exactly one right-adjacent zero cell,' can correctly generate the test output.

5. Divergence of D and T on test: On the test input, D and T lead to different predictions: D floods all cells to the right, while T modifies only a single cell. Because D has already been falsified by training example 3, a rational system must choose T. Hence, producing the correct test output is formally contingent on having revised the initial greedy hypothesis in light of contradictory evidence.

In sum, the structure of the training and test grids guarantees that success requires metacognitive monitoring of hypotheses, detection of contradiction, and a subsequent revision to a more accurate rule, rather than mere rote pattern-matching.

---

## Task: `auto_hypothesis_revision_04db4a39`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task explicitly targets the cognitive skill of hypothesis revision under contradiction. The learner initially sees two training examples that strongly suggest a simple geometric hypothesis: 'place a marker at the center of the shape.' A natural greedy formalization is 'take the center of the bounding box of all non-zero cells': this uses only extremal information and is structurally simpler than any rule that inspects all points and aggregates them statistically.

However, the third training example creates a direct clash between that simple rule and the data. The bounding-box center no longer matches the provided output. At the same time, there exists a more sophisticated, globally integrating rule—placing the marker at the centroid (the floor of the arithmetic mean of all shape coordinates)—that is consistent with all three examples. The agent must therefore:
1. Recognize the conflict between its initial model and new evidence.
2. Treat the conflict not as noise but as a falsification of the initial hypothesis.
3. Search for and adopt a refined rule that accommodates the full set of observations.

This process echoes Popperian falsificationism: hypotheses earn provisional acceptance only until counterevidence appears, at which point rational inquiry demands replacement, not stubborn adherence. The task also calls on metacognitive monitoring: the system must monitor its own internal hypothesis, detect that its predictions are wrong on example 3, and deliberately alter the hypothesis space.

Furthermore, the difference between the decoy rule (bounding-box center) and the true rule (centroid) embodies a qualitative shift from local-extremal reasoning ('just look at the furthest points') to global-distribution reasoning ('compute the average over all points'). Detecting that shift requires cognitive flexibility: the agent must be able to abandon a low-complexity, superficially well-supported model in favor of a somewhat more complex but more empirically adequate one.

In summary, the task operationalizes hypothesis revision by constructing a scenario where:
- A simple hypothesis is strongly supported by early data.
- A later example explicitly contradicts that hypothesis.
- A deeper hypothesis fits all of the data, including the contradictory case.
- Correct test-time behavior requires adopting the deeper hypothesis after encountering the contradiction.

### Epistemic Chain of Custody
1. Formal hypothesis classes.
We explicitly define two algorithmic rules over grids:
- D (decoy): compute the center of the bounding box of all '1' cells and mark that cell with '2'.
- T (true): compute the centroid (floor of the mean coordinates) of all '1' cells and mark that cell with '2'.

Both are fully deterministic and syntactically simple, but D is structurally greedier: it uses only extremal coordinates, while T uses all coordinates and aggregates them.

2. Indistinguishability on examples 1–2.
The first two training examples are constructed so that the centroid of the shape’s '1' pixels coincides exactly with the bounding-box center. This is guaranteed by symmetric placement of the '1's around the geometric center. Formally, for Train 1 and 2:
- r_bar = (r_min + r_max) // 2
- c_bar = (c_min + c_max) // 2
Therefore, T(grid) = D(grid) on these inputs. Any solver that restricts attention to these two examples cannot, in principle, distinguish between D and T by observational evidence alone. A purely inductive learner that favors simpler descriptions will naturally converge to D.

3. Designed falsification in example 3.
Example 3 is constructed so that the shape’s mass is deliberately skewed toward one side. Concretely:
- The bounding box spans rows 1–3 and columns 1–4, making its center (2,2).
- The majority of '1's are concentrated on the right (columns 3–4), and somewhat toward the top, shifting the centroid to (1,3).

Hence, we have:
- D(grid_3) = marker at (2,2)
- T(grid_3) = marker at (1,3)

The ground-truth output uses (1,3). Thus, example 3 logically falsifies D while preserving T. Any rule that is extensionally equivalent to D on the space of all possible inputs is thereby falsified as well.

4. Necessity of hypothesis revision.
Given the three training pairs, any solver that insists on a single consistent transformation must satisfy:
- f(grid_1) = T(grid_1) = D(grid_1)
- f(grid_2) = T(grid_2) = D(grid_2)
- f(grid_3) = T(grid_3) != D(grid_3)

Therefore, any hypothesis extensionally identical to D on all grids is ruled out. The solver must either:
- Abandon D in favor of T (or a rule equivalent to T on these inputs), or
- Adopt an even more complex rule that coincidentally matches T on these three grids.

In either case, the solver performs a nontrivial hypothesis revision in response to example 3’s contradiction.

5. Non-bypassability by trivial pattern matching.
The three training shapes are deliberately varied:
- Example 1: a plus-shaped cross centered in the grid.
- Example 2: four corners of a square.
- Example 3: an irregular, skewed cluster.

The test example is yet another distinct pattern: a different skewed cluster. No two inputs are rotations, reflections, or simple translations of each other. Thus, any naive 'template matching' strategy that memorizes entire input–output pairs cannot interpolate to the test grid by direct pattern similarity; the test pattern is not identical (or trivially transformed) to any training input.

Moreover, the only structural regularity that holds across all training examples is: 'the marked cell is the centroid of all 1s,' not 'the center of the bounding box.' The test case is explicitly constructed so that:
- T(test) != D(test).
Therefore, a system that clings to the initial simple heuristic (bounding-box center) will necessarily fail on the test. To succeed, it must (a) detect the mismatch on training example 3, (b) treat bounding-box-centered hypotheses as invalid, and (c) generalize using a rule consistent with all three training outputs.

6. Generalization pressure.
Because the test input is structurally new and not present in the training set, the solver cannot succeed by memorizing mappings from specific grids to outputs. The only path to correct prediction is to infer the deeper centroid-based rule and apply it to the novel input. Thus, the geometric design ensures that the target cognitive skill—hypothesis revision under contradiction—is not just relevant but epistemically necessary for solving the task.

---

## Task: `auto_hypothesis_revision_09d5cf02`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed as a microcosm of Popperian scientific reasoning: it enforces the move from a simple, initially attractive hypothesis to a more adequate one when contradictory evidence appears.

After the first two training examples, an agent that is biased toward simplicity will naturally form the hypothesis: "The task is to crop the smallest rectangle that contains all the non-background cells." This decoy rule D is structurally greedy: it uses the most local, least-transformative operation that fits the data. Cropping a bounding box is cognitively cheaper than cropping plus spatial rotation, and it perfectly explains train 1 and train 2. Under a minimum-description-length or Occam-style prior, D is the favored model.

However, train 3 serves as a Popperian critical test. The third example is constructed so that if you apply D, you get the wrong output, while applying T (crop + 90-degree rotation) matches the output exactly. At this point, a system must engage in metacognitive monitoring: it must notice that its current hypothesis is falsified by new evidence. Merely memorizing the first two pairs or clinging to the original heuristic leads to contradiction. The agent must perform a model-level update: search for a new rule that simultaneously explains all observed examples.

Crucially, the deeper rule ("crop and rotate 90 degrees clockwise") is not arbitrarily added to rescue the theory; instead, it is a natural regularity that already agrees with the first two examples because those shapes happen to be rotationally symmetric. The third, asymmetric shape reveals that the symmetry was coincidental and not the operative rule.

Conceptually, this models Popperian falsificationism (a single counterexample forces the abandonment of an overly simple hypothesis), cognitive flexibility (the willingness to revise prior structure instead of overfitting with ad hoc exceptions), and metacognitive control (distinguishing between errors in execution and errors in the underlying model, then prioritizing model revision). An AGI that cannot perform this kind of hypothesis revision under contradiction is brittle: it will either ignore disconfirming evidence, or explode in special-case rules. This task probes specifically the capacity to recognize and repair an incorrect internal model when the environment contradicts it.

### Epistemic Chain of Custody
This task forces the solver to exercise hypothesis revision under contradiction by construction.

1. After only train 1 and 2, there are at least two simple hypotheses consistent with the data:
   - D: Output the bounding box of non-background cells unchanged.
   - T: Output the bounding box rotated 90 degrees clockwise.
   In both training examples, the bounding boxes are rotationally symmetric: B1 = rotate90(B1) and B2 = rotate90(B2). Thus D(G1) = T(G1) and D(G2) = T(G2), so both hypotheses match the data.

2. Among these, D is structurally simpler: it uses only a cropping operation, whereas T adds a rotation that appears unnecessary given the first two examples. Under standard simplicity biases, a rational initial model is likely to be D rather than T.

3. Train 3 is deliberately constructed so that its bounding box B3 is not invariant under 90-degree rotation. The provided output equals rotate90(B3), not B3. Therefore T(G3) matches the label while D(G3) does not. Any agent that adopted D now faces a direct contradiction between its prediction and the observed output, and must treat this as evidence that the underlying hypothesis is wrong.

4. The test input is a new asymmetric shape whose bounding box is also not rotation-invariant. It does not match any training input pattern exactly. A solver that merely memorizes the three training mappings or relies on narrow pattern matching (e.g., special cases for plus, 2x2 square, and the specific L-shape of train 3) cannot derive the correct output for this new configuration. Instead, it must adopt a general rule that maps arbitrary shapes to outputs.

5. At this point, the agent must choose between keeping the bounding box unchanged (D) or rotating it (T). Since D is already falsified by train 3, the only simple, globally applicable rule consistent with all three training examples is T. Applying T to the test grid yields the correct output, while D would produce a different, incorrect grid.

Thus, the task's geometric structure ensures that a solver must: (a) form an initial hypothesis from early examples, (b) detect when that hypothesis is contradicted by later evidence, and (c) revise the hypothesis to a more general rule that explains all data. Success on the test case therefore requires genuine hypothesis revision under contradiction, rather than mere memorization or narrow pattern matching.

---

## Task: `auto_hypothesis_revision_0b32d4ce`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task probes hypothesis revision under contradiction in a minimal visual domain. The first two training pairs are perfectly explained by a simple, greedy rule: mirror the entire grid horizontally. This decoy rule is natural, structurally simple, and fully consistent with the initial evidence, so any Occam-style learner is drawn to it. The third training pair is then a deliberate critical test that falsifies this global-mirror hypothesis. It reveals that only the colored region—the minimal bounding box of non-zero cells—is mirrored in place, while the surrounding background remains fixed. To reconcile all three examples, the agent must abandon the initial hypothesis and adopt a refined one: detect the bounding box of non-zero cells and mirror only within that box.

This progression from a simple but false theory to a slightly more complex and more accurate theory instantiates Popperian falsification: conjectures are proposed, survive initial tests, and are later refuted by new data. Correctly solving the task requires metacognitive monitoring (recognizing that the previous rule fails on example three) and cognitive flexibility (updating to a bounding-box-local mirror rule). The held-out test then distinguishes between agents that cling to the refuted global rule and those that have truly internalized the new, context-sensitive rule.

Because the test pattern is structurally similar but spatially shifted relative to the contradicting third example, rote memorization of specific layouts is insufficient. Success requires understanding the abstract relationship: find the region of non-zeros, then mirror that region horizontally, regardless of its absolute position. In this way, the task directly evaluates an agent's capacity for hypothesis revision under contradiction.

### Epistemic Chain of Custody
The geometric structure is intentionally crafted to enforce a specific sequence of epistemic moves. In training examples 1 and 2, the mapping from input to output is exactly equivalent to full-grid horizontal mirroring. The non-zero cells span the entire grid, so mirroring only their bounding box (the true rule T) and mirroring the entire grid (the decoy rule D) coincide. Among all rules consistent with these two examples, D is extremely simple: it requires no localization, no detection of subregions, and no conditional behavior. Thus a greedy pattern learner will naturally hypothesize D.

Training example 3 is then constructed so that the non-zero region forms a compact block strictly contained within the grid and aligned to the left. For such a layout, one can prove that D and T necessarily diverge: D shifts the colored region to the opposite side of the canvas, while T mirrors the region in place and leaves the empty background unchanged. The provided output matches T and contradicts D. This creates an explicit falsification event: any rule functionally equivalent to D is inconsistent with the data, while T remains consistent across all three examples.

To remain consistent, the agent must update its hypothesis space to include a conditional dependence on the spatial extent of the non-zero region. In effect, the only simple explanation that fits all examples is: (1) compute the minimal bounding box of non-zero cells, (2) mirror only within that box. Any rule that does not at least capture this structure will either fail on training 3 or fail on the earlier examples. Thus the dataset forces adoption of a bounding-box-local concept, representing a substantive revision from the original full-grid symmetry assumption.

The held-out test input places a similarly shaped non-zero region on the right side instead of the left and uses different digit values. Under D, the pattern is transported to the opposite side of the canvas; under T, it is mirrored in place within its own bounding box. Because the absolute positions, colors, and orientations differ from those in training, simple template matching or memorization of specific pixel patterns cannot yield the correct answer. Only a rule that (a) abstractly identifies the bounding box of non-zero cells, and (b) applies a local horizontal mirror to that region, generalizes correctly. Therefore, any solver that produces the right test output must have revised its initial full-grid hypothesis in light of the contradiction presented by example 3, which precisely operationalizes the skill of hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_0cd15cdc`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe a system’s capacity for hypothesis revision under contradiction, embodying Popperian falsificationism and metacognitive monitoring.

The cognitive tension is between a greedy, local heuristic (Decoy Rule D)—'Just look at the first salient element and generalize from it'—and a global, model-based rule (True Rule T)—'Aggregate statistics over the entire grid and choose the globally most frequent color.'

In everyday cognition, agents often jump to conclusions using simple local cues rather than computing more expensive global statistics. The first two training examples reward this tendency: D and T produce the same outputs, so an agent can form the hypothesis 'The task is about the first non-zero color' and be entirely vindicated by the data so far.

The third training example is a critical test in the Popperian sense: it is deliberately constructed to separate D from T. The data in example 3 cannot be reconciled with D, while remaining perfectly compatible with T. The agent must recognize that its prior hypothesis (D) is untenable, and must revise it to a more sophisticated, global rule (T).

This mirrors scientific theory change: a theory that explains early data can be overthrown by a carefully chosen counterexample that reveals a deeper regularity. The meta-level operation is not merely to compute an answer but to evaluate the consistency of one’s own rule with new evidence, and to adjust that rule accordingly.

The test example then checks if the system has internalized the revised hypothesis. Because only T extrapolates correctly to the new case, the task directly tests whether the system has truly updated its generative model, rather than clinging to the initially tempting D or memorizing surface patterns.

Thus, the task specifically evaluates metacognitive monitoring (noticing that D, which worked before, now fails), Popperian falsificationism (allowing a single decisive counterexample to invalidate a theory), and cognitive flexibility (adopting a more complex, global rule T when the data demand it).

### Epistemic Chain of Custody
This task is constructed so that any solver that reliably completes it must exercise hypothesis revision under contradiction.

1. Initial ambiguity is enforced: in training examples 1 and 2, distinct rules all fit the data, including Decoy Rule D (select the first non-zero color and its count) and True Rule T (select the most frequent non-zero color and its count). After these two examples, the mapping from data to rule is underdetermined; multiple hypotheses are consistent.

2. Example 3 is a minimal falsifier of D but not of T. In example 3, the first non-zero color differs from the most frequent color, and the provided output uses the most frequent color and its full count. Thus, any hypothesis equivalent to D is logically refuted, while T remains perfectly compatible.

3. A solver cannot rely only on local pattern-matching, because the crucial distinction is global: which summary statistic (first occurrence vs. frequency) drives the transformation. Local rules that ignore the global frequency distribution cannot explain why a later, more frequent color is chosen in example 3.

4. Simple memorization of the three training pairs does not suffice for the test input, which has a novel arrangement of colors and is not a trivial transformation of any training grid. Producing the correct test output requires a generalizable rule that maps any grid to an output, not a lookup table.

5. Formally, consider a hypothesis space containing at least D-like and T-like rules. After examples 1–2, both hypotheses remain viable. After example 3, the D-like hypotheses are eliminated because they cannot produce the given output, while T-like hypotheses still fit all data. The solver must therefore shrink its hypothesis set and discard D-like rules, an act of hypothesis revision.

6. The test example is placed precisely in the region where D and T diverge (the first non-zero color is not the most frequent). Any strategy that maintains D, or that ignores global frequencies, will predict the wrong output. Hence, success on the test requires that the solver has actually adopted a frequency-based rule, i.e., has revised its initial hypothesis in light of the contradiction introduced by training example 3.

---

## Task: `auto_hypothesis_revision_0ddd6d6e`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe the specific cognitive skill of hypothesis revision under contradiction, grounded in metacognitive monitoring and Popperian falsificationism. The superficial pattern suggested by the first two training examples is that the entire grid is simply rotated 90 degrees clockwise. A greedy reasoner that seeks the shortest, most uniform description of the input–output relation will naturally latch onto this global-rotation hypothesis.

However, the true generative mechanism is more nuanced: the transformation operates only on the largest connected non-zero component, rotating that component inside its own tight square bounding box while leaving everything else unchanged. This requires the solver to represent and reason about objecthood (4-connected components), size comparison (which component is largest), and localized transformations restricted to an internal reference frame (the component’s bounding box) rather than a single global operation.

The third training example explicitly falsifies the simple global-rotation hypothesis: the input contains two non-zero components, but only the largest one is subjected to the rotation; the smaller corner element does not move. Any agent that continues to adhere to the initial global-rotation rule will mis-predict the third example. A rational solver must detect this mismatch, treat it as a disconfirming observation, and revise its hypothesis to a more abstract, component-sensitive rule that explains all three examples.

The held-out test case presents a novel configuration of two components with a different spatial arrangement, but built on the same underlying principle. It is specifically constructed so that the decoy rule (rotate the entire grid) and the true rule (rotate only the largest component in place) make distinct predictions. Success on the test therefore requires not just fitting the training data, but internalizing the deeper principle that transformations are applied selectively based on component size and bounding-box locality. This explicitly exercises cognitive flexibility and metacognitive monitoring: the solver must be capable of abandoning an initially attractive hypothesis once it is falsified, and of updating to a structured, more abstract model of the task.

### Epistemic Chain of Custody
1. Structural setup of decoy rule D and true rule T.
   - Decoy rule D: "Rotate the entire grid 90 degrees clockwise."
   - True rule T: "Identify the largest 4-connected non-zero component, take its tight square bounding box, rotate that sub-grid 90 degrees clockwise in place, and leave everything outside that bounding box unchanged."
   - By construction, both D and T are well-defined, deterministic mappings from a finite integer grid to another grid of the same size.

2. Training examples 1 and 2 are provably consistent with both D and T.
   - In Train1 and Train2, the non-zero cells form a single 4-connected component whose tight bounding box equals the entire grid (5x5). Therefore, under T, the sub-grid to be rotated is the whole grid. Consequently T(input) = D(input) for these cases.
   - The code programmatically enforces this: for each of Train1 and Train2 we compute t_out_true = T(input) and t_out_decoy = D(input) and assert t_out_true == t_out_decoy. The stored training outputs are those of T, which coincide with D on these two examples.

3. Training example 3 falsifies D while remaining consistent with T.
   - Train3 has two 4-connected non-zero components of the same color: a larger staircase-shaped component whose bounding box is a 4x4 region strictly inside the 6x6 grid, and a smaller single-cell component in the corner.
   - Under T, only the large component’s 4x4 bounding box is rotated in place; the small corner cell remains fixed. Under D, the entire grid is rotated, so both the large component and the small corner cell move according to the global rotation.
   - The generator computes t3_out_true = T(train3_input) and t3_out_decoy = D(train3_input) and asserts t3_out_true != t3_out_decoy. The stored training output for Train3 is t3_out_true. Hence any hypothesis equating the rule with D is provably inconsistent with the full training set.

4. The test example is constructed so that D and T diverge again.
   - The test input is another 6x6 grid with two components of a different color: a larger staircase-shaped component whose bounding box is a 4x4 sub-grid in a different location, and a smaller single-cell component elsewhere.
   - As with Train3, T rotates only the largest component within its own bounding box, while D rotates the entire grid. The generator computes test_out_true = T(test_input) and test_out_decoy = D(test_input) and asserts test_out_true != test_out_decoy. The golden test output is test_out_true.

5. Why hypothesis revision is required, not just pattern matching.
   - After seeing only Train1 and Train2, a simple global-rotation hypothesis D is the shortest and most natural: both examples appear to be explained perfectly by "rotate the whole grid 90 degrees clockwise."
   - Train3 explicitly contradicts D: if a solver applies D to the Train3 input, its prediction will not match the provided Train3 output. The mismatch cannot be resolved by local tweaks to D that preserve its purely global nature; any rule that always rotates all cells will move the small corner component, which is not moved in the ground truth.
   - To fit all three training examples simultaneously, the solver must introduce a conditional, component-sensitive structure: at minimum, the rule must distinguish between multiple components and treat only the largest one as the locus of the rotation. This demands that the agent explicitly represent components, count their sizes, and restrict the transformation to a specific bounding box. Such a revision is qualitatively different from mere parameter adjustment; it changes the ontology of the rule from "global transform on every cell" to "local transform on a selected object." This is the essence of hypothesis revision and cognitive flexibility.

6. Why narrow memorization or shallow pattern matching is insufficient.
   - The test grid is not a trivial variation of any single training grid: the largest component is in a different location, with a different orientation and a different color. A memorized mapping from input patterns to outputs for the three specific training grids provides no direct template for this new case.
   - Any purely local, template-based pattern matcher that does not encode the concept of "largest component" could easily mis-generalize: for example, by attempting to rotate all non-zero cells, or rotating all cells of a specific color, or repeating the exact pixel-wise displacements observed in Train3 without respect to component structure. All such strategies are explicitly ruled out by the constructed divergence between D and T on the test example.
   - The only robust way to match all three training pairs and correctly predict the test output is to infer the deeper structural rule T that invokes component segmentation, size comparison, and localized rotation. This enforces an epistemic chain where the agent must (a) form an initial hypothesis (D) from the first two examples, (b) detect its falsification on the third example through metacognitive monitoring of prediction error, and (c) revise the hypothesis to the more abstract true rule T before applying it to the test case.

---

## Task: `auto_hypothesis_revision_17a08bec`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task instantiates hypothesis revision under contradiction in a concrete geometric setting. The first two training examples are carefully constructed so that a simple global rule—reflect all non-zero cells across the vertical center of the grid—perfectly explains the observed input-output pairs. This rule is greedy, syntactically simple, and attractive to a learner that prefers global symmetries.

However, the third example is designed so that the global reflection rule produces an output that conflicts with the provided target. At the same time, a slightly more sophisticated hypothesis—reflect non-zero cells within the minimal bounding box that contains them—remains consistent with all three training pairs. The learner must therefore abandon or significantly revise the initial global hypothesis and adopt this bounding-box-based interpretation to maintain coherence with all available evidence.

The test case then distinguishes agents that cling to the falsified global rule from those that have revised their hypothesis. The decoy and true rules diverge on the test input, and only the bounding-box reflection yields the correct output. In this way, the task probes metacognitive monitoring (noticing prediction failure), Popperian falsificationism (allowing evidence to overturn a once-plausible rule), and cognitive flexibility (updating to a more nuanced model and applying it to a new situation).

### Epistemic Chain of Custody
The geometric design tightly couples task success to the exercise of hypothesis revision. There are two explicitly defined rules: D (global reflection) and T (bounding-box reflection). For the first two training examples, the non-zero cells occupy bounding boxes whose horizontal centers coincide with the grid's horizontal center. In this special configuration, reflecting within the bounding box and reflecting within the entire grid are mathematically identical operations, so D and T produce the same outputs. This ensures that both rules are equally supported by the early data.

For the third training example and the test input, the non-zero cells are arranged so that their bounding boxes are horizontally off-center: c_min + c_max != C - 1. In this regime, global and bounding-box reflections differ on at least some cells. The third training output is constructed explicitly from T, guaranteeing that any agent committed to D will generate a prediction inconsistent with the provided target. This creates a genuine falsification event: the previously adequate global hypothesis cannot be maintained without ad hoc exceptions.

Among rules that fit all three training pairs, T is a natural minimal unifying explanation: it uses a single bounding-box-based reflection principle that generalizes cleanly. Retaining D would require either contradicting example 3, or encoding special-case behavior keyed to that specific example, which is strictly more complex than adopting T. Thus, a rational learner that values simplicity and coverage is pushed toward revising its hypothesis from D to T.

The test input is novel in its exact pattern and in the placement of its bounding box, so rote memorization of input-output pairs cannot succeed. Narrow local pattern-matching is also insufficient: the mapping from input to output depends on global information (the extreme columns of all non-zero cells). Identical local neighborhoods can map to different output positions depending on their location within the bounding box, so any strategy based solely on local patches will fail to capture the correct transformation.

To solve the test case correctly, an agent must: (1) infer that the bounding-box reflection rule T is the only concise rule consistent with all training data, and (2) apply that rule to a new pattern. This entails noticing the failure of the simpler decoy rule, revising the internal model, and using the revised model for generalization. The behavioral difference between agents that do and do not perform this revision is made explicit by the distinct predictions of D and T on the test grid.

---

## Task: `auto_hypothesis_revision_22e160ed`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe metacognitive monitoring and Popperian falsificationism in abstract grid reasoning. After seeing the first two training pairs, many agents naturally infer a simple local rule: 'The output is the input’s topmost non-empty row, repeated on every row.' This rule is greedy and structurally simple. However, the third training example acts as a counterexample that breaks this hypothesis while remaining consistent with a deeper rule: 'The output is the unique row with exactly two non-zero cells, repeated on every row.' To succeed, an agent must detect that its initial hypothesis has been falsified and revise it toward the more global, counting-based rule. The test example then audits whether this revision actually occurred: agents that cling to the topmost-row heuristic will fail, while those that internalize the unique-two-filled-row invariant will generalize correctly. In this way, the task explicitly measures cognitive flexibility and principled model revision rather than mere pattern imitation.

### Epistemic Chain of Custody
The geometric structure of the grids enforces a specific epistemic trajectory. After the first two training examples, at least two distinct hypotheses fit the data equally well: (D) copy the topmost non-empty row to all rows, and (T) copy the unique row with exactly two non-zero cells to all rows. In examples 1 and 2, the topmost non-empty row is also the unique two-filled row, so D and T make identical predictions, and no observation can distinguish between them. The third training example is constructed so that the topmost non-empty row has three non-zero cells, while a different row has exactly two non-zero cells. The provided output matches the latter, thereby falsifying D while remaining consistent with T. Any solver that retains D cannot match all three training outputs. Thus, to cover the full training set, the solver must adopt a rule that (i) counts non-zero entries per row, (ii) enforces a uniqueness condition on the row with count two, and (iii) uses that row as the template for every output row. Local or purely positional heuristics that do not implement such global counting will systematically mispredict at least the third example or the test. The test grid repeats the structural pattern of conflict: the topmost non-empty row and the unique two-filled row are distinct, guaranteeing that D and T yield different outputs. The golden output follows T. Therefore, success on the task requires the agent to (1) recognize the falsification of its initial greedy hypothesis by the third example, and (2) revise its model to the deeper invariant. Memorizing superficial patterns of rows or relying on fixed positions cannot reliably solve the task across possible variations of this construction, because what remains invariant is not any specific row shape or location but the abstract property of being the unique row with exactly two non-zero cells.

---

## Task: `auto_hypothesis_revision_231f6137`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task probes a system's ability to revise an initially plausible but overly simple hypothesis when confronted with counterevidence. The input grids all contain exactly two marked cells, and the outputs depict a path between them. From the first two training examples, a natural and structurally simple rule suggests itself: connect the points with a Manhattan-style path (an L-shape) that degenerates to a straight segment when the points are in the same row or column. This decoy rule D fits both initial examples perfectly and appears to capture the pattern. However, the third training example is diagonal: here the actual output follows a straight diagonal path instead of the L-shaped path predicted by D. This example acts as a Popperian falsifier for D, forcing a rational solver to reconsider its hypothesis. The deeper true rule T—'draw the shortest 8-connected straight path between the two marked cells'—explains all three training outputs, reducing to horizontal or vertical segments in the first two cases and producing the diagonal in the third. The test case is another diagonal configuration where D and T diverge. Any solver that fails to update its hypothesis in light of the third training example will systematically produce the L-shaped decoy output instead of the intended diagonal. Correct performance therefore requires metacognitive monitoring (detecting the failure of D), Popperian falsificationism (treating the third example as evidence against D), and cognitive flexibility (adopting the more general diagonal-capable rule T and applying it to a novel configuration).

### Epistemic Chain of Custody
The design of this task ensures that solving the test case requires genuine hypothesis revision rather than rote memorization or superficial pattern matching. Formally, consider the hypothesis space H of rules mapping any grid with exactly two non-zero cells to an output grid. Within H, we explicitly identify two simple candidates: the decoy rule D, which draws an L-shaped Manhattan path (horizontal first, then vertical), and the true rule T, which draws the shortest 8-connected straight path by jointly adjusting row and column toward the target at each step. After observing only training examples 1 and 2, which are purely horizontal and vertical respectively, both D and T produce identical outputs: in these special cases, the L-shaped path of D degenerates into the same straight segment produced by T. Thus, the data from examples 1 and 2 underdetermine the choice between D and T; an inductive learner could reasonably adopt either rule.

The third training example is deliberately chosen to be diagonal. For such a configuration, T yields a straight diagonal chain of cells, while D yields a right-angled corner path. These two outputs are provably distinct sets of cells, and the provided training output follows T rather than D. Therefore, any hypothesis h in H that implements D contradicts the observed output for example 3 and must be rejected if the solver is to remain consistent with all training data. To reconcile all three examples, the solver must adopt a rule equivalent to T: 'for any pair of marked cells, mark exactly the cells on a shortest 8-connected straight path between them.'

The test input is a new diagonal configuration with different coordinates and orientation. On this input, T again produces a diagonal path, whereas D produces an L-shaped path; these outputs differ. A strategy that merely memorizes the three training pairs cannot predict the test output, because the test grid is of different size and the endpoints occupy new locations. Narrow template-based pattern matching also fails: there is no simple rigid transform or local pixel template from the training set that exactly matches the test pattern. To generalize from the diagonal in training example 3 to the diagonal in the test, the solver must abstract and reuse the relational structure 'diagonal 8-connected alignment between the two marked cells' rather than any particular absolute positions.

Moreover, any solver that persists with D despite the evidence of example 3 is incoherent with respect to the training data and will necessarily predict a wrong L-shaped output on the test. The only class of hypotheses consistent with all training examples and correctly extrapolating to the test are those equivalent to T. Hence, to succeed, the solver must (i) detect that the simpler decoy rule D fails on the third training instance, and (ii) revise its hypothesis to a more general geometric rule T that unifies horizontal, vertical, and diagonal cases. This chain of reasoning is precisely what is meant by 'hypothesis revision under contradiction.'

---

## Task: `auto_hypothesis_revision_25ad0837`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task operationalizes hypothesis revision under contradiction in a minimal, fully observable setting. It is designed to probe whether a system can: (1) form a simple, natural hypothesis from limited data; (2) detect when that hypothesis is falsified by new evidence; and (3) upgrade to a deeper, unifying hypothesis that explains all available examples.

After the first two training examples, a straightforward interpretation is that the rule is: 'Copy the first non-empty row into all rows.' This decoy rule D is structurally simple and greedily extracts a salient feature (the top-most colored row). The third example is constructed so that the first non-empty row no longer matches the training output; instead, a lower row with more non-zero cells is used. Any agent that persists in D will produce the wrong output on example 3 and—if uncorrected—on the test input.

An agent that monitors for contradictions can notice that all three training outputs are compatible with an alternative: 'Copy the top-most row that has the maximum number of colored cells.' This true rule T explains every training instance, including the one that falsified D. Philosophically, this embodies Popperian falsificationism: hypotheses must be discarded or refined when they conflict with empirical data. It also probes metacognitive monitoring (noticing that one’s current model fails) and cognitive flexibility (switching to a new hypothesis that better accounts for the evidence).

By forcing the test case to be precisely where D and T diverge, the benchmark checks whether a system has internalized the falsification of D and generalized T, rather than merely reproducing superficial correlations from earlier examples.

### Epistemic Chain of Custody
1. Ambiguous early evidence: Training examples 1 and 2 are engineered so that the dominant row (max non-zero count) happens to be the first non-empty row. Thus both the decoy rule D ('first non-empty row') and the true rule T ('top-most row with maximal non-zero count') are fully consistent with these examples. From these two examples alone, there is genuine underdetermination of the rule.

2. Introduction of a discriminating example: Training example 3 breaks this underdetermination. The first non-empty row (chosen by D) is not the dominant row (chosen by T). The labeled output matches T but not D, so any function extensionally equivalent to D on these grids is refuted by the data.

3. Necessity of hypothesis revision: A system that clings to D after seeing example 3 will mis-predict the third training output. To be consistent with all three training pairs simultaneously, the system must adopt some rule that behaves like T on these inputs. This is enforced by the mismatch between D(input3) and the labeled output3.

4. Why the test cannot be solved by the decoy: The test input is constructed so that the first non-empty row is again different from the dominant row. Since D has already been falsified on training example 3, relying on it for the test implies ignoring known contradictions.

5. Why narrow pattern-matching is insufficient: The grids vary in size and in the specific colors used. No single low-level pattern like 'always copy row index 1' or 'always copy the row containing a particular color' fits all training examples. The decisive property is relational and global: which row has the maximal count of non-zero cells, with a tie-breaking rule based on row order. Memorizing the three training pairs is not enough to infer the correct test output; the test grid is novel and not isomorphic to any training input under simple transformations.

6. No bypass via trivial heuristics: Heuristics such as 'copy the lowest non-empty row' or 'copy the row with a horizontal pair of colors' fail on at least one training example by construction. Because the generator explicitly checks that D fits only the first two examples, T fits all three, and D and T diverge on the test case, any alternative shortcut that agrees with all training outputs must, functionally, be as expressive as T on these grids—that is, it must have recovered the deeper relational pattern and thus exercised the target skill of hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_25afb3d5`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under contradiction in a controlled, grid-based setting. The first two training examples strongly invite a simple, global hypothesis: that the entire grid is always rotated 90 degrees clockwise. This hypothesis is greedy and structurally simple, as it treats the grid as a homogeneous canvas without object boundaries.

The third example functions as a critical test: if the whole grid were being rotated, all non-zero cells would move accordingly. Instead, the provided output reveals that only the smallest object (the smallest connected component) is rotated, while larger structures remain fixed. This discrepancy forces a rational solver to abandon or revise the initial global-rotation hypothesis and to infer a deeper, object-centric rule.

The true rule is that exactly the smallest connected component, identified via 4-neighbor connectivity and bounding boxes, is rotated 90 degrees clockwise in place, while all other cells remain unchanged. In the first two examples, the smallest component spans the entire grid, so this true rule collapses to the simple global rotation, creating an intentional ambiguity that only the third example resolves.

By requiring the solver to detect the failure of the simple global hypothesis and replace it with a more nuanced, component-based rule, the task concretely instantiates metacognitive monitoring, Popperian falsificationism, and cognitive flexibility. The test case then demands application of this revised rule on a novel configuration, confirming that genuine hypothesis revision has occurred rather than superficial pattern memorization.

### Epistemic Chain of Custody
The epistemic chain-of-custody for this task rests on the deliberate construction of decoy and true rules with specific geometric consequences.

1. After observing training examples 1 and 2, any learner biased toward simple, global transformations will converge on the hypothesis that the entire grid is rotated 90 degrees clockwise. In both examples, every non-zero cell is mapped exactly as such a rotation predicts, and there is only one connected component whose bounding box is the whole grid. Thus, the true rule (rotate the smallest component's bounding box) and the decoy rule (rotate the whole grid) are observationally indistinguishable on these inputs.

2. Training example 3 introduces a second, smaller component whose bounding box lies strictly inside the grid. The provided output shows only this interior region rotated, while the large component remains fixed. Any hypothesis that continues to apply a uniform operation to the entire grid is thereby falsified: its prediction disagrees with the observed output across a structured set of pixels.

3. To reconcile all three training examples under a single rule, a solver must infer a selective, object-based transformation. The simplest such rule is to segment the grid into connected components, identify the smallest one by cardinality (with a deterministic tie-break on top-left bounding-box coordinates), and rotate its bounding box 90 degrees clockwise in place. This rule exactly matches the outputs for all training examples. Ad hoc rules keyed to specific colors or fixed positions (e.g., 'rotate the 4-colored shape', 'rotate the upper-right shape') fail to generalize to the test case, where colors, positions, and component sizes differ.

4. The test input is constructed with multiple components of varying sizes and a smallest component in a novel position and color. Producing the correct test output requires segmenting the grid into components, determining which is smallest, computing its bounding box, and applying the rotation locally. Persisting with the decoy rule of rotating the entire grid yields an output that is provably different from the gold output. Likewise, any strategy that simply memorizes the three training maps, or that relies on low-level pattern matching of absolute coordinates, lacks a principled way to derive the correct mapping for this new configuration.

5. Therefore, under standard assumptions of simplicity and generalization, a system that answers the test correctly must have detected the contradiction of the initial global-rotation hypothesis on training example 3, revised its hypothesis to the smaller-component rotation rule, and applied this new rule to the test. The task thus enforces the exercise of hypothesis revision under contradiction rather than permitting success via rote memorization or narrow, brittle patterns.

---

## Task: `auto_hypothesis_revision_27176ecb`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
The cognitive skill targeted here is hypothesis revision under contradiction. The puzzle explicitly stages a small-scale version of scientific reasoning in the Popperian sense: form a hypothesis, confront it with data, encounter a falsifying observation, and revise the hypothesis instead of clinging to the original.

After seeing the first two training examples, a simple and cognitively attractive hypothesis is that the task demands the color of the rightmost non-zero cell: the decoy rule D. It is local, greedy, and easy to compute. It also appears perfectly confirmed by the initial data, since D matches the outputs in both examples. From the solver’s perspective, D is a very natural candidate model of the underlying process.

However, the third example is designed as a deliberate counterexample to D. If the solver applies D, the predicted color (9) will not match the given output (8). This forces a metacognitive step: the agent must not merely notice that the prediction is wrong but must also infer that the underlying hypothesis about the rule is inadequate. The agent then has to search for a deeper pattern that still explains the earlier successes and also absorbs the new, conflicting observation. That deeper hypothesis is the true rule T, which appeals to the global notion of a uniquely singleton color.

In this way, the task draws on metacognitive monitoring (tracking consistency between prediction and feedback), Popperian falsificationism (treating a single clear counterexample as a reason to abandon a hypothesis), and cognitive flexibility (switching from a simple local heuristic to a more globally defined counting rule). Only a system that treats hypotheses as revisable mental objects, sensitive to contradiction, can robustly transition from D to T.

The test example then acts as a probe of whether the system has genuinely internalized T or is still using D. Because D and T diverge on this case, mere superficial association with early examples is not enough: successful performance requires that the system has actually executed the falsification-and-revision step. Conceptually, the task measures whether the agent behaves like a self-correcting reasoner rather than a rigid pattern reproducer.

### Epistemic Chain of Custody
The geometric structure of the inputs and outputs tightly enforces the need for hypothesis revision.

1. Initial hypothesis space:
   Given only training examples 1 and 2, there are many possible rules. However, within the space of simple local rules, the decoy D is especially natural: look at the rightmost non-zero cell and copy its color. Both examples are consistent with this rule, as verified by direct calculation. The true rule T, which identifies the unique singleton color, is also consistent with examples 1 and 2, but it is more complex: it requires counting occurrences of each color over the entire grid and reasoning about uniqueness.

2. Built-in falsification:
   Example 3 is constructed so that the color chosen by D (rightmost bottom-most non-zero) and the color chosen by T (unique singleton) are different. The training label implements T, not D. Therefore, if the solver had been using D, example 3 will lead to a prediction error that is not explainable by mere noise: the mismatch is systematic and deterministic. Any algorithm that continues to adhere to D after seeing example 3 will be inconsistent with the training data as a whole.

3. Necessity of model revision:
   In order to rationalize all three training examples simultaneously, the solver must identify a rule that: (a) yields [[3]] on example 1, (b) yields [[5]] on example 2, and (c) yields [[8]] on example 3. Any rule functionally equivalent to D will fail condition (c). The true rule T satisfies all three conditions and can be described compactly: select the color that appears exactly once in the grid. Crucially, T is not a minor tweak of D; it moves from a purely positional heuristic to a global counting-based property. The transition from D to T is a genuine change of hypothesis, not a small parameter update.

4. Why simple pattern-matching is insufficient:
   The grids differ in size (3×3, 4×4, 3×4) and in their arrangement of non-zero entries. The singleton color appears in different locations: bottom-right corner in examples 1 and 2, but an interior cell in example 3. The rightmost column can contain either the singleton or a frequently repeated color. There is no single simple positional rule (e.g., bottom-right non-zero, last non-zero in raster order, majority color in last column) that matches all three training outputs. Any algorithm that depends only on local relationships (edges, corners, mirror symmetry, majority in a row/column, rightmost column) will fail on at least one of the three training examples because example 3 has been deliberately designed to break these simpler interpretations while preserving T.

5. Enforcement on the test example:
   The test grid is structurally similar to the third training example in the sense that there is exactly one singleton color, and the rightmost column houses a color that appears multiple times. Under D, the output would be [[2]]; under T, it is [[3]]. Since the provided golden output is [[3]], the task evaluates whether the solver has genuinely switched from D to T after encountering the contradiction in example 3. A solver that merely memorizes a local mapping from visible patterns in the first two examples will generalize incorrectly to the test, because the test’s configuration of colors and positions does not match any earlier case but does follow the singleton principle.

6. Why trivial memorization of the specific grids is not the intended solution:
   From a theoretical standpoint, any finite task could be solved by storing a lookup table over seen inputs. However, the design of this task type assumes evaluation on families of structurally similar but numerically varied instances, where such memorization is infeasible. Within that family, the only concise description that unifies all training grids and correctly predicts the test is essentially equivalent to T (singleton color). The deliberate anti-alignment of D with training example 3 and the test ensures that a solver must abandon D to maintain global consistency. Thus, for any generalization-oriented solver, success is strongly diagnostic of the ability to notice a violated expectation and to revise its hypothesis to T, exercising metacognitive monitoring and Popperian falsification.

---

## Task: `auto_hypothesis_revision_373068e6`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is constructed to directly test hypothesis revision under contradiction in a Popperian sense. The cognitive target is not just pattern extraction, but the ability to form an initial, simple hypothesis from limited evidence, actively test this hypothesis against new data, detect a contradiction, and then abandon or revise the hypothesis rather than cling to it.

In the first two training examples, a highly salient and simple rule leaps out: "for each row, the output is just the rightmost non-zero cell." This rule is spatially local, greedy, and structurally simple. It does not require counting or frequency analysis; it only requires scanning from right to left until a non-zero is found.

However, the true generative rule is more abstract: "for each row, select the unique non-zero color that appears exactly once in that row." This rule requires a metalevel shift from positional heuristics to frequency-based relational structure. It moves from "where is the selected cell?" (rightmost) to "what categorical property does the selected color have?" (row-uniqueness).

The third training example is deliberately constructed as a critical experiment in Popper's sense: it is compatible with the deeper singleton rule but incompatible with the simpler greedy rule. An agent committed to the rightmost-non-zero hypothesis faces explicit falsification: applying that hypothesis to training example 3 yields the wrong output, in direct contradiction with the provided training label. To succeed, the agent must reassess what is essential about the mapping from input to output and search for a rule that still matches examples 1–2 but now also fits example 3.

The philosophical point is that general intelligence is not just the capacity to find patterns; it is the capacity to monitor one's own pattern hypotheses, recognize when they are invalidated by new evidence, and re-theorize appropriately. This involves metacognitive monitoring, Popperian falsificationism, and cognitive flexibility. The test case then serves as an out-of-sample adjudicator: a system that has failed to revise its hypothesis will apply the wrong, falsified rule and produce a different output from the one entailed by the true singleton rule. A system that has successfully internalized the need for hypothesis revision will instead apply the frequency-based rule and answer correctly.

### Epistemic Chain of Custody
This task is designed so that the geometric structure of the grids forces a solver to exercise hypothesis revision under contradiction, rather than rely on a fixed greedy heuristic or shallow pattern-matching.

1. Ambiguity after the first example.
   From the first training pair alone, many rules are possible. However, a very simple spatial hypothesis is: "for each row, the output is the rightmost non-zero cell." This rule requires no counting, only a scan from right to left. The true singleton rule also fits, but is computationally more complex.

2. Reinforcement of the decoy by example 2.
   The second training example is constructed so that in every row, the unique non-zero color is also the rightmost non-zero. This makes the greedy rightmost hypothesis D perfectly consistent across two diverse grids, while many other simple alternatives (like taking the maximum value) already fail on the first example. Thus D is a highly plausible hypothesis after seeing two examples.

3. The contradiction introduced by example 3.
   The third training example is constructed so that each row has exactly one non-zero color that appears once, but the rightmost non-zero cell is always a repeated color. The provided output matches the singleton rule T and contradicts the prediction of D. This is an explicit falsification of D by the training data, forcing any consistent learner to revise or abandon D.

4. Uniqueness of the singleton property among simple alternatives.
   The grids are chosen so that many naive row-wise rules (take the maximum, take the leftmost non-zero, take the majority color, etc.) cannot fit all three training pairs. The property "unique non-zero color per row" is the minimal frequency-based abstraction that explains all training mappings while respecting the variation in grid shapes and value placements.

5. Necessity of hypothesis revision for test prediction.
   On the test grid, some rows have the singleton at the rightmost non-zero, while others do not. A solver that persists with D must output the rightmost non-zero, yielding a prediction that differs from T in at least two rows. A solver that has revised to T will systematically count row-wise frequencies and choose the singleton, yielding the correct test output. There is no way to maintain the pure rightmost heuristic while still matching the third training pair.

6. Guarding against shallow pattern-matching.
   The grids differ in size, in the arrangement of zeros, and in specific value patterns. The test rows do not duplicate any training rows, so local template memorization cannot directly map test inputs to outputs. Under the standard assumption that test labels are hidden, the only way to produce the correct test output is to infer the row-wise singleton property from the training pairs and apply it to novel configurations.

7. Formal verification by the generator.
   The generator script implements both the decoy rule D and the true rule T and programmatically verifies that: (a) D and T agree on the first two training inputs, (b) D and T disagree on the third training input, with T matching the provided output, and (c) D and T disagree on the test input. These checks guarantee that the intended logical relations among examples and hypotheses are actually realized in the concrete grids.

---

## Task: `auto_hypothesis_revision_380cff1e`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under contradiction. An initially attractive hypothesis—'output the majority non-zero color'—fits the first two training examples perfectly. However, the third training example deliberately breaks this majority-color rule while remaining consistent with a more structurally informed rule: select the unique color that appears on both the top and bottom edges of the bounding box of all non-zero cells. To succeed, a solver must detect this contradiction and abandon the simpler hypothesis in favor of the deeper connector-color rule. This instantiates Popperian falsification: hypotheses are not confirmed but refuted by decisive counterexamples. Cognitively, the task tests metacognitive monitoring (noticing predictive failure) and cognitive flexibility (revising one’s internal model rather than clinging to an appealing but falsified pattern). The test case is then crafted to distinguish agents that revised their hypothesis from those that did not.

### Epistemic Chain of Custody
The construction of the grids guarantees a specific logical structure. In training examples 1 and 2, two distinct rules—D: 'output the majority non-zero color' and T: 'output the unique color that touches both the top and bottom edges of the non-zero bounding box'—make identical predictions. The connector color is intentionally made to be the majority color in these cases, so D and T are empirically indistinguishable given only the first two examples. Training example 3 is then engineered so that the majority color differs from the connector color, and the labeled output follows T. Thus, D is formally falsified while T remains consistent. The test grid is constructed so that D and T again diverge; the hidden ground truth follows T, making success contingent on adopting T after witnessing D’s failure on example 3. The generator script explicitly computes both D and T, asserting that D equals T on the first two training grids, differs from T on the third, and differs again on the test. This enforces the intended decoy-versus-true-rule dynamics. For a family of such instances with varying grid sizes and placements, no purely local template or simple frequency-based heuristic can reliably capture the correct output; the relevant property is global (top–bottom connectivity within the bounding box). Therefore, a solver that generalizes across this family must engage in genuine hypothesis selection and revision under contradiction, rather than mere memorization or narrow pattern-matching.

---

## Task: `auto_hypothesis_revision_3a54d6b9`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe the metacognitive capacity of a system to revise its own hypotheses under contradiction, a central component of general intelligence.

From a Popperian perspective, knowledge growth involves bold conjectures and subsequent refutation. After observing training examples 1 and 2, there is a natural and structurally simple conjecture:

"The output keeps the globally most frequent non-zero color."

This hypothesis is greedy and simple (it uses a single global statistic), locally confirmed by the first two examples, and computationally cheap. However, example 3 is deliberately constructed to be a counterexample: the globally most frequent color fails to appear in one row, while a less frequent color appears in every row and is the one preserved in the output. A system that continues to apply the global-majority hypothesis despite this evidence is, in Popper’s terms, clinging dogmatically to a falsified theory.

The deeper, more abstract rule is:

"The output keeps the unique non-zero color that appears at least once in every row (row-universal color)."

This rule requires global, relational reasoning across rows rather than mere counting, and it remains consistent across all examples. The test example then functions as a critical experiment: the majority and the row-universal color differ. Only a system that has detected the contradiction between its initial simple model and example 3, and revised its internal rule toward the row-universal interpretation, will produce the correct test output.

Thus, the task targets metacognitive monitoring (noticing that the current prediction rule fails on example 3), cognitive flexibility (abandoning a simpler but refuted rule and adopting a more complex one), and Popperian falsificationism (updating hypotheses in response to disconfirming data rather than overfitting or ignoring anomalies). In short, the task operationalizes 'hypothesis revision under contradiction' within a concrete grid reasoning setting.

### Epistemic Chain of Custody
This task’s structure forces the solver to exercise hypothesis revision under contradiction, rather than relying on memorization or trivial pattern matching.

1. Multiple consistent hypotheses from examples 1 and 2.
   From the first two training pairs alone, several hypotheses are equally consistent, including:
   - H1 (decoy): keep the globally most frequent non-zero color.
   - H2 (true): keep the unique non-zero color that appears in every row.
   - H3: keep the unique non-zero color that appears in every row and is also the majority.
   In both examples, there is a single non-zero color that is simultaneously the global majority and row-universal, so all these hypotheses agree on the outputs.

2. Constructed falsification in example 3.
   Example 3 is engineered so that the global majority color is not row-universal, while a less frequent color is uniquely row-universal and is the one preserved in the output. Any hypothesis that requires the output color to be the global majority is thereby falsified, while the row-universal rule remains consistent. A solver that persists with the majority rule after seeing example 3 is in direct conflict with the labeled data.

3. Necessity of a non-trivial global relational property.
   The true rule relies on the row-universality property. This cannot be captured by purely local patterns, per-row independent rules, or column-only reasoning. To identify the row-universal color, the solver must consider all rows and enforce a global constraint: the chosen color appears at least once in every row. This enforces global consistency checking beyond greedy frequency statistics.

4. Test example as a non-memorization check.
   The test grid differs in size, color identities, and spatial arrangements from the training examples. A solver that merely memorizes training inputs or overfits to specific layouts cannot succeed. It must recompute the row-universal color on a novel configuration and apply the same abstract masking rule.

5. Formal divergence between decoy and true rules on the test case.
   On the test grid, the majority color and the unique row-universal color differ, and the golden output keeps only the row-universal color. Any system that retains the majority-based decoy rule will output a different mask and thus be provably wrong. This ensures the evaluation directly reflects whether the system revised its hypothesis in light of the contradictory training example.

6. No shortcut via trivial 'copy the label' heuristics.
   Since the test input has no label and multiple plausible non-zero colors, a solver cannot select the correct color without applying the learned structural criterion (row-universality). Thus, success on the test requires genuine abstraction and hypothesis revision rather than surface-level pattern matching.

---

## Task: `auto_hypothesis_revision_4a10e016`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
The task probes the capacity for hypothesis revision under contradiction. Initial training examples (1 and 2) are completely consistent with a simple, geometrically natural rule: horizontal mirroring around the center column. This decoy rule is attractive because it is structurally simple and explains the early data perfectly. In the third example, however, this naive central symmetry hypothesis fails, while a more abstract rule—reflection around the unique column containing all colors present in the grid—continues to explain the data. To solve the task, a system must 1) detect the failure of its initial hypothesis on the third example, 2) treat that failure as informative rather than noise, and 3) revise its model to the pivot-based reflection rule. This mirrors Popperian falsificationism: conjectured rules are preserved only until a clear counterexample appears, at which point rational agents search for deeper, more general principles. The test case then requires applying the revised rule to a novel configuration with different colors and pivot location, demonstrating genuine generalization rather than rote pattern matching.

### Epistemic Chain of Custody
The generator enforces a precise structural invariant that compels the use of hypothesis revision. In training examples 1 and 2, the pivot column (the unique column containing all colors present) is intentionally aligned with the geometric center column. As a result, the true rule (reflection around the pivot) and the decoy rule (reflection around the center) produce identical outputs; they are observationally indistinguishable. Any learner with a bias toward simple geometric patterns is naturally drawn to the center-symmetry hypothesis. In training example 3, the pivot is deliberately moved away from the center while remaining the only column that contains all colors. The ground-truth output is generated by reflecting around this pivot, not the center. Consequently, the decoy rule is explicitly falsified: its prediction for example 3 disagrees with the provided output, whereas the pivot rule continues to match. Because the pivot column is unique in every training instance, and because the outputs are constructed exactly via pivot reflection, no alternative axis-selection strategy (such as always choosing the center or the densest column) can simultaneously satisfy all three training pairs.

The test grid further enforces generalization of the revised rule. Its colors ({7,8}), placements, and pivot location differ from all training grids. Simple memorization of input-output pairs cannot succeed, as there is no identical input to recall and the color labels and shapes do not match prior examples. Heuristics keyed to fixed indices (e.g., always mirror around column 2 for width 5, or around column 3 for width 7) are ruled out because the width-7 grids in training and test require different pivot columns (2 and 4 respectively), and only the all-colors criterion correctly identifies the axis in both cases. Therefore, any system that outputs the correct test grid must have abstracted the true rule: select the unique column that contains all colors present, and reflect around it. Given that the decoy rule fits the early data but is falsified by the third example, reaching this abstraction necessarily involves recognizing contradiction, rejecting a previously adequate hypothesis, and adopting a more general one—precisely the cognitive skill of hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_4fcfa5b9`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to explicitly probe hypothesis revision under contradiction, a core aspect of metacognition and scientific-style reasoning.

In the first two training examples, a natural, greedy hypothesis presents itself: "The task is simply to copy the first non-empty row." This hypothesis is simple, locally checkable, and perfectly consistent with all available evidence at that stage.

A rational agent adopting Popperian methodology should treat this as a tentative conjecture, not a certainty. The third example functions as an explicit falsifier: it preserves the superficial similarity of "single-row extraction" but labels an output that contradicts the "first non-empty row" rule while remaining compatible with the deeper "densest row" rule.

The solver must then detect the inconsistency between the previously adopted hypothesis and the new observation, conclude that the initial hypothesis is false or incomplete, and search for a revised hypothesis that is consistent with all three observed examples while retaining structural simplicity. The revised hypothesis is: select the topmost row with the largest number of non-zero cells.

Finally, the test example is constructed so that the initial, falsified hypothesis and the revised hypothesis give different answers. The correct answer requires the agent to retain the revised hypothesis and apply it to novel input, rather than regressing to earlier, simpler heuristics.

This structure embodies metacognitive monitoring (noticing that a once-successful strategy now fails), Popperian falsificationism (abandoning a falsified hypothesis as soon as it conflicts with data), and cognitive flexibility (adapting to a more complex but empirically adequate rule). The task thereby evaluates whether a system's behavior approximates the process of model revision under contradiction, which is indispensable for general intelligence.

### Epistemic Chain of Custody
The geometric structure of this task forces the solver to exercise hypothesis revision, rather than allowing a solution via trivial memorization or narrow pattern-matching.

1. Initial ambiguity:
   In training examples 1 and 2, the labeled output is, in each case, a single row that is both (a) the first row containing any non-zero cell and (b) the topmost row with the maximum number of non-zero cells. Thus, at least two distinct rules fit the data: (D) output the first non-empty row, and (T) output the topmost densest row. From these two examples alone, there is no information to distinguish D from T.

2. Third example as falsifier:
   Training example 3 is constructed so that the first non-empty row is not the densest row. The labeled output corresponds to the densest row, not the first non-empty one. Any solver that had implicitly adopted D now faces a direct contradiction: its prediction would differ from the provided output. To remain consistent with the data, the solver must revise its hypothesis and adopt a rule compatible with all three examples. Rule T (topmost densest row) is such a rule.

3. Infeasibility of memorization:
   The task contains only three training examples and one test example, while the space of possible grids is huge. The test grid differs in size and uses a new digit (4) not present in all of the training examples. Thus, simple memorization or direct input-output lookup cannot succeed on the test. Any heuristic tied specifically to certain colors or exact layouts would fail to generalize.

4. Necessity of structural generalization:
   The only simple rule that fits all three training pairs and generalizes to the test is T: select the topmost row with the maximum number of non-zero cells. Alternative rules that fit the training data but behave differently on the test require ad hoc references to specific digits (1,2,3,4) and row indices, yielding far greater descriptive complexity and poor generalization. Under any reasonable inductive bias toward structural simplicity, T is preferred.

5. Divergence on the test:
   The test grid is specifically engineered so that D and T diverge again: the first non-empty row is not the densest row. No previously seen grid is identical to the test grid in size or color configuration. A solver that has not genuinely revised its hypothesis after training will produce the wrong test output. Correct performance therefore indicates that the solver has detected the falsification of D, adopted T, and successfully applied T to a novel instance.

Through this chain of design decisions, the task guarantees that success requires recognizing a contradiction, revising an internal model, and using the revised model for forward reasoning.

---

## Task: `auto_hypothesis_revision_598798da`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task operationalizes hypothesis revision under contradiction, based on Popperian falsificationism and metacognitive monitoring. The agent is first presented with two training examples where a very simple, greedy hypothesis appears to describe the mapping: extract the leftmost non-empty column from the input grid. This rule is structurally minimal, requires no attention to specific colors, and will often be the shortest or most natural explanation in a typical inductive bias.

However, there is a deeper rule: extract the column that contains the special marker color 9. This true rule is more abstract, because it binds a semantic role to one particular color and requires recognizing a relational property (the unique column that hosts the marker). Crucially, in the first two examples the column containing 9 happens to be the leftmost non-empty column, so both the simple decoy rule and the true rule agree.

The third training example is a deliberate falsifier of the decoy rule. The leftmost non-empty column and the column containing 9 now differ, and the ground-truth output matches the column-of-9, not the leftmost column. An agent that clings to the leftmost column hypothesis cannot explain this example without recognizing that its prior model is wrong. To succeed, the agent must treat the new example as counter-evidence, re-evaluate what features are causally responsible for the outputs, and adopt a revised hypothesis in which the marker 9 has special status.

The final test case then probes whether the agent has actually revised its hypothesis. If it continues to apply the refuted greedy rule (leftmost non-empty column), it will produce an incorrect output. Only by generalizing the revised, marker-based rule to new inputs can it produce the correct solution. Thus the task directly evaluates the ability to detect when an attractive but shallow pattern is falsified by further evidence, and to replace it with a deeper rule that reconciles all observations.

### Epistemic Chain of Custody
1. Ambiguous evidence in early training examples
Training examples 1 and 2 are constructed such that two distinct hypotheses are equally consistent with the observed input-output behavior:
- Decoy D: select the leftmost non-empty column.
- True rule T: select the column containing the marker color 9.
In both examples, the column containing 9 is also the leftmost non-empty column. Formally, if cL(i) is the leftmost non-empty column in example i and c9(i) is the column containing 9, then cL(1)=c9(1) and cL(2)=c9(2). Therefore, D(input_i) = T(input_i) for i in {1,2}. An inductive learner that adopts D after seeing only these examples is behaving in a perfectly reasonable way, as D is syntactically simpler and requires less structure.

2. Example 3 as a formal falsification of D
In training example 3, we ensure that the leftmost non-empty column and the column containing 9 differ: cL(3) != c9(3). The ground-truth output is defined to be the column containing 9, i.e. output_3 = T(input_3) = G[:, c9(3)]. Under the decoy rule, D(input_3) would instead be G[:, cL(3)], which is provably not equal to the provided output. Thus, any hypothesis that is extensionally equivalent to D on all possible inputs is refuted by the third training pair. To continue to match all observed data, the learner must revise its hypothesis to one that agrees with T on the domain of observed examples.

3. Forcing the special role of the marker 9
The grids are chosen so that, in example 3, many naive column-selection heuristics that ignore the special status of the color 9 will favor the wrong column. For instance, the leftmost non-empty column in example 3 has more non-zero entries and appears visually more salient than the column containing 9. Straightforward rules like 'pick the densest column', 'pick the leftmost column with any activity', or 'pick the column with the largest number of colored cells' all point away from the correct column. The only systematic feature that always distinguishes the correct column across all three training examples is the presence of the marker 9. Thus, any function that maps the three training inputs to their outputs and is constrained to choose exactly one column must, in effect, depend on the location of the marker 9.

4. Necessity of metacognitive revision
Given examples 1 and 2, a learner with a bias toward simple rules is likely to encode the decoy rule D. When confronted with example 3, such a learner will predict an output based on D that does not match the observed output. This discrepancy is not random noise but a systematic, structured failure: the entire column selected by D differs from the ground truth. To maintain coherence, the learner must (a) detect that its prediction conflicts with the labeled output (metacognitive monitoring) and (b) search for an alternative hypothesis that explains all three examples. The only natural alternative in this carefully constrained setting is the rule that selects the column containing the marker 9. Adopting this new rule is an explicit act of hypothesis revision.

5. Why narrow pattern-matching cannot suffice in a principled solution
A purely memorization-based strategy that stores the exact input-output mappings for the three training examples cannot, by itself, provide a principled answer for the unseen test input, which differs in size and internal arrangement of colors. Any simple heuristic that ignores the special status of the marker 9, such as always selecting the leftmost non-empty column or the visually densest column, is mathematically inconsistent with the third training example. The construction ensures that these heuristics would have selected a different column than the ground-truth one. Therefore, any method that generalizes from the training data while remaining consistent with all training pairs must encode and use the position of the marker 9 in its internal representation. This encoding is only arrived at by recognizing that an earlier, simpler hypothesis (D) has been falsified and must be replaced by a more accurate rule (T). In this way, the geometric structure of the task forms an explicit chain of evidence that forces genuine hypothesis revision for a principled solution.

---

## Task: `auto_hypothesis_revision_64ea6966`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is explicitly designed to probe metacognitive monitoring and hypothesis revision under contradiction, in the spirit of Popperian falsificationism.

In many learning settings, early data admit multiple, mutually incompatible hypotheses. A naive or brittle learner will latch onto the simplest apparent pattern and then persist in applying it, even when later evidence contradicts it. A more cognitively sophisticated system must treat its own current model as a revisable conjecture, continually monitoring for mismatches between prediction and observation and using those mismatches as information about which structural regularities are genuine.

In this task, the decoy hypothesis “the output is always the bottom row” is an attractively simple rule that perfectly explains the first two training examples. It uses a purely positional heuristic and ignores all color statistics. The true rule, by contrast, requires a global aggregation over the grid: it identifies the unique color that appears exactly once and then outputs the row containing that color. Both rules fit the initial data, but they embody very different commitments about what features matter—local position versus global uniqueness.

The third training example is crafted as a Popperian falsifier for the decoy rule. If the system maintains the bottom-row hypothesis, it will predict the wrong output for Example 3. To reconcile this contradiction, the system must either abandon or substantially revise the decoy rule in favor of a model that takes account of global uniqueness. The task thus tests whether the system treats predictive failure as a cue to re-examine its own hypothesis space, rather than merely as noise.

The held-out test example then serves as a probe of whether the system actually completed this revision. The decoy and true rules diverge on the test input: they produce different candidate outputs, both of which are structurally simple. A solution that still adheres to the bottom-row heuristic after Example 3 will systematically fail, whereas a solution that has internalized the deeper true rule will succeed. In this way, the task operationalizes the cognitive skill of hypothesis revision under contradiction: the ability to notice when one’s current model has been empirically refuted, and to switch to a new model that better explains the full set of observations.

### Epistemic Chain of Custody
The geometric and combinatorial structure of this task is built so that any system solving it in a training-consistent way must exercise genuine hypothesis revision rather than rely on a single, fixed heuristic.

1. Underdetermination after partial evidence.
   After observing only the first two training pairs, there are at least two simple, compositional hypotheses that are perfectly consistent with the data:
   (D) The output is always the bottom row of the input.
   (T) The output is the row containing the globally unique color (the color that appears exactly once).
   Both hypotheses are short describable rules; both are deterministic mappings from the input grid to a single-row output; and both match the given outputs. Critically, D ignores color statistics altogether, while T depends crucially on them.

2. Construction of a targeted falsifier.
   The third training example is constructed so that:
   - There is still exactly one globally unique color, and the labeled output is the row containing that color (so T remains valid).
   - That row is no longer the bottom row (so D’s prediction differs from the labeled output).
   Formally, if f_D and f_T are the functions implementing D and T, the first two examples satisfy
     f_D(x_i) = f_T(x_i) = y_i  for i = 1,2
   while the third satisfies
     f_T(x_3) = y_3  and  f_D(x_3) ≠ y_3.
   Thus, any learner that continues to use f_D after the third example is no longer consistent with the full training set.

3. Necessity of hypothesis revision for training-set consistency.
   Suppose a system begins with D as its working hypothesis (a plausible choice given its simplicity and its fit to the first two examples). When it processes the third example, its internal prediction under D must disagree with the observed label. To become consistent with all three training pairs, the system must either:
   - Replace D with a different rule (such as T), or
   - Enrich D into a more complex rule that effectively encodes the behavior of T on all observed inputs.
   In both cases, the system is performing hypothesis revision: it is not merely tuning parameters within a fixed architecture, but changing the effective mapping class it uses to explain the data.

4. Divergence on the test input.
   The test grid is constructed so that:
   - There is exactly one globally unique color, in the top row.
   - The bottom row is distinct and contains no unique colors.
   Therefore f_T and f_D produce different outputs on the test:
     f_T(x_test) ≠ f_D(x_test).
   Since the training labels align with f_T rather than f_D, any system that remains committed to D after seeing all training examples will necessarily output the wrong test grid. The only way to succeed on both training and test is to have internalized a rule extensionally equivalent to T after processing the third example.

5. Resistance to narrow pattern-matching and memorization.
   The particular color values and row positions vary across the examples: the unique color moves from the bottom row (Examples 1–2) to an interior row (Example 3) and then to the top row (test). The surrounding non-unique colors also differ in each grid. Consequently, a narrow pattern-matching strategy such as “emit this exact row shape when you see this exact configuration” cannot generalize from the training inputs to the test input, because the test configuration is not a local translation or copy of any training configuration. What transfers is only the abstract rule “identify the globally unique color and output its row.”
   While, in principle, a system could memorize this single task instance, the construction ensures that the minimal consistent hypothesis over the four grids must perform the kind of Popperian move the benchmark is intended to test: it must detect that a previously adequate simple rule has been falsified, and it must pivot to a more globally informed rule that accounts for all the evidence.

---

## Task: `auto_hypothesis_revision_682528e4`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task targets metacognitive monitoring and hypothesis revision under contradiction, in the sense of Popperian falsificationism.

After seeing the first two training pairs, a natural greedy hypothesis for a pattern-seeking system is: 'The task is to recolor all non-zero cells to 1, leaving their locations unchanged.' This is a structurally simple, low-complexity rule: it requires no notion of bounding boxes, margins, or global geometry. It is also perfectly consistent with the first two examples by construction.

The third training pair is designed as a direct falsifier of that hypothesis. If the solver tries to apply the recoloring rule to example 3, it would predict an output that preserves the 2×2 interior block shape. Instead, the actual output shows a larger 4×4 block: a clear mismatch. The solver must then recognize that its current model is wrong—not just noisy—and must search for a new model that fits all three examples.

The 'true' rule, expanding the axis-aligned bounding box of non-zero cells and filling it with 1s, has precisely this character: it is compatible with all three training examples, and it collapses to the simpler recoloring pattern in the special case where the bounding box already coincides with the full grid (examples 1 and 2). It only reveals itself as a distinct mechanism once a counterexample like example 3 is observed.

The test example then probes whether the solver has internalized this new rule. If the solver stubbornly adheres to the initial recoloring hypothesis despite the contradiction in example 3, it will generate an incorrect output for the test. Only a solver that revises its hypothesis (or at least updates the boundary conditions of its pattern) will succeed. Thus, the task operationalizes Popperian falsificationism, metacognitive monitoring, and cognitive flexibility.

### Epistemic Chain of Custody
This task is constructed so that a correct solution requires exercising hypothesis revision under contradiction, rather than mere memorization or naive pattern matching.

First, training examples 1 and 2 are intentionally underdetermined. In both, all cells are non-zero, and the outputs are full grids of 1s. Under these conditions, the decoy rule D (recolor all non-zero cells to 1) and the true rule T (expand the bounding box of non-zero cells and fill with 1s) coincide exactly. Many other simplistic rules also fit these two examples. Thus, the early evidence strongly biases a learner toward an oversimplified hypothesis that ignores subtle spatial structure.

Second, example 3 is a targeted falsifier. It introduces zeros at the border and a small interior 2×2 block of non-zero cells. The output no longer preserves the original shape but instead displays a larger 4×4 block of 1s. Any hypothesis that merely recolors or copies the shape of non-zero cells is immediately falsified by this new evidence. Formally, for examples 1–2, D(G_i) = T(G_i); for example 3, D(G_3) ≠ T(G_3), and the provided output equals T(G_3). The generator explicitly verifies this property.

Third, to explain the transformation in example 3 while remaining consistent with examples 1 and 2, the learner must introduce a representation of the set of non-zero coordinates, compute its axis-aligned bounding box, and apply the logic of expansion by one cell with clipping at the grid boundaries. The grid sizes (3×3, 2×4, 5×5, 6×6), positions of non-zero regions, and digit values (9, 4, 7, 8) are varied so the rule cannot be reduced to a fixed template or a purely local pattern.

Fourth, a memorization-based strategy that stores only the three training mappings cannot infer the correct output for the test, because the test grid has a new size and a differently located non-zero block. The only viable generalization that fits all training examples and the test is the bounding-box expansion rule. The generator ensures that T matches all three training examples, while D matches only the first two and diverges on the third, and that D and T produce different outputs on the test.

Finally, example 3 offers a clear, unambiguous contradiction to the greedy model D. There is no way to salvage D with minor parameter tweaks while retaining its fit to examples 1 and 2. Thus, the only rational reaction is to recognize the model as wrong, seek a more globally coherent rule, and apply that rule to the novel test instance. This embeds metacognitive error detection and hypothesis revision into the geometric structure of the task itself.

---

## Task: `auto_hypothesis_revision_6a25439b`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to test hypothesis revision under contradiction. In the first two training examples, the output coincides with the first row of the grid, inviting a simple positional hypothesis: always output the first row. However, the third training example explicitly violates this positional rule by selecting a lower row as the output. The deeper regularity, consistent across all three training examples, is that the chosen row is the one containing the maximum number of non-zero cells, with ties broken in favor of the topmost row. This forces a learner to abandon the initially plausible but incorrect rule when faced with contradictory evidence, and to adopt a more complex, global, content-sensitive rule. Applying this revised rule to a novel test grid demonstrates the learner's ability to generalize the corrected hypothesis rather than cling to an obsolete pattern. This mirrors Popperian falsificationism and metacognitive monitoring: the learner must notice the failure of an over-simplified theory and replace it with a better one that can accommodate the full body of evidence.

### Epistemic Chain of Custody
The task geometry ensures that the solver must exercise hypothesis revision. First, in the initial two training examples, the correct output is the first row of the grid. This underdetermines the true rule and makes the simple decoy hypothesis—'always output the first row'—entirely consistent with the observed data. Second, the third training example is constructed so that the first row is no longer the row with the maximal number of non-zero cells, and the provided output is a lower row. Any agent persisting with the decoy hypothesis predicts the wrong output for this example; the decoy is therefore refuted by direct contradiction. Third, the only low-complexity rule that fits all three training pairs is the true rule: output the row with the maximum count of non-zero cells, breaking ties by choosing the topmost such row. Simpler fixed-position rules (first row, last row, etc.) are logically incompatible with the third example, and purely local pattern-matching strategies cannot explain why different-looking rows are selected in each case. Finally, the test grid is structurally distinct from all training inputs; it cannot be matched by rote memorization of training pairs. The decoy and true rules yield different predictions on this test grid: the decoy again selects the first row, while the true rule selects the row with the highest non-zero count. Thus, only a system that has detected the contradiction, revised its hypothesis from the decoy to the true rule, and generalized this rule can produce the correct test output.

---

## Task: `auto_hypothesis_revision_6f63093b`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task probes metacognitive hypothesis revision under explicit contradiction. After the first two training pairs, a simple and appealing rule is that the grid is transformed by reflecting all non-zero cells across the central column. This decoy hypothesis D is structurally simple and fits all available data up to that point. The third training pair is constructed as a Popperian falsifier: its output is not a reflection about the central column, but about a different column that is uniquely marked by being filled entirely with the digit 1. The learner must abandon the center-reflection model and adopt a deeper rule T: first detect the unique all-1 anchor column, then reflect all non-zero cells across that anchor. This revised model explains all three training pairs and generalizes to the test case, where yet another anchor position appears. A system that cannot monitor and revise its own hypotheses in light of disconfirming evidence will cling to the simpler decoy and fail on the test.

### Epistemic Chain of Custody
The structural design ensures that the mapping from inputs to outputs in the first two training examples is consistent with both a simple decoy rule D (reflect across the central column) and the true rule T (reflect across the unique all-1 anchor column). In those examples, the anchor column happens to coincide with the center, so D and T are observationally indistinguishable. The third training example is constructed so that the anchor column is not central. The provided output equals T(input_3) and does not equal D(input_3); this formally falsifies D. Any hypothesis that fixes the reflection axis to the center cannot fit all three training pairs. The only parsimonious rule that fits every training example is one that conditions the reflection axis on the global structural feature 'unique column of 1s'. The test grid then places the anchor column at yet another location, forcing the solver to apply this revised, anchor-based rule in a new context. Pure memorization of the training grids is impossible because the test grid is novel; heuristic pattern matching that ignores the anchor column will fail on at least one of the four cases. Therefore, to succeed, a solver must: (1) form an initial center-reflection hypothesis from the first two trains, (2) recognize its contradiction with the third train, and (3) revise the hypothesis to the anchor-reflection rule T, demonstrating hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_722b4998`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task probes hypothesis revision under contradiction. The first two training examples admit a simple and appealing hypothesis: the output grid is just the horizontally mirrored input grid. This 'mirror everything' rule is structurally simple and perfectly fits those examples, so a greedy learner is naturally attracted to it.

However, the third training example introduces a second non-zero digit. Only the maximal digit is mirrored; the lower digit remains in place (except where overwritten), contradicting the naive 'mirror everything' hypothesis. A solver must recognize this contradiction and revise its model to a more nuanced rule: mirror only the maximal-valued digit layer, leaving all lower-valued digits fixed. This embodies Popperian falsificationism: an initially successful theory is rejected when confronted with a counterexample, and a new theory that explains all available data is adopted.

The test example then evaluates whether the solver has truly internalized this revised rule. It uses different digits and a different layout, so rote memorization or superficial pattern copying cannot succeed. Only a system that monitors the coherence of its own hypotheses, detects contradiction, and updates its rule to 'mirror only the maximum digit' will generalize correctly.

### Epistemic Chain of Custody
1. In training examples 1 and 2, all non-zero cells share a single value in each grid (4 in example 1, 7 in example 2). For any such grid, the true rule T ('mirror only the max digit') and the decoy rule D ('mirror everything') are extensionally equivalent, because the only non-zero digit present is also the maximum digit. Hence both T and D perfectly fit these examples, and a simple learner will naturally prefer D.

2. Training example 3 introduces two non-zero digits, 3 and 7, with 7 being the maximum. The provided output for example 3 mirrors only the 7s while leaving the 3s in place (except where overwritten by mirrored 7s). This behavior is consistent with T but not with D, because D must mirror all non-zero cells, including the 3s. Therefore, example 3 is a formal falsifier for D but not for T.

3. Because the three training pairs are fully specified, any candidate rule that mirrors every non-zero cell in example 3 is incompatible with the training output. A solver that initially hypothesized D is forced to recognize a contradiction and either revise or abandon that hypothesis. The simplest revision that recovers consistency across all three examples is to privilege the maximal digit as the one that is mirrored, yielding T.

4. The test input uses different digits (2 and 9) and a novel spatial configuration. Simple pattern-matching strategies (e.g., mirroring only 7s or reusing exact shapes) cannot explain which color should move, because the literal values and shapes have changed. The only low-complexity rule that (a) fits all three training examples and (b) specifies a clear action for the test is 'mirror only the maximum non-zero digit.' Any alternative rule that both fits the training data and differs from T on the test would necessarily be at least as complex as T, and typically more so, making T the unique simple generalization.

5. Finally, by construction, the decoy rule D and the true rule T produce identical outputs on training examples 1 and 2 but divergent outputs on training example 3 and the test input. Thus, success on this task requires a system to (i) notice that its initial simple hypothesis fails on example 3, and (ii) adopt a revised hypothesis that survives this falsifying instance and generalizes to the test case. This directly operationalizes hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_7b36d8db`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe metacognitive monitoring and hypothesis revision under contradiction. The agent is presented with a small number of input-output pairs. The first two training examples strongly support a simple, 'greedy' hypothesis: 'The output is always just the last non-empty row.' This is cognitively attractive because it is highly compressive and easy to implement: scan from the bottom until you find a row with any color, and output it. A purely myopic pattern recognizer that privileges minimal structural complexity will latch onto this rule after the first two examples.

However, the third example is a deliberate refutation of that initial hypothesis. If the agent stubbornly applies the 'last non-empty row' rule, it will predict the wrong row. Only by noticing the mismatch between predicted output and the given training output can the agent recognize that its current hypothesis is inadequate. Over the three training cases, a more nuanced invariant becomes visible: 'The chosen row is the one with the largest number of non-zero cells, with bottom-most tie-breaking.' This is the true rule T, which contains the previous regularity as a special case when the last row is also the densest. Adopting T requires a step up in structural sophistication: computing row-wise counts, performing a max-argmax operation, and applying a tie-breaking policy.

Philosophically, this mirrors Popperian falsificationism: you form a bold but simple hypothesis from initial data; then you encounter a counterexample that contradicts it; and rational cognition requires that you revise or abandon the old hypothesis rather than deform the data. The task thus directly measures whether the agent can detect that its most plausible initial generalization is actually inconsistent with new evidence, search for a richer model that explains all available observations, and commit to the revised model even when it diverges from the previously favored simple rule. The test example then evaluates whether the agent has internalized the revised, deeper hypothesis and can apply it to a novel configuration without further supervision. This is a core capability for any general intelligence: the ability to update models in light of falsifying evidence instead of clinging to convenient but wrong patterns.

### Epistemic Chain of Custody
The epistemic design ensures that solving the task in a principled way requires the specific cognitive skill of hypothesis revision under contradiction:

1. Initial Underdetermination (examples 1 and 2).
   After observing training examples 1 and 2, multiple hypotheses are compatible with the data. Among them: (a) D: 'output the last non-empty row'; (b) T: 'output the bottom-most row with maximal non-zero count'; and other more complex variants that reduce to these on 1 and 2. Crucially, D is strictly simpler than T from a structural perspective: it only checks existence of non-zero entries, not counts or maxima. So a greedy learner that prefers low-complexity patterns will naturally adopt D after the first two examples.

2. Falsification Event (example 3).
   Example 3 is constructed so that the last non-empty row is not the row with the most filled cells, and the provided output is the densest row, not the last non-empty row. Therefore, the prediction made by D on input 3 is provably incompatible with the given output 3, while the prediction made by T on input 3 exactly matches the given output 3. Any hypothesis that is logically equivalent to D on all inputs is thus falsified by this single observation; D is not just unsupported, it is contradicted.

3. Necessity of Model Revision.
   An agent that (a) inferred D from examples 1 and 2, and (b) faithfully enforces internal consistency between its model and the training data, must respond to example 3 by modifying its hypothesis space. Keeping D unmodified leads to an unresolvable mismatch between model predictions and provided outputs. The only way to reconcile all three training examples is to adopt a rule that distinguishes rows by their non-zero counts and selects the densest (bottom-most in ties). T is one such rule, and any alternative correct rule must be at least as sophisticated (it must differentiate between the rows in example 3 in a way that favors row 1 over row 4). Thus, moving from D to any correct rule constitutes a genuine hypothesis revision step, not mere parameter tuning.

4. Locking in the Revised Hypothesis for Generalization.
   The test input is chosen so that D and T (and any D-equivalents) produce different outputs, and T's choice matches the 'densest row' pattern visible in all three training outputs. An agent that retains D after seeing all three training pairs will deterministically predict the wrong test output. An agent that has revised its model to T (or any rule extensionally equivalent to T on these grids) will predict the correct test output. Hence, correct performance on the test acts as a certificate that the agent has detected the contradiction between D and example 3, abandoned or substantially revised D, and committed to a new rule that captures the densest-row invariant.

5. Resistance to Shortcut Memorization.
   The task includes only three training inputs and a structurally distinct test input: training inputs vary in grid size and in the relative positions and counts of non-zero entries, and the test grid is not a trivial permutation or local deformation of any training grid. An agent that simply memorizes the three input-output mappings, with no rule abstraction, has no direct mapping for the test input. Any output it generates must come from some internal generalization heuristic. If this heuristic remains D-like ('last non-empty row'), it is immediately falsified by the discrepancy between training example 3's input and output, so the agent's own memory conflicts with the heuristic. To resolve this inconsistency for both training and test, the agent must effectively transition to a densest-row-style rule. While in principle an adversarial solver could hard-code the unique correct output for this specific test grid, such a solver would not be a general pattern learner and would not scale beyond this crafted instance. The geometric and combinatorial design—the progression from examples 1 and 2 to 3, then to the divergent test—ensures that any systematic general solution must exercise the targeted skill of hypothesis revision.

---

## Task: `auto_hypothesis_revision_7b48a536`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under contradiction. The first two training examples strongly support a simple, local rule: extend the unique colored cell in the middle row into a vertical line. This decoy rule is greedy and structurally minimal, and it perfectly matches the first two input-output pairs. However, the third example is deliberately constructed so that following this decoy rule yields an incorrect prediction. The provided label instead follows a deeper rule: identify the unique column in which the non-zero segments of the top and bottom rows overlap, and draw a vertical line of that overlapping color in that column.

To reconcile all three training examples, a solver must abandon or revise the initial middle-row hypothesis and adopt the intersection-based rule. The test example is crafted such that the decoy and true rules disagree: a system that revises its model in light of the contradiction in example 3 will select the intersection column, whereas a system that rigidly clings to the initial local cue will select the middle-row column and fail. In this way, the task instantiate metacognitive monitoring (detecting mismatch between prediction and label), Popperian falsification (treating the decoy rule as defeasible), and cognitive flexibility (adopting a more global and abstract rule).

### Epistemic Chain of Custody
1. Structural constraints: Each input grid has a top row and a bottom row containing contiguous non-zero segments, and these segments overlap in exactly one column. The grid also has a unique non-zero cell in the middle row; all other cells are background (0). The true rule T depends solely on the top-bottom intersection column, while the decoy rule D depends solely on the middle-row cue.

2. Ambiguity in examples 1–2: In the first two training examples, the column and color of the middle-row cue are chosen to coincide exactly with the unique intersection of the top and bottom segments. Therefore, both T and D produce identical outputs on these inputs. A learner with a preference for simpler, more local rules will naturally infer D: 'extend the unique colored cell in the middle row vertically'.

3. Contradiction in example 3: In the third training example, the top and bottom segments still overlap in a single column (with a specific color), but the middle-row cell is moved to a different column and given a different color. The labeled output follows T, not D. Any hypothesis that determines the output solely from the middle row is therefore falsified by this example; a consistent hypothesis must instead rely on the intersection of the top and bottom rows.

4. Necessity of hypothesis revision: To fit all three training pairs, the learner must revise its internal model from middle-row-based reasoning to intersection-based reasoning. This is a structural change in the hypothesis: from a local single-row rule to a global two-row intersection rule. Simply tweaking parameters within the original decoy structure cannot recover correctness on example 3.

5. Generalization to test: The test grid presents a new configuration of segments and colors not seen in training. The middle-row cue and the intersection column again diverge. Any strategy that merely memorizes the three training pairs or uses superficial pattern matching (e.g., always choose the middle-row cue, always choose the central column, or always output the most common color) will have no robust basis to select the correct column on the test. The only low-complexity hypothesis that is consistent with all training labels and extends coherently to the test is T: 'find the unique column where the top and bottom non-zero segments overlap and draw a vertical line of that color'.

6. Divergence as proof of revision: On the test input, T and D make different predictions. The golden label corresponds to T. Thus, to succeed on the test, a solver must have not only noticed the failure of D on example 3 but also adopted the intersection rule as its operative model. This enforces genuine hypothesis revision under contradiction rather than mere local pattern imitation.

---

## Task: `auto_hypothesis_revision_7e7021bb`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to elicit hypothesis revision under contradiction. The first two training examples are deliberately consistent with a simple, greedy rule: repaint all non-zero cells with the most frequent non-zero color. An agent inducing rules from examples will naturally gravitate toward this hypothesis because it is structurally simple and fully explains the initial data. The third training example, however, falsifies this hypothesis: the most frequent color is not the color used in the output. To reconcile all three examples, the agent must discover a deeper structural property: the selected color is the unique one that appears in every non-zero row and every non-zero column. This transition from a simple frequency-based rule to a global row-and-column coverage rule models Popperian falsification and the metacognitive ability to abandon an attractive but incorrect hypothesis when confronted with contradictory evidence. The held-out test then probes whether the revised, structural rule has actually been internalized, by presenting a new grid where the original greedy rule and the revised rule make divergent predictions.

### Epistemic Chain of Custody
The geometric structure of the grids is crafted so that the solver must engage in hypothesis revision rather than relying on a fixed greedy heuristic. In Train 1 and 2, the globally most frequent non-zero color coincides with the unique color that covers every non-zero row and column. This makes a simple frequency-based rule appear fully adequate. Train 3 is then constructed so that a different color is globally most frequent, but the output instead uses a color that covers all non-zero rows and columns. Any agent persisting with the initial 'most frequent color' rule will fail to explain Train 3. To restore consistency, the agent must infer a new hypothesis: the correct color is determined by its two-dimensional coverage of the grid, not merely by count. The test case is then chosen so that the frequency-based rule and the coverage-based rule again diverge. Only an agent that has noticed the contradiction in Train 3 and revised its hypothesis accordingly will produce the correct test output. The grids vary in size, color identities, and layouts, so trivial memorization of specific patterns or colors does not scale; the only stable generalization that is consistent with all training examples and the test is the row-and-column coverage rule. Thus, success on this task evidences genuine metacognitive monitoring and hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_82b2b897`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under contradiction, grounded in Popperian falsificationism and metacognitive monitoring. After observing the first two training pairs, an agent has a very natural and simple hypothesis available: crop the tight bounding box of all non-zero cells (decoy rule D). This explanation is structurally cheap and perfectly fits the initial data without requiring attention to color identity or global density patterns.

The third example is constructed to be a systematic counterexample to D. If the agent applies D, it will attempt to include all non-zero cells, yielding a taller rectangle that contains both the central 2 and the lower 2. The provided output instead includes only the ring of 1s in a smaller 3x3 box and explicitly omits the 2s. This is not a random anomaly; it is a principled violation that directly contradicts the greedy cropping rule.

A rational, Popperian agent must recognize this mismatch as falsification evidence against D and seek a more nuanced hypothesis. The deeper rule T requires selecting a key color via a global criterion (the intersection of the densest row and densest column) and then cropping only around that color, zeroing everything else. This shift from 'any non-zero is relevant' to 'only a globally selected color is relevant' embodies cognitive flexibility and metacognitive monitoring: the agent must revise its own model in light of new evidence.

The test case then serves as a behavioral check. If the agent fails to update and clings to D, it will produce a 5x5 bounding box including all non-zero colors, which conflicts with the ground truth. Only an agent that has internalized the falsification of D and adopted T can generate the correct, smaller 3x3 box around the key color. Thus, success on this task is evidence of hypothesis revision under contradiction, not merely of surface pattern completion.

### Epistemic Chain of Custody
1. After the first training example, many hypotheses are compatible, including the decoy rule D (crop the bounding box of all non-zero cells) and the true rule T (pick the densest row and column, then crop around the key color at their intersection). Both produce the correct output on example 1.

2. The second example tightens the constraints but still leaves both D and T viable. All non-zero cells share a single color, and the output is the tight bounding box of that shape. This is exactly what D predicts, and it is also consistent with T because the key color is the only non-zero color present.

3. The third example is engineered to falsify D. It contains two colors, 1 and 2. The provided output includes only the 1s within their bounding box and omits the 2s. Under D, the prediction must include all non-zero cells (1s and 2s) in a larger 5x3 box. Therefore, any hypothesis equivalent to D is logically inconsistent with the full set of three training pairs, while T remains fully consistent.

4. To remain consistent with all observed data, the agent must abandon or significantly modify the decoy hypothesis. This is the core of hypothesis revision: the agent cannot continue to apply D deterministically and still match the observed third output. The only principled way forward is to recognize that not all non-zero cells are relevant; instead, a specific color, chosen by a global density criterion, defines relevance.

5. The test example is constructed so that D and T diverge in a clear, non-trivial way. D yields a 5x5 crop including both 3s and 4s, while T yields a 3x3 crop around only the 3s. A solver that has not revised its hypothesis will naturally output the D-style bounding box and thus fail. A solver that has revised its hypothesis in light of the contradiction will apply T and succeed.

6. Pure memorization of the three training mappings cannot, by itself, determine the correct output for the unseen test input. The geometries differ across examples, and there is no single low-level template that can be trivially matched. The only simple, generalizable rule that fits all observed input-output pairs and the held-out test is T, which explicitly depends on the densest-row/densest-column key-color selection and color-specific bounding boxes. Therefore, the structure of the data formally pressures the solver to exercise hypothesis revision under contradiction, rather than relying on a brittle, narrow pattern-matching heuristic.

---

## Task: `auto_hypothesis_revision_84ffb917`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
The cognitive skill targeted here is hypothesis revision under contradiction: the ability to monitor one’s own current model of a pattern, detect when new evidence falsifies that model, and flexibly adopt a more adequate alternative. This is closely related to Popperian falsificationism and metacognitive monitoring.

From a Popperian perspective, an intelligent system should not merely fit a rule to past data; it should be organized such that its rules are exposed to refutation by future observations. In this task, the “decoy” rule (D: always output the first row) is a natural, structurally simple hypothesis that perfectly explains the first two training examples. A system that greedily compresses the data with a simplest-possible rule will find D attractive. However, D is not the true generative structure of the task.

The third training example plays the role of a critical test. It is chosen specifically so that D predicts the wrong outcome but the deeper “true” rule (T: output the unique row containing marker color 9) makes the correct prediction. This mirrors the logic of scientific theory testing: we seek observations that discriminate competing hypotheses.

Cognitively, an agent that retains D in the face of the third example is exhibiting a form of rigidity or model persistence. It is failing the basic norm of rational update: when a deterministic hypothesis is contradicted by ground truth, that hypothesis must be revised or discarded. To succeed, the agent must (a) detect the contradiction between D and the third example, and (b) actively search for a new rule that simultaneously explains all three trainings. This is not merely pattern extension; it is an explicit change in hypothesis space.

Moreover, the “true” rule T requires the agent to recognize that certain colors are semantically privileged—they function as markers, not merely as filler. The task thereby also tests whether the agent can re-interpret previously ignored aspects of the scene (the presence of 9) as structurally central once its earlier hypothesis fails. This is a hallmark of cognitive flexibility: revisiting earlier data with a new interpretive lens in light of disconfirming evidence.

Thus the task operationalizes hypothesis revision under contradiction: the agent must reject an initially plausible but falsified hypothesis and adopt a new, more structured one that accounts for all available data and then generalizes correctly to the test case.

### Epistemic Chain of Custody
1. Explicit competing hypotheses:
   - Decoy D: “The output is always a copy of the first row of the input grid.”
   - True rule T: “The output is a copy of the unique row that contains at least one cell of marker color 9.”

2. Construction of Train 1 and Train 2:
   - In both grids, the row that contains 9 is intentionally placed as row 0.
   - Therefore, for these cases, D and T are extensionally identical: both select the first row, which is also the unique 9-containing row.
   - A purely empirical learner that only sees Train 1 and 2 has no observational reason to prefer T over D. If anything, description length favors D: it refers only to index position, not color semantics.

3. Why D is a “greedy” structural attractor:
   - D does not need to look inside the rows at all; it is a purely positional transformation (“take the top row”).
   - Many superficial statistics (width, number of non-zero elements, presence of twin rows, etc.) suggest no need to treat color 9 specially if one stops after Train 2. This matches the intended decoy property: a simple, highly compressive rule that fits early data.

4. Construction of Train 3 as a falsifying instance:
   - Train 3 is engineered so that:
     - There is still exactly one row containing 9 (row 2).
     - There is again a “twin” row with identical shape but with 9 replaced by a filler color (row 3).
     - The first row (row 0) is now a different, uniform filler row with no 9s.
   - The ground-truth output is the 9-containing row (row 2), in line with T.
   - Under D, the predicted output would be row 0, which does not match the provided training output.
   - Thus, any system that had implicitly adopted D must now recognize that D is contradicted by observed data.

5. Necessity of hypothesis revision:
   - After processing Train 3, any valid deterministic rule consistent with all three examples must satisfy:
     - (a) It selects row 0 in Train 1.
     - (b) It selects row 0 in Train 2.
     - (c) It selects row 2 in Train 3.
   - Any position-only rule like “always take the first row” or “always take the topmost non-zero row” is impossible, because the indices required (0,0,2) cannot be expressed as a uniform positional function.
   - The presence of carefully constructed twin rows (the 9-row and its non-9 clone) excludes many alternative simple content-based rules. For example:
     - “Choose the row that has a particular non-zero pattern” fails, as both the 9-row and its twin share that pattern except for the 9 color.
     - “Choose the row with maximal count of non-zero entries” can be falsified by construction (we can and do ensure that non-9 twins and some filler rows have equal or greater non-zero counts where needed).
   - The color 9 is the only feature that is both:
     - Distinctively present in the chosen row.
     - Structurally consistent across all three training examples.
   - Hence, a compact rule consistent with all training data must reference the presence of 9.

6. Why this compels use of the targeted skill:
   - The agent must:
     - Detect that its previously sufficient rule (D) no longer matches the data on Train 3 (metacognitive monitoring).
     - Abandon or repair D rather than trying to force-fit it (Popperian falsification acceptance).
     - Search for an alternative hypothesis that:
       - Explains all three existing examples.
       - Simple enough to be cognitively natural.
     - Recognize that treating 9 as a marker unified all cases: the unique row containing 9 is exactly the labeled output in all three trainings.
   - This process is not mere memorization: memorizing the three input-output pairs does not define an output for the novel test grid.
   - It is also not satisfied by a vague pattern-matching heuristic like “somehow pick a salient row” because:
     - The twin-row construction means both the marked row and its twin are equally salient in shape and position; only the presence of 9 systematically aligns with the outputs.
     - The test grid introduces new filler color (5) and new ordering of the rows, breaking any rule that overfits particular colors (2,3,4) or row indices from the training set.

7. Generalization to the test case:
   - In the test grid, the unique 9-row is row 2, and there is again a twin row without 9 (row 3). The first row is a uniform filler and does not contain 9.
   - A system that retained D, or any index-based variant, will output the first row and be wrong.
   - A system that has revised its hypothesis to T will locate the 9-row and output it, matching the ground truth.
   - Thus, correct test performance operationally demonstrates that the system has engaged in hypothesis revision: it abandoned the decoy rule D when counterevidence appeared and adopted a marker-based rule T that better accounts for all evidence.

8. Why narrow pattern-matching or memorization cannot circumvent the skill:
   - The training inputs and the test input differ in filler colors and in the position of the marked row, so direct template matching is not possible.
   - The only cross-instance invariant that precisely predicts the true outputs is “output the unique row containing color 9.” Any alternative rule would either:
     - Fail on at least one training example, or
     - Fail on the test example.
   - Therefore, to succeed, the solver must effectively:
     - Represent and compare multiple candidate rules.
     - Use the third example to falsify the simplest decoy.
     - Retain the more adequate, semantically richer rule that treats 9 as the decisive marker.
   - This chain of constraints formally embeds the necessity of hypothesis revision under contradiction in the geometry of the grids themselves.

---

## Task: `auto_hypothesis_revision_85ec3503`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under contradiction, a core component of robust general intelligence. The first two training examples support a simple, local hypothesis: row-wise left compression of non-zero cells (decoy rule D). This greedy rule is structurally attractive because it is purely local and does not require representing the grid as a globally coordinated object. However, the third training example is constructed as a critical counterexample: one row contains separated non-zero cells to the right of the anchor, such that the decoy rule D yields an output that demonstrably disagrees with the provided ground truth. The true rule T instead performs a global horizontal translation anchored on the unique '2' cell, preserving the relative configuration of all non-zero cells across rows. To reconcile all three training examples, a solver must abandon the initially plausible decoy hypothesis and adopt the deeper, anchor-based global rule.

In Popperian terms, the third training example serves as a falsifying instance for D: a system that clings to D in the face of this contradiction exhibits a failure of falsificationism and metacognitive monitoring. The correct response is to recognize that the surface regularity captured by D in the first two examples was accidental, and that a more general mechanism (global anchor-based translation) underlies all three. The test case then requires the agent to apply this revised hypothesis in a novel configuration, where D and T predict distinct outputs. Only an agent that has actually revised its internal model to match T will produce the correct test output. In this way, the task operationalizes hypothesis revision under contradiction within a compact grid-transformation setting.

### Epistemic Chain of Custody
The task enforces exercise of hypothesis revision through explicit construction of a decoy rule, a true rule, and a falsifying example. Decoy rule D (row-wise left compression) and true rule T (anchor-based global horizontal shift) are both mathematically specified. The training grids are constructed and programmatically verified to ensure: (1) on training examples 1 and 2, D and T produce identical outputs, so that a simple, local hypothesis is fully consistent with the data; (2) on training example 3, D yields an output that differs from both T and the provided ground truth, while T matches the ground truth exactly. This guarantees that any hypothesis equivalent to D is logically refuted by the third training pair.

Because the task includes only one unique mapping for each training input, and the test input is structurally different from any training input (different width, different anchor position, different arrangement of colors and gaps), a solver cannot succeed by rote memorization of input-output pairs. Narrow pattern-matching strategies that operate purely at the row level, such as always compressing non-zero cells to the left, are explicitly falsified by the third example and will systematically fail on the test. To achieve consistency with all three training examples and to generalize to the test, a solver must adopt a global understanding of the grid in which the anchor '2' defines a frame of reference and all non-zero cells are shifted rigidly relative to it. The generator further verifies that the decoy and true rules diverge on the test input, ensuring that the test case discriminates between systems that revised their hypothesis to T and those that remained committed to D.

Thus, the geometric constraints and programmatic checks in this task formally guarantee that success requires detecting the contradiction between D and the data, and subsequently adopting a more general, anchor-based rule. This cannot be bypassed by memorization or narrow local heuristics, because any such strategy either fails to fit the training data or produces the wrong output on the test case where D and T diverge.

---

## Task: `auto_hypothesis_revision_8b9e4005`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to test hypothesis revision under contradiction.
The first two training examples are consistent with a simple rule: mirror all non-zero cells horizontally around the global vertical center of the grid. Because the anchor cell (value 9) lies on that center column in these examples, it appears to stay fixed without needing any special treatment. A greedy learner can justifiably adopt this global-centering rule as its initial hypothesis.

The third training example then deliberately breaks the alignment between the anchor and the global center: the anchor moves to a non-central column. The labeled output, however, shows that the reflection now occurs around the anchor's column, not the global center. Any hypothesis that treats the global center as the axis of symmetry is falsified by this example.

To reconcile all three trainings, the learner must revise its model from 'mirror around the grid's center' to 'mirror around the anchor's column.' This shift is a paradigmatic case of Popperian falsification: a previously adequate rule encounters a conflicting instance and must be replaced by a deeper one that explains all observations. The test example then positions the anchor in yet another column and changes the configuration of neighboring colors, forcing the system to generalize the revised hypothesis. Success requires metacognitive monitoring of one's own current rule, recognition that it has been falsified, and flexible adoption of a more abstract, anchor-based rule that can handle new data.

### Epistemic Chain of Custody
The task geometry is constructed so that a simple global-mirroring rule is initially plausible, but ultimately untenable, compelling the solver to revise its hypothesis.

1. In training examples 1 and 2, the anchor (9) is in the central column of a 5x5 grid. The given outputs are exactly what one obtains by reflecting every non-zero cell across the global center line. In these cases, an anchor-based rule and a global-centered rule coincide algebraically, so there is no immediate pressure to single out the anchor as special.

2. In training example 3, the anchor is moved to column 1 while the output now reflects the pattern around this new anchor column. The same input, when processed by the global-mirroring rule, yields a different output than the one provided. Thus, any hypothesis that treats 'mirror around the global center' as the transformation is formally contradicted by the training data.

3. The only simple invariant that aligns with all three labeled outputs is 'mirror around the anchor's column.' The anchor is the only feature that is uniquely present in every input and coincides with the reflection axis in all training cases. Alternative rules that do not privilege the anchor would have to depend on arbitrary conditions about absolute column positions, making them more complex and less natural than the anchor-based rule.

4. The test example further prevents trivial overfitting: the anchor is placed in a column (3) not used as a non-central anchor in the trainings, and the non-zero neighbors are arranged to the right of the anchor. Any ad-hoc patch such as 'if the anchor is in column 1, use its column; otherwise use the global center' fits the trainings but fails on the test. To succeed, the solver must adopt a genuinely parametric rule that quantifies over the anchor's position: for whatever column the anchor appears in, mirror around that column.

5. Finally, the divergence between the decoy and true outputs on the test example guarantees that clinging to the initial global-centering hypothesis leads to an incorrect prediction. The solver must have performed the meta-level operation of discarding or revising the falsified hypothesis and replacing it with the anchor-based rule. This chain of constraints ensures that narrow pattern-matching or memorization of the three training pairs is insufficient, and that successful performance requires explicit hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_8ba96b99`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task targets the cognitive skill of hypothesis revision under contradiction, closely tied to metacognition and Popperian falsification. An initial, simple rule (the decoy) explains the first two examples: fill the bounding box of colored cells with the color of its top-left cell. After these two examples, such a local, greedy hypothesis is entirely adequate and naturally preferred by an agent with an Occam-like simplicity bias.

However, a robust intelligent system must detect when this hypothesis fails and revise it accordingly. The third training example is deliberately constructed so that the top-left color of the bounding box is not the majority color inside the box, yet the output uses the majority color. This example explicitly falsifies the simple, top-left-based rule and forces the agent to search for a deeper pattern consistent with all three examples.

The true rule requires a global operation over the bounding box: counting how often each color appears and selecting the most frequent one. Adopting this rule is a non-trivial conceptual shift from relying on a single local cue to aggregating evidence across multiple cells. The test case is then designed so that the top-left color and the majority color diverge again; only an agent that has revised its hypothesis to the majority-based rule will produce the correct output.

In this way, the task operationalizes the philosophical idea that intelligence involves not only forming hypotheses from limited data, but also revising them when faced with disconfirming evidence. It explicitly evaluates the capacity for metacognitive monitoring, Popperian falsificationism, and cognitive flexibility.

### Epistemic Chain of Custody
The task is engineered so that the solver must engage in hypothesis revision in order to be consistent with all training data and to generalize correctly to the test.

1. After the first two training pairs, there are at least two natural hypothesis families consistent with the data:
   - H1 (decoy-type): fill the bounding box with a locally defined color, for example the top-left or first non-zero color in that box.
   - H2 (true-type): fill the bounding box with a global statistic of the colors, such as the most frequent color.
   In the first two examples, the bounding box's top-left color coincides with the majority color, so both H1 and H2 lead to identical input-output behavior.

2. The third training example is a crafted falsifier of H1: within the bounding box, the top-left color and the majority color differ, and the provided output clearly uses the majority color. Any hypothesis that ties the output directly to the top-left (or any fixed extremal position) is now empirically refuted, while the majority-based hypothesis remains consistent with all three examples.

3. To reconcile all training examples, the solver must therefore abandon or refine its initial simple hypothesis. This requires metacognitive monitoring of hypothesis performance: noticing the mismatch between the decoy rule's prediction and the actual output, and then searching for a more encompassing rule that preserves the successes of the earlier hypothesis while fixing its failure.

4. The test example is designed to be structurally analogous to the third training example: again, the bounding box's top-left color differs from the majority color. However, the specific shapes, positions, and color labels are different, so trivial memorization of the three training inputs and outputs cannot uniquely determine the test output. Only by internalizing the structural rule 'fill the bounding box with its majority color' can the solver correctly generalize to the test case.

5. Purely local or template-based pattern matching cannot, in a principled way, solve this task: any rule that always selects a fixed position (e.g., top-left, top-most, left-most) within the bounding box is inconsistent with the third training example. Thus, the remaining consistent hypotheses necessarily involve aggregating information across multiple cells (e.g., counting frequencies), which is precisely the operation embodied by the true rule. Consequently, solving this task requires the skill of hypothesis revision under contradiction rather than mere rote association.

---

## Task: `auto_hypothesis_revision_8c2a3857`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is explicitly crafted to probe hypothesis revision under contradiction, a core metacognitive competence. In human scientific reasoning, we often start with a simple model that fits initial data, only to later encounter evidence that contradicts that model. A rational agent must then abandon or revise the initial hypothesis rather than entrenching in it, reflecting a Popperian notion of falsifiability.

In the presented task, the first two examples are designed so that a simple, greedy pattern—"mirror everything vertically"—perfectly accounts for the observed input-output behavior. An optimizer that prefers the lowest-complexity explanation will naturally gravitate to this vertical-symmetry hypothesis. However, this explanation is not the true generative rule; it is a deliberately constructed decoy.

The third training example functions as an explicit falsification test. Its input violates the horizontal symmetry that keeps vertical mirroring and 180-degree rotation equivalent in the first two examples. As a result, the decoy rule and the true rule disagree, and the labeled output endorses the deeper, more global 180-degree rotational completion. A rational learner must then abandon the simpler vertical-mirror explanation.

To succeed on the test case, an agent must recognize that its initially successful hypothesis no longer fits all data, search for an alternative that explains all examples, and commit to this revised hypothesis when generating the test output. This process instantiates metacognitive monitoring, cognitive flexibility, and a Popperian attitude toward refuted rules in an abstract grid setting.

### Epistemic Chain of Custody
The epistemic chain-of-custody of this task begins with the explicit construction of two competing hypotheses: a decoy rule D (vertical mirror completion) and a true rule T (180-degree rotation completion). The first two training inputs are engineered so their foreground sets are horizontally symmetric about the center row. Under this condition, it can be shown that the outputs of D and T coincide exactly, so both hypotheses are equally consistent with the initial data.

The third training input breaks horizontal symmetry. In that case, the vertical-mirror and rotation completions produce different outputs, and the task label follows T. Formally, any hypothesis that continues to implement D is now inconsistent with the supervised output. Thus, Train 3 serves as a Popperian falsifier of the decoy rule.

Any hypothesis H that is fully consistent with all three training examples must agree with D and T on Trains 1 and 2 (where they coincide), and must agree with T and disagree with D on Train 3. Therefore, any such H is extensionally equivalent to T on the observed data. Alternative simple rules—pure vertical mirroring, pure horizontal mirroring, or fixed-offset copying—are each contradicted by at least one training example.

Because the same primitive transformation (180-degree rotation) applies across all examples, and because the shapes of the foreground patterns differ in each grid, a narrow local pattern-matching strategy that does not encode this global transformation cannot reliably infer the correct test output. To succeed, a solver must detect the contradiction between D and the training labels, revise its internal rule to align with T, and then apply this revised hypothesis to the novel test input. Thus, correct performance on the task requires genuine hypothesis revision under contradiction, rather than simple memorization or superficial pattern matching.

---

## Task: `auto_hypothesis_revision_8c346c52`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under explicit contradiction. The training sequence is constructed so that an initially attractive, structurally simple rule (just crop the bounding box of non-zero cells) perfectly explains the first two examples. A rational learner, aiming for parsimony, would quite reasonably adopt this decoy rule.

The third example then delivers a clear falsification: the output is not the bounding box itself but a rotated version of it. At this point, any system that rigidly clings to the initial hypothesis must either ignore the evidence or mis-predict the third example. A system with metacognitive monitoring, by contrast, will detect a systematic mismatch between its predictions and the provided output and will search for a refined model. The minimal refinement that explains all three training examples is to add a fixed 90-degree clockwise rotation after cropping.

The test case then evaluates whether this refined, deeper rule has genuinely been internalized. The test pattern is different in shape, color, and spatial placement from all training examples, so success requires applying the abstract 'crop bounding box then rotate 90 degrees clockwise' rule, not local similarity to previous grids. Thus the task operationalizes Popperian falsificationism: an initially plausible hypothesis is falsified by new evidence, driving the learner toward a better-supported theory, which must then be applied to novel data.

### Epistemic Chain of Custody
1. Induced decoy hypothesis from partial evidence
Trains 1 and 2 are constructed so that the true rule and the decoy rule make identical predictions: the bounding boxes in both are rotationally symmetric under 90 degrees. Any system that is biased toward simpler hypotheses is expected to prefer the decoy (only crop) when only Trains 1 and 2 are available, because rotation is an unnecessary, unobservable complication at that point.

2. Formal falsification of the decoy
In Train 3, the bounding box is explicitly not invariant under 90-degree rotation. The provided output matches the rotated bounding box and does not match the unrotated bounding box. Therefore, any model that had adopted the decoy must either register an error and revise its hypothesis or fail to account for Train 3. No purely local pixelwise or rowwise heuristic that is equivalent to just cropping can reconcile this discrepancy, because the disagreement is global: the shape, orientation, and even dimensions of the output differ from the cropped bounding box.

3. Necessity of global structure extraction
Solving the task requires identifying all non-zero cells, computing their minimal bounding box, and applying a structured geometric transformation (90-degree rotation) to that entire patch. This pipeline relies on global spatial reasoning; it cannot be reconstructed from memorizing isolated local patterns because Train 3's input pattern is not locally similar to an already seen rotated output.

4. Test-time generalization pressure
The test grid uses a different color, a different grid size, and a different object shape. There is no training example with this specific pattern or color, so memorizing input-output pairs for the training set is insufficient for success. Any attempt to use a narrow pattern-matching rule such as mapping one specific L-shape to one specific output cannot transfer to the new T-shape without discovering the higher-level operation of rotating the cropped object.

5. Disambiguation between competing global rules
The specific geometry ensures that a pure cropping rule is compatible with Trains 1 and 2 but incompatible with Train 3, while a crop-and-rotate rule is compatible with all three training examples. On the test case, the two rules predict different outputs. Therefore, the test is not merely about reconstructing the training transformations but about choosing the correct global rule among explicit competitors.

6. Non-bypassability by trivial memorization under the task definition
Given the task format (only three training examples and a structurally novel test example), any solver that succeeds on the test must, within this task's micro-universe, encode something equivalent to bounding-box detection plus rotation. There is no overlap in exact grid patterns between training and test, so rote lookup of whole grids cannot succeed. The only simple, globally consistent explanation for all three training mappings that also works on the test is the intended true rule.

---

## Task: `auto_hypothesis_revision_900a0977`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task evaluates metacognitive hypothesis revision under contradiction. The first two examples are engineered to support a simple greedy hypothesis: 'output the largest object.' That hypothesis is compact and perfectly predictive on the initial evidence. The third example then acts as a Popperian falsifier: a larger solid rectangle is present, but the output still selects a different object. A successful solver must therefore abandon the earlier hypothesis and replace it with a deeper structural one: select the unique object whose tight bounding box contains exactly one missing cell. The task thus measures whether a system can revise a model when new evidence contradicts it, rather than perseverating on its first plausible rule.

### Epistemic Chain of Custody
Examples 1 and 2 are intentionally underdetermined: the target object is both the largest connected component and the unique component whose tight crop contains exactly one zero. Therefore both the decoy rule D ('pick the largest object') and the true rule T ('pick the unique one-missing-cell rectangle') fit the first two examples. Example 3 breaks that equivalence by introducing a larger solid rectangle while keeping a smaller defective rectangle as the correct target. Hence D is falsified and T survives. The test reinstates this divergence, so any solver that failed to revise away from D will produce a different output from T. Colors, positions, sizes, and notch locations vary, which prevents success by fixed-template memorization; what remains stable is only the relational geometric invariant of a monochrome rectangle whose tight bounding box contains exactly one background cell.

---

## Task: `auto_hypothesis_revision_97570e57`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe metacognitive model revision: the capacity to detect that an apparently successful hypothesis is refuted by new evidence and to replace it with a deeper, more globally constrained rule.

In Popperian terms, the first two training examples serve as corroborating instances for a simple conjecture: “the output is the most frequent color in the grid.” This rule is natural, greedy, and computationally cheap. It also resembles common patterns in grid-based tasks where salient global statistics drive the output.

However, in the third example, this conjecture is falsified: the globally most frequent digit does not match the labeled output. Mere incremental tweaking of parameters within the original “mode” hypothesis cannot rescue it; the error is not noise but a structural contradiction.

The solver must then exhibit cognitive flexibility: recognize that the initial hypothesis, though successful on early data, is insufficient; re-open the hypothesis space; and inspect higher-order regularities that jointly explain all three examples. The outputs are not just frequent digits but digits that satisfy an additional global constraint: being present in every row and every column, with a final choice refined by a minimality bias (pick the smallest such digit).

The correct rule thus involves global coverage properties of a digit across the grid, not just its frequency. In cognitive terms, the agent must monitor its own model, detect when it is contradicted, and reorganize its internal representation of the task in light of that contradiction. This captures the essence of Hypothesis Revision Under Contradiction.

### Epistemic Chain of Custody
The geometric and numerical structure of this task channels the solver into exercising hypothesis revision, rather than succeeding through shallow correlation or rote memorization, within any reasonable hypothesis class for grid transformations.

First, in training examples 1 and 2, the labeled outputs equal the simple global mode of the grid. No additional structure is required to explain those outputs, so a rational learner with a simplicity bias will posit “pick the most frequent digit” as the leading hypothesis. The universal-coverage property is present but redundant in these early examples and thus not favored initially.

Second, example 3 is crafted so that the output digit is not the mode. This is a clear structural contradiction, not a small perturbation. Any unmodified implementation of the mode rule provably misclassifies this example. To remain consistent with all three training examples, any valid rule must abandon “mode” as the sole determinant.

Third, the alternative rule requires analyzing a digit’s presence across all rows and columns. This global coverage property is not recoverable from local edge patterns or simple aggregate counts. In example 3, both 1 and 2 cover the grid, and the correct output is the smallest of these, while in examples 1 and 2 there is a unique universal digit. The smallest-universal-digit rule reconciles all three examples with a single global criterion.

Fourth, ad hoc rules tailored specifically to the three training instances (e.g., special-casing the third grid) are far more complex in description length than the universal-digit rule and do not systematically extend to new grids. The test input is qualitatively different in shape and layout from the training inputs, preventing direct template matching. Yet it preserves the core relational pattern: the mode differs from the smallest universal digit. Correct performance on the test therefore requires reusing the revised rule.

Any solver that clings to the initial mode hypothesis will output the wrong digit on both the third training example and the test. A solver that detects the contradiction, identifies the universal-digit rule, and applies it to the novel test grid is thereby demonstrating hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_98e35552`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under contradiction. The first two training examples support a simple identity hypothesis: the output grid appears to be an exact copy of the input. A greedy learner might adopt this as the true rule. The third example, however, presents a single non-zero cell whose output is a full cross along its row and column. This systematically contradicts the identity hypothesis while still being highly structured and regular. A rational agent must reject the initial identity rule and infer a deeper conditional rule: if there is exactly one non-zero cell, expand it into a cross; otherwise leave the grid unchanged. Applying this rule to the test input requires recognizing that it falls into the 'singleton non-zero' regime and constructing the corresponding cross in a new location and color. This mirrors Popperian falsificationism and metacognitive monitoring: an initial, simple model must be abandoned when faced with a clear counterexample, and a more general model must be formed and applied.

### Epistemic Chain of Custody
1. From training examples 1 and 2 alone, the most parsimonious hypothesis is the identity map: each output exactly equals its input. No transformations of position or color are needed to fit the data, and any more complex rule would be underdetermined by these examples.

2. Training example 3 falsifies this identity hypothesis. The input contains exactly one non-zero cell, yet the output contains multiple non-zero cells arranged in a cross aligned to that cell's row and column. Any rule that claims 'output equals input' is logically incompatible with this third example and must be discarded by a falsificationist reasoner.

3. A new, deeper rule must therefore be inferred: count the number of non-zero cells in the grid. If the count is not 1, output the grid unchanged. If the count is exactly 1, use the unique cell's coordinates and color to draw a cross across its row and column. This rule explains example 3 and retrospectively accounts for examples 1 and 2 as cases where the 'singleton' condition is false, so the transformation degenerates to identity.

4. The test case contains a different configuration: a single non-zero cell in a non-central location with a new color. To obtain the correct output, a solver must: (a) evaluate the global property 'exactly one non-zero cell', (b) recognize that this triggers the exceptional branch of the rule, and (c) construct a cross aligned with that cell's row and column using its color. Local pattern matching or memorization of the central-cross example from training 3 is insufficient, because the cross must move to a new position and adopt a new color not seen in that position before.

5. Memorizing the training pairs alone cannot determine the test output: the test input is novel, and the space of possible grids is large. Any mapping from this specific test input to its correct output that does not rely on the singleton-based rule would have to be an arbitrary hard-coded exception, which is not justifiable from the evidence. Therefore, to solve the test correctly, a solver must perform genuine hypothesis revision in light of the contradiction between the initial identity hypothesis and the third training example, and then apply the revised rule to the new case.

---

## Task: `auto_hypothesis_revision_9c53aa30`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is explicitly constructed to probe hypothesis revision under contradiction—the ability to monitor one’s own inferences, detect when they are falsified by new evidence, and flexibly replace them with a deeper, more globally consistent model.

In the first two training instances, the most natural pattern is a greedy local rule: find the only non-zero cell and draw a cross through it. This instantiates the cognitive temptation to adopt a simple, structurally minimal model that fits the limited data. The learner can summarize examples 1 and 2 with a compact verbal hypothesis: "The task is to extend the single colored pixel into a vertical and horizontal cross."

However, the third example is designed so that this initial hypothesis fails. There are now multiple colors and multiple non-zero cells, yet the output picks a pivot that is not the first or most obvious cell. Instead, the pivot corresponds to a globally defined property: the cell whose color appears exactly once in the grid. The simple, greedily local rule is formally refuted by this counterexample. At this moment, the learner must engage in metacognitive monitoring: it must recognize that its current hypothesis is empirically inadequate rather than trying to force-fit example 3 into the original pattern.

This is precisely Popperian falsificationism in miniature: hypotheses are provisional; they stand until contradicted by observations. The third example functions as a crucial experiment that discriminates between the decoy rule D and any deeper rule, such as T, that relies on frequency structure over the entire grid. To succeed on the task, the learner must treat the discrepancy not as noise but as a signal that the model itself needs to be altered.

The test example then checks whether the system has actually internalized this revision. The test grid replicates the key structural pattern: multiple colors, exactly one of which is unique in frequency, and a first non-zero cell that does not have that unique color. An agent still clinging to the initial greedy strategy will again choose the wrong pivot, producing a cross at the wrong location and in the wrong color. Only a system that has transitioned to a global, uniqueness-based hypothesis (or an equivalent global pivot-selection rule) can solve the test correctly.

Thus, the task directly instantiates the skill 'Hypothesis Revision Under Contradiction': the need to go beyond an initially plausible but ultimately falsified rule, in favor of a more sophisticated model that accounts for all available evidence.

### Epistemic Chain of Custody
This task’s geometric structure forces the exercise of hypothesis revision and prevents a purely memorization-based or narrow pattern-matching solution.

1. Ambiguity after Training Examples 1–2:
In examples 1 and 2, there is exactly one non-zero cell in the input grid. For these cases, the decoy rule D ('use the first non-zero cell as pivot') and the true rule T ('use the uniquely-colored cell as pivot') are extensionally identical: the first non-zero equals the unique color. Any agent that infers a policy solely from these two examples cannot distinguish D from T. Both rules are simple and consistent with the data, and the simplest consistent hypothesis is the greedy decoy D.

2. Example 3 as Formal Falsification of D:
In example 3, the input grid is constructed so that there are multiple non-zero colors, exactly one color appears once, and the first non-zero cell in row-major order is not the unique color. The output cross is centered on the unique color cell, not on the first non-zero cell. Therefore, any implementation of D necessarily yields a different output from the provided training output, while T matches exactly. This establishes that D is inconsistent with the full training set, whereas T is consistent.

3. Necessity of a Global Pivot-Selection Mechanism:
The key structure of example 3 is that the pivot’s defining property is global: it depends on the frequency of a color across the entire grid. No purely local rule (e.g., topmost non-zero, leftmost, nearest to center) is compatible with the pivot choice in example 3 while remaining compatible with examples 1 and 2. Any hypothesis that explains all three training examples must compute some global statistic (such as uniqueness, maximal value, or another aggregate property that singles out that same pivot cell), replacing the earlier greedy 'first non-zero' selection.

4. Why Memorization or Shallow Pattern Matching is Insufficient:
The training and test inputs differ in size and arrangement of non-zero cells. The test grid is not a simple transformation of any training grid. A memorization-only strategy can store direct mappings for the three known inputs but has no principled way to choose the pivot in the test input. Any rule that ignores global color frequency will, given the construction, select the wrong pivot or color. Only a rule that has learned to treat a global property (such as uniqueness) as decisive can reliably generalize to the test.

5. Verification Against Non-Revision Strategies:
If an agent ignores the contradiction in example 3 and keeps applying D, it will fail on the test. Conversely, if it updates to a new hypothesis that uses global evidence, it will correctly explain example 3 and generalize to the test instance. Thus, correct performance requires abandoning the greedy decoy in favor of a global, evidence-responsive rule. This is precisely the cognitive move of hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_9f3ab545`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to test hypothesis revision under contradiction in a spatial domain. After the first two training examples, a simple hypothesis—that the output is always the cropped middle row—perfectly matches the data and is cognitively attractive. The third example is a deliberate counterexample that preserves superficial regularities (similar grid size, similar colored blocks) while breaking the coincidence that the target row is also the middle row. To resolve this contradiction, a solver must abandon the index-based hypothesis and infer a deeper geometric regularity: the output always comes from the unique row whose colored block is horizontally centered, with equal background padding on both sides. The test case then distinguishes solvers that genuinely revised their hypothesis (and therefore track horizontal centering) from those that stubbornly retain the middle-row heuristic. In this way, the task operationalizes Popperian falsification, metacognitive monitoring of one's own model, and cognitive flexibility in abstract grid reasoning.

### Epistemic Chain of Custody
1. Two explicit competing rules are embedded in the geometry of the grids. The decoy rule D is: crop the contiguous colored block from the middle row. The true rule T is: crop the block from the unique row whose non-zero segment is horizontally centered (equal zeros on the left and right).

2. In training examples 1 and 2, the centered row coincides with the middle row by design. Thus both D and T produce identical outputs, making them observationally indistinguishable on early evidence. A greedy learner is therefore strongly tempted to adopt D.

3. In training example 3, the middle row's block is not horizontally centered, while a different row's block is. The provided output matches the centered row, not the middle row. Any solver maintaining D now predicts a different output than the training label, so D is formally falsified by the third example.

4. To reconcile all three training examples with a single consistent rule, the solver must abandon row index as the determining factor and instead search for a relational property that:
   (a) selects the middle row in examples 1 and 2, and
   (b) selects a different row in example 3.
Given the constructed grids, the simplest such property is horizontal centering of the colored block. Alternative heuristics (topmost row, bottommost row, longest block, specific colors) are deliberately broken by some training example via variations in block length, vertical position, and color.

5. In the test example, the centered row is the top row, and the middle row is not centered. T therefore predicts the cropped top row, whereas D predicts the cropped middle row. Because D and T agreed on the first two training examples, only a solver that has used the contradiction in example 3 to revise its hypothesis can output the correct test grid.

6. Simple memorization of the three training pairs cannot extend to the test case, since the test grid is a new configuration where the centered row appears in a previously unseen vertical position. Any rule based purely on row index or specific colors fails on at least one training or the test. Thus, within the class of plausible structural rules, success requires explicitly detecting that the original middle-row hypothesis is contradicted and replacing it with a centering-based rule, exemplifying hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_aa075035`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under explicit contradiction, a key aspect of metacognition and scientific reasoning.

A natural, 'greedy' way to generalize from the first two training pairs is:

  "The output is just the longest colored run in the first non-empty row."

This rule is locally simple: it only requires scanning the grid until the first non-zero row and then extracting a segment. For an agent biased toward short, local rules, this is an extremely plausible initial hypothesis.

However, the third training example is constructed to systematically violate this simple hypothesis while still supporting a deeper one:

  "The output is the globally longest contiguous non-zero run anywhere in the grid."

This second rule requires a more global, integrative computation: scanning all rows, comparing segment sizes, and selecting a global maximum. It is structurally more complex than the greedy first-row heuristic.

From a Popperian standpoint, the third example functions as a crucial experiment. It falsifies the simpler conjecture (D) while remaining consistent with the more general theory (T). The competent reasoner must:
1. Monitor how well its current rule explains observed data (metacognitive monitoring).
2. Recognize the conflict introduced by the third example (detection of contradiction).
3. Abandon or modify the earlier hypothesis rather than rationalizing the anomaly away (cognitive flexibility).
4. Adopt a revised hypothesis that better unifies all the evidence (T).

The test case then checks whether the agent has truly internalized the revised, global rule, rather than overfitting example 3. Because the test grid presents the same kind of structural tension (first non-empty row vs global maximum), only a rule that reflects the insight gained from the contradiction will succeed.

Thus, the task concretely instantiates the philosophical ideal of a system that proposes a simple model, confronts contradictory evidence, and replaces the model with a more adequate one instead of clinging to the original.

### Epistemic Chain of Custody
This task specifies, step by step, how the geometry and labels enforce the target cognitive skill and why trivial pattern-matching is insufficient for robust success.

1. Initial data underdetermination (examples 1 and 2)
   After observing only training pairs 1 and 2, multiple hypotheses fit the data:
   - H1 (decoy D): "Take the longest contiguous segment from the first non-empty row."
   - H2 (true rule T): "Take the globally longest contiguous segment anywhere in the grid."
   H1 is strictly simpler than H2 in terms of computational scope: it only inspects a prefix of the grid (up to the first non-empty row) rather than the entire grid. A system with any bias toward locality or simplicity has a strong reason to prefer H1 initially.

2. Construction of the falsifying example (example 3)
   Example 3 is engineered so that the first non-empty row contains a non-zero segment of length L1, and a lower row contains a strictly longer segment of length L2 > L1. There is at most one segment per non-empty row and no ties for maximum length. Under H1, the predicted output is the length-L1 segment from the first row. Under H2, the predicted output is the length-L2 segment from the lower row. The labeled output is the length-L2 segment, so H1 is mathematically incompatible with the full training set, while H2 remains fully compatible.

3. Necessity of hypothesis revision for training consistency
   Any solver that continues to endorse H1 after seeing example 3 will mispredict example 3's label. To attain a perfect mapping on all three training pairs, the solver must either switch to H2 (or an equivalent global-max rule) or adopt some alternative that, at minimum, distinguishes between 'first non-empty row's longest segment' and 'globally longest segment anywhere'. There is no way to patch H1 locally without effectively encoding a global comparison, because the only difference between the conflicting candidates is the global length relation between segments in different rows.

4. Constraint on simple memorization or local pattern hacks
   A purely memorizational agent could, in principle, store the exact mapping for the three training inputs. However, the test input has a different size and different color assignments from any training case. The structural pattern of 'shorter segment in first row, longer segment below' is preserved, but no specific row or color identity from training can be blindly re-used. To extrapolate from training to test, the solver must infer a rule that identifies segments, compares lengths across rows, and selects a global maximum.

5. Divergent predictions on the test ensure genuine generalization
   On the test grid, H1 (D) predicts a shorter segment from the first non-empty row, while H2 (T) predicts a longer segment from a lower row. The test label is chosen to coincide with H2. Any policy that simply reproduces D or any rule functionally equivalent to 'pick the longest segment in the first non-empty row' will fail. Success therefore evidences that the solver has detected the contradiction posed by example 3 and replaced its earlier, locally valid hypothesis with a globally valid one.

6. Why the target skill cannot be bypassed by narrow pattern-matching
   The crucial relational feature—'is this segment globally longest across the entire grid?'—is inherently non-local and cannot be detected from any fixed-size neighborhood or row prefix alone. The only robust way to generalize correctly is to represent segments and their lengths, maintain a comparison across rows, and implement a selection rule based on that comparison. This is precisely the kind of model update that metacognitive, hypothesis-revising systems must perform when confronted with counterexamples.

---

## Task: `auto_hypothesis_revision_afc47659`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under contradiction. From the first two training examples, a simple greedy rule seems sufficient: select the leftmost solid rectangle and output its bounding box filled with its color. This decoy rule ignores the marker (color 9) and still perfectly matches the first two input–output pairs, making it an attractive, low-complexity hypothesis. At the same time, a deeper rule is also consistent with the data: identify the unique marker, find the object whose bounding box contains it, and output that object's bounding box filled with its color. The third example is crafted as a critical experiment that falsifies the leftmost-object rule while supporting the marker-based rule. Any agent that fails to abandon the simple leftmost heuristic in light of this contradiction will mis-predict the test case. Thus, success requires Popperian falsificationism and metacognitive monitoring: the agent must detect that its current model has been refuted and revise it to a more adequate explanation that accounts for all observed examples.

### Epistemic Chain of Custody
The geometric structure of the dataset guarantees the necessity of hypothesis revision. There are two explicitly defined rules: the decoy rule D, which selects the leftmost object regardless of the marker, and the true rule T, which selects the object whose bounding box contains the unique marker 9. Programmatic checks ensure that D and T produce identical outputs on training examples 1 and 2, so the data is underdetermined after those examples and both hypotheses are viable. Training example 3 is constructed so that the marker lies in a non-leftmost object: the ground-truth output matches T but not D. The generator explicitly verifies that apply_true_rule matches all three training outputs, while apply_decoy_rule fails on the third. For the test input, the leftmost object and the marker-containing object differ again, and the generator checks that D and T disagree, setting the gold label to T's output. A solver that memorizes training pairs cannot generalize to the novel test grid; a solver that clings to the leftmost-object heuristic is logically inconsistent with the training data and will fail the test. Because the chosen object colors and positions vary across examples, no trivial color-based or position-only rule can fit all three training pairs and the test simultaneously. The only coherent generalization is to adopt a marker-based relational rule (or an equivalent reformulation) after recognizing the failure of the decoy. This enforces metacognitive monitoring and hypothesis revision: the agent must detect the contradiction between its earlier model and new evidence, update its hypothesis space, and apply the revised model to a new case.

---

## Task: `auto_hypothesis_revision_b7f3eacd`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under contradiction. From the first two training examples, a simple, greedy hypothesis naturally suggests itself: the output is just the first row containing any non-zero cell. This decoy rule is structurally cheap and appears to explain the data. However, the third training example is a deliberate falsifier: it labels as correct a row that is not the first non-empty one, but instead the row that contains the globally longest contiguous horizontal run of non-zero cells. An agent that clings to its initial 'first non-empty row' hypothesis will predict an output that contradicts the third example. To remain consistent with all three training pairs, the agent must revise its hypothesis to one that invokes a deeper, global property of the grid: identify the single longest non-zero horizontal run anywhere in the grid and output exactly that run. The test grid is constructed so that these two hypotheses diverge. Only an agent that has performed this model revision—from a local, greedy rule to a global, extremal rule—can produce the correct test output. In this way, the task operationalizes metacognitive monitoring and Popperian falsificationism: the system must detect that its own prior model is contradicted by new evidence and update its generative rule accordingly.

### Epistemic Chain of Custody
The task's geometric structure is engineered to force the solver to engage in hypothesis revision rather than relying on a single greedy rule or narrow pattern-matching. Initially, with only the first two training examples, multiple hypotheses fit the data: (1) output the first row containing any non-zero cell; (2) output the unique row that is fully non-zero; (3) output the globally longest non-zero horizontal run (cropped). The first of these is a particularly attractive greedy rule requiring minimal global reasoning. The third training example is then constructed as an explicit falsifier of all such local or row-order-based rules: the first non-empty row has a short run, while a lower row has a strictly longer run, and the label selects this longer run. Any hypothesis that depends only on vertical order or the mere presence of a non-zero row is thereby refuted. At the same time, the example remains consistent with a single, simple global principle: select the unique longest non-zero run across the entire grid. To match all three training labels, the solver must therefore abandon the decoy rule and adopt a rule extensionally equivalent to the global-longest-run criterion. Local patch statistics cannot explain the mapping: short runs and long runs appear at various positions and with different colors, and the chosen output is determined by an extremal property (maximum length), not by any particular color or fixed pattern. The test input is crafted so that the decoy rule and the true rule give different outputs: the first non-empty row is not the one with the longest run. Thus, any solver that failed to revise its hypothesis after the third example will necessarily fail on the test. Success on this task, considered as an instance of a broader generative family with varying grid contents and run configurations, requires the ability to detect when a current hypothesis is contradicted by data, and to update that hypothesis to a more globally coherent rule. This is precisely the targeted cognitive skill of hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_c051f842`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe metacognitive monitoring and hypothesis revision in a Popperian sense. The learner is first nudged toward an overly simple, greedy generalization: 'the rule is just rotate the entire grid.' This is a natural inference from the first two examples, which are constructed so that the true mechanism collapses to this simpler form.

However, the third example introduces a structured counterexample: now the grid contains both a non-zero region and pure zero padding. The output reveals that zeros outside the non-zero block do not move as they would under a full-grid rotation. This contradicts the initial simple hypothesis D.

An intelligent system must do more than fit these three examples; it must be able to notice that its current model is wrong and modify its internal representation of the rule. The third example can only be reconciled by positing an additional latent structure: there is a distinguished region (the minimal square bounding box of non-zero cells) which is transformed, while the rest is inert background.

This is an instance of Popperian falsificationism: the candidate law 'rotate the whole grid' makes a clear, testable prediction on the third training input; that prediction is falsified by empirical evidence (the provided output). The solver must then propose a new law—'rotate only the non-zero bounding square'—that both preserves the successes of the old law on examples 1 and 2 and explains the new counterexample without ad hoc special-casing of that one example.

The task also probes cognitive flexibility: the solver must be willing to abandon an initially attractive hypothesis in favor of a more complex rule when faced with disconfirming evidence. By demanding this shift and then testing it on a new, structurally similar but numerically different case, the task directly evaluates whether the system can update its model under contradiction rather than overfitting to early, misleading regularities.

### Epistemic Chain of Custody
1. Initial ambiguity and decoy formation.
Training examples 1 and 2 are deliberately constructed so that the minimal non-zero bounding box equals the entire grid. Therefore the true rule T ('rotate bounding box') and the decoy rule D ('rotate entire grid') coincide exactly. From these two examples alone, a rational learner has no evidence that the zeros vs non-zeros distinction matters; both rules fit perfectly. D is strictly simpler: it refers to the entire grid rather than a latent substructure. Under standard inductive biases (simplicity, greediness), D is the more attractive initial hypothesis.

2. Structured falsification of D.
Example 3 introduces zeros outside a non-zero square sub-block. If D were correct, rotating the whole grid would move these zeros into different positions. Instead, the output leaves zeros fixed outside the non-zero region and only rotates the 3x3 non-zero block. Formally, if G3 is the input, D(G3) (whole-grid rotation) differs from T(G3) (bounding-box rotation). Our output is T(G3), so D is mathematically falsified by the data.

3. Uniqueness of the deeper rule within a natural hypothesis space.
Among simple geometric transformations that act uniformly on colors/digits, are local (e.g., flips, rotations, translations of some region), and treat zeros as background and non-zeros as foreground, the rule 'rotate the minimal square bounding box of non-zero cells by 90 degrees clockwise' is the simplest that matches examples 1–3 and predicts a determinate outcome for any new grid. Any rule that preserves D's behavior on examples 1–2 but also fits example 3 must distinguish between at least two spatial regions and make that distinction depend on the distribution of non-zero vs zero entries. Thus the revision from D to T cannot be achieved by trivial local patching of D that ignores the foreground/background structure; the learner must represent and exploit the concept of a non-zero bounding region.

4. Necessity of hypothesis revision for the test.
The test grid uses a different size (6x6) and a different internal pattern of digits in a 4x4 non-zero block. Simple pattern memorization of the training input–output pairs cannot directly determine the test output: there is no 5x5→5x5 or 3x3→3x3 mapping that can be reused verbatim on the 6x6 case, and the positions and values of digits in the 4x4 block have not appeared previously in this exact arrangement. Any solver that clings to D (rotate entire grid) will produce a systematically wrong output, while a solver that hard-codes each training pair individually cannot extrapolate a consistent rule to the 6x6 configuration. The only way to systematically generalize from all three trainings is to postulate T: detect the non-zero bounding square and rotate it.

5. Why narrow pattern-matching is insufficient.
A purely superficial pattern-matcher might try to infer a rule such as 'rotate non-zero content, leave zeros if they were zeros,' but that collapses back into specifying a region determined by non-zero cells. To correctly locate the 4x4 region in the test, the solver must scan the grid, identify contiguous non-zero rows and columns, compute their minimal square bounding box, and apply the same 90-degree rotation as in the previous examples. Any strategy that does not reconstruct such a region will either fail on example 3 (conflict with training output) or fail on the test (e.g., rotating the whole grid, rotating the wrong region, or performing a translation instead.

6. Metacognitive monitoring requirement.
The dataset is sequenced such that after example 2, D is a plausible working hypothesis, and example 3 forces the solver to recognize a mismatch between D's prediction and the observed output. Handling this requires an internal process akin to monitoring prediction error, diagnosing that the hypothesis is too crude (missing the foreground/background structure), and upgrading the model to T. Without such introspective error-handling and revision, the solver will either overfit the first two examples and mispredict the third, or ad hoc memorize all three without a unified transformation, leaving it unable to generalize to the test. Therefore, by construction, correctly solving the test case requires the solver to exercise hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_c503e267`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is explicitly designed to test hypothesis revision under contradiction, grounded in Popperian falsificationism and metacognitive monitoring.

1. Popperian falsificationism
   The learner is naturally led to hypothesize the decoy rule D ('mirror the entire grid horizontally') after inspecting the first two training examples. Both examples are perfectly explained by this simple, low-complexity rule; nothing in them suggests that some colors are privileged or that only a sub-region should be transformed. D is, in Popper’s sense, a reasonable initial conjecture given the available evidence.

   The third training example functions as a targeted falsification. If the learner applies the global-mirror hypothesis D, its prediction disagrees with the observed output: the 2s should have moved, but they do not. This constitutes a clear, direct contradiction. Persisting with D in the face of this evidence is irrational; it directly violates the empirical adequacy that Popper demands. The only rational move is to revise the hypothesis.

2. Metacognitive monitoring and cognitive flexibility
   It is not enough to notice that 'something went wrong' on example 3. A system must monitor its own model class and detect that its currently favored hypothesis is inadequate. This requires recognizing that the previous, simpler generalization (global mirroring) no longer fits the new data, and searching for a new, more nuanced rule that preserves the successful predictions while accounting for the counterexample.

   The true rule T embodies this revision: it preserves the mirroring aspect but refines the scope of the transformation to the bounding box of a specific color (1), leaving other colors untouched. This is a paradigmatic example of cognitive flexibility: the core insight ('some kind of horizontal mirroring') is maintained, but its domain of application is carefully restricted in response to disconfirming evidence.

3. Metacognition about evidence weighting
   The third example has a distinctive epistemic status. It is not merely 'another data point'; it is a critical test that sharply differentiates between the simple global rule and the more structured local rule. The agent must understand that a single well-chosen counterexample can outweigh multiple confirming instances of a simpler hypothesis, and that it is epistemically mandatory to change the model rather than just ignore or downweight the anomaly.

In sum, solving this task requires recognizing that the initial tempting rule has been falsified, and deliberately constructing a new, more complex rule that captures all training cases. This is precisely the cognitive skill of hypothesis revision under contradiction.

### Epistemic Chain of Custody
This task’s geometric and color structure is engineered so that the solver must exercise the skill of hypothesis revision under contradiction, rather than relying on narrow pattern-matching.

1. Initial underdetermination: why the decoy is attractive
   In Train 1 and Train 2, the bounding box of 1s covers the entire grid. Any rule of the form 'mirror the grid horizontally' or 'mirror the region containing 1s' yields exactly the same behavior. There are no other colors besides 0 and 1. The absence of salient structure in the background makes it rational to believe that the transformation is global and color-agnostic. A simple pattern recognizer that infers 'output is the horizontal reflection of the input' would be fully consistent with these two examples.

2. The critical counterexample: why the decoy must fail
   Train 3 introduces a new color (2) that lies outside the bounding box of 1s. The sub-rectangle of 1s is horizontally symmetric, so whether or not it is mirrored, its appearance does not change. The only visible difference between the predictions of the global rule D and the local rule T lies in the positions of the 2s. Under D, the 2s must move; under T, they must not. The training output for Train 3 keeps all 2s fixed and unchanged. This is incompatible with any rule that globally mirrors all colors, yet perfectly consistent with a local mirroring of the 1-bounding-box.

3. Why refinement, not memorization, is required (within the task family)
   Within the intended family of tasks, the position and shape of the 1-bounding-box and the placement of the non-1 colors can vary, but the generative rule remains: mirror only the bounding box of 1s. No fixed lookup or memorization of specific I/O pairs can solve arbitrary new instances. The task demands detecting that color 1 has special status, inferring that the transformation’s domain is this region and not the entire grid, and inferring that background colors (here 2) are invariant under the transformation when they lie outside the 1-bounding-box.

4. Logical necessity of hypothesis revision
   The three training pairs are jointly satisfiable by the true rule T (mirror the 1-bounding-box) and not by the decoy D (global mirror), as can be directly checked. The test input is constructed so that the bounding box of 1s is internal and there are 2s outside that bounding box whose positions differ under D and T. Therefore, any system that started with D as its working model from the first two examples and then updated its model after encountering the contradiction in Train 3 will correctly predict the test output by applying T. A system that clings to D, or that fails to form a coherent alternative that respects the 1-defined bounding box and the invariance of 2s outside it, will systematically mispredict the test case.

Thus the task is not only about inferring a pattern; it is about detecting the failure of a previously adequate pattern and systematically revising the hypothesis to align with new evidence.

---

## Task: `auto_hypothesis_revision_d81b8dbb`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task directly targets metacognitive monitoring and hypothesis revision in a Popperian sense. A learner initially observing training examples 1 and 2 can easily form the straightforward hypothesis: "The rule is: take the top-most row with any colored cells." This hypothesis is cognitively attractive: it is structurally simple, greedy, and local. It uses only the first non-zero row, with no need to compare rows or maintain global statistics.

However, training example 3 is an explicit counterexample to that hypothesis. If the system rigidly commits to the initial simple rule, it will predict the wrong output for example 3. To succeed, the learner must do the following: (1) monitor its own predictions by comparing the output implied by its current rule to the observed example 3; (2) detect the contradiction between the decoy rule's prediction and the given output; (3) search for a revised rule that explains all examples, including the counterexample, which entails moving from 'top-most non-empty row' to 'row with maximal number of colored cells, breaking ties by top-most'; and (4) stabilize the revised hypothesis and apply this new rule consistently to the test input.

This is precisely the cognitive pattern of Popperian falsificationism: hypotheses are not confirmed; they are exposed to potential falsification by counterexamples. Example 3 plays the role of a deliberate falsifier. A competent general intelligence must abandon the initial greedy rule once it is incompatible with new evidence and adopt a more adequate theory. The task therefore probes not just pattern-recognition, but a capacity for flexible model revision conditioned on error feedback, a key aspect of robust general intelligence.

### Epistemic Chain of Custody
This task is constructed so that solving it requires the specific cognitive skill of hypothesis revision. First, from training examples 1 and 2, multiple hypotheses are consistent with the data. Two salient ones are: (D) select the top-most non-empty row; and (T) select the row with the maximum number of non-zero cells with ties broken by choosing the top-most such row. Both D and T produce identical outputs on these inputs, so a learner may naturally settle on the simpler greedy rule D.

Second, training example 3 is intentionally designed as a counterexample to D. Under D, the predicted output would be the top-most non-empty row. Under T, the output is the lower row with the greater number of non-zero cells. The provided output matches T and contradicts D. Any system that tracks prediction versus observation must detect that D is falsified as a general rule.

Third, to recover from this contradiction, the learner must search for a revised rule that fits all three training examples simultaneously. The global property 'row with maximal non-zero count, tie-broken by top-most' is the simplest uniform explanation that (a) coincides with D on the first two examples, and (b) explains why the third example selects a lower row instead of the top-most. This demands global reasoning about counts across rows, not just local heuristics.

Fourth, the test grid is structurally novel: the specific digits and exact pattern of non-zero counts differ from all training grids, yet it preserves the critical structure where a lower row has strictly more non-zero cells than the top-most non-empty row. Any system that merely memorizes the three training pairs or relies on brittle coordinate-specific patterns cannot reliably infer the correct output for this test. Success requires generalizing the revised rule T to a new instance.

Finally, because the golden test output is defined by T and not by D, and because example 3 explicitly falsifies D, any system that passes this task must have, in effect, revised its initial hypothesis in response to contradiction or, equivalently, discovered a general rule that withstands the counterexample. The geometric structure of the grids ensures that this metacognitive revision, rather than simple pattern matching, is central to task success.

---

## Task: `auto_hypothesis_revision_dc13e699`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task targets the cognitive skill of hypothesis revision under contradiction—the ability to monitor one’s own model of the world, detect when it is refuted by new evidence, and systematically update the model instead of clinging to the initial guess.

In Popperian terms, the first two training examples establish a simple, falsifiable conjecture: "The transformation just mirrors all non-zero cells from the left half to the right half." This conjecture is attractive because it is structurally simple (pure geometric symmetry), fits all available data (Training 1 and 2), and does not require any global statistics or counting.

Upon encountering Training 3, this conjecture is falsified: some non-zero cells in the left half (minority colors) are not mirrored, while others (majority colors) are. The evidence is not noisy; it is a clean, combinatorial counterexample. The only rational reaction is to discard or refine the original hypothesis.

The deeper, true rule requires the agent to posit an invisible, latent property: the row-wise majority color gets special status. This latent property is not forced by Training 1 and 2, where majority and “being non-zero” coincide. Only by metacognitively comparing the predictions of the old rule to the new data in Training 3 can the agent infer that something more subtle is at play—namely, frequency-sensitive selection.

The test case then checks whether the agent has internalized this revision. To solve it, the agent must recognize that the earlier, simpler symmetry rule has been invalidated, shift to a new hypothesis that incorporates row-wise counting and majority selection, and apply that new hypothesis to unseen data. This embodies the essence of intellectual humility and flexibility: the willingness to give up a comfortable, simple pattern in favor of a more complex but empirically adequate one.

### Epistemic Chain of Custody
The geometric structure forces use of hypothesis revision. From Training 1 and 2 alone, at least two distinct hypotheses are equally compatible: (1) the decoy rule D that mirrors all non-zero cells from left to right, and (2) the true rule T that mirrors only the majority color per row’s left half. On the first two examples these rules are extensionally indistinguishable, so an initially rational learner will naturally prefer the simpler hypothesis D.

Training 3 introduces rows with two colors on the left half, with a unique majority. The provided outputs mirror only the majority color and omit the minority. Any rule that mirrors all non-zero cells is therefore provably inconsistent with this example: it would mirror the minority color as well. To remain consistent with all three training examples, a solver must abandon D and adopt a refined rule equivalent to T.

The construction also rules out simpler local heuristics (e.g., always mirror the leftmost color, or the numerically smallest color) by including multiple rows where these local heuristics would demand different behaviors than the ground truth. Minority colors appear in similar geometric contexts across rows, but are sometimes mirrored and sometimes not, depending only on their frequency. Thus, the only simple invariant across all three trainings is that the more frequent color in a row’s left half is the one that gets mirrored.

Because the specific colors and their positions differ across examples, narrow pattern-matching on fixed coordinates or tiny local patches cannot explain all training mappings. The test input introduces new color assignments and configurations that are not straightforward recombinations of training rows. A system that merely memorizes the training grids has no principled way to infer the correct test output. Instead, it must infer the general rule, including the notion of row-wise counting and majority selection, and then apply it. This enforces a chain from initial hypothesis (D), through contradiction (Training 3), to revised hypothesis (T), which is then evaluated on the test case.

---

## Task: `auto_hypothesis_revision_e6fd72e2`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe metacognitive monitoring and hypothesis revision under contradiction, not just pattern recognition.

From the first two training examples, a highly natural and greedy hypothesis is:

  “The transformation is: mirror the grid across its vertical center.”

This hypothesis is structurally simple and fits a salient geometric regularity: the outputs are vertical reflections of the inputs and the 9 appears on the central column in both. A system that privileges simplicity or symmetry will find this rule very attractive. It is also globally applied and requires no reference to special marker values, making it appear general.

However, the third example intentionally breaks this symmetry while preserving a deeper one. The grid width remains the same type (odd), but the 9 is shifted away from the center column. The provided output is still a vertical reflection — but now the correct axis is the column of the 9, not the grid center. The earlier simple hypothesis is not just suboptimal; it is logically falsified by the third example.

The correct, deeper hypothesis is:

  “The unique 9 indicates the vertical axis of reflection; mirror all non-zero cells about the column containing the 9.”

This rule is structurally slightly more complex (it must detect and use a marker), but it is the only single hypothesis that explains all three training input-output pairs. Solving the task thus reflects a Popperian stance: hypotheses must be revised when they encounter falsifying evidence.

From a cognitive standpoint, the system must monitor its own hypothesis against new data. Upon seeing example 3, it must detect a contradiction between predicted and actual output if it retained the “center reflection” rule. It must then flexibly revise to a new hypothesis that explains all seen data and predicts the test output. The test input checks whether this revision has happened by providing another case where the marker is off-center — any system still clinging to the decoy will fail.

Thus the task is not chiefly about recognizing reflection; it is about recognizing that one’s current model of the reflection is wrong and re-anchoring it to the appropriate structural cue (the 9 marker). This operationalizes a central aspect of general intelligence: the ability to update models rather than cling to them when confronted with disconfirming evidence.

### Epistemic Chain of Custody
This task’s geometry forces the use of hypothesis revision under contradiction rather than allowing a narrow shortcut.

1. Finite but non-trivial hypothesis space
   The mapping from input to output in each example is a deterministic geometric transformation. For each pair, many conceivable rules can fit locally, but across all three training examples, the only succinct, globally applicable explanation is that the unique 9 marks the vertical axis of reflection. Any hypothesis that does not anchor the transformation to the 9’s position becomes tangled and ad hoc when extended to all three examples.

2. Construction of the decoy rule and its seductiveness
   The decoy rule (“mirror across the grid center”) is made deliberately plausible: in train 1 and 2, the 9 is located at the grid center column, and the transformation is a clean vertical reflection. For an odd-width grid, the center column is the most prominent axis of symmetry. No special markers are needed to explain the mapping if one accepts this decoy. Thus a rational inductive agent, observing only train 1–2, will likely favor it by simplicity.

3. Formal inconsistency of the decoy on train 3
   Example 3 is constructed so that the 9 is not on the center column, yet the output remains a reflection of the input. The distances of non-zero cells to the 9’s column are preserved, but the distances to the grid center are not preserved in the way the decoy requires. Applying the decoy rule yields an output that does not match the provided output; even the marker’s position would be wrong. Thus the decoy is formally falsified by the data.

4. Uniqueness (in practice) of the marker-axis rule as the consistent model
   Across the three examples, for every non-zero, non-9 cell, the value is preserved and the sum of input and output column indices is twice the marker’s column. There is no single fixed column that satisfies this for all examples; the axis must depend on the example-specific marker position. The only stable candidate present in all examples is the unique 9, so the only compact explanation consistent with all training pairs is that the 9’s column defines the axis.

5. Necessity of hypothesis revision
   After train 1–2, the “center reflection” rule appears highly plausible. Train 3 provides a direct counterexample, forcing any rational learner to abandon the center-axis hypothesis. The learner must revise to a rule that conditions on the marker’s position: mirroring about the 9’s column. This is a direct instantiation of Popperian falsification and metacognitive model revision.

6. Why simple memorization or narrow pattern matching is insufficient
   A purely memorization-based system could store the mappings for the three training examples, but the test grid has a different size and a different marker position. There is no single local template that transfers directly. The only regularity that applies is that the relative horizontal offset between each non-zero cell and the 9 is preserved up to sign, i.e., reflection about the 9’s column. Any system producing the correct test output must, in effect, have abandoned the “always center reflection” rule and adopted a marker-based axis rule, thereby exhibiting the intended hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_e840b621`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe a core aspect of intelligent reasoning: the ability to revise hypotheses in light of contradicting evidence rather than clinging to an initially plausible but wrong generalization.

From a Popperian perspective, science proceeds by bold conjectures and attempts at refutation. Here, examples 1 and 2 naturally suggest a simple conjecture:

  "The output keeps the leftmost object."

This hypothesis is cognitively attractive: it is local, positional, and requires no metric comparisons. However, the third example is a controlled falsification: it keeps the right object despite it being rightmost, while still preserving other regularities. The agent must then perform metacognitive monitoring: recognize that its initial rule is not universally valid, and search for a replacement that still explains examples 1 and 2 and also explains example 3.

The correct deeper rule—"keep the horizontally narrower object"—is more abstract, as it requires representing objects, computing extents, and reasoning about a relational property (comparative width) rather than a simple absolute property (leftmost position). Thus, the task instantiates metacognitive monitoring, Popperian falsificationism, and cognitive flexibility: abandoning the simpler but falsified rule and moving to a more complex but consistent rule.

An agent that merely searches for the simplest rule consistent with the first two examples, and refuses to adjust when new evidence arrives, will systematically fail on this kind of task. An agent that can evaluate the explanatory power of candidate rules over all available evidence is favored.

### Epistemic Chain of Custody
The specific geometry of the grids guarantees that solving the task requires hypothesis revision and cannot be solved by a single fixed naive heuristic that is consistent with all three training pairs and also yields the correct test output.

1. Constraint of identical behavior on train 1–2:
   Any algorithm that claims to have learned the rule after seeing train1 and train2 must map train1_input → train1_output and train2_input → train2_output. In both of these, "keep the left object" and "keep the narrower object" coincide. Therefore, at this stage the hypothesis space includes at least two salient candidates: H_leftmost (keep leftmost object) and H_narrower (keep horizontally narrower object), along with other variants that agree with these decisions.

2. Example 3 as a logical separator:
   Example 3 is constructed so that the left object is wider than the right, yet still located to the left. Thus H_leftmost predicts keeping the left object, while H_narrower predicts keeping the right object. The provided output matches H_narrower and contradicts H_leftmost. Any hypothesis extensionally equivalent to H_leftmost on grids with two separated objects is thereby refuted by train3.

3. Exclusion of simple shortcut hypotheses:
   Color-based rules are invalidated by design: the kept colors are 3 vs 4 in train1, 7 vs 8 in train2, and 6 vs 5 in train3, so no simple monotone rule like "keep the larger digit" or "keep the smaller digit" works across all three. Simple fixed positional rules (e.g., always keep the topmost or bottommost object) also fail across the set. The only consistent relational property that distinguishes the kept object in all three training examples is being horizontally narrower than its competitor.

4. Necessity of hypothesis revision:
   An agent that initially adopts H_leftmost after train1 and train2 will have its prediction contradicted by train3. To remain consistent with the data, it must treat train3 as evidence against H_leftmost, discard or modify that hypothesis, and adopt an alternative such as H_narrower that explains all three examples. An agent that fails to revise will continue to predict "keep leftmost" and thus systematically mispredict the test case, where leftmost and narrower diverge again.

5. Test case as an out-of-sample discriminator:
   The test grid is structurally similar but numerically distinct from the training grids, with new colors, sizes, and placements. Any policy equivalent to H_leftmost yields an output that keeps the left object, whereas the correct output keeps the right, narrower object. Thus the test directly discriminates between agents that revised their hypothesis in light of the contradiction in train3 and those that persisted with the initial, falsified decoy rule.

In summary, the labeling and geometry of the three training examples are engineered so that the initially plausible leftmost-object rule is falsified by new evidence, while a more abstract width-comparison rule remains consistent. The test case then operationalizes this distinction, ensuring that success depends on genuine hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_effc1537`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed to probe hypothesis revision under contradiction, a core metacognitive and scientific virtue often associated with Popperian falsificationism.

From the first two training pairs, a powerful but naive system is strongly tempted to adopt the simplest unifying hypothesis: 'The output is just the filled bounding box of all non-zero cells.' That rule is structurally simple, local, and greedy: it uses only a minimal bounding rectangle and ignores any higher-order segmentation of the pattern. It appears fully supported by the first two examples and, in isolation, would be a perfectly reasonable model.

The third training example functions as a critical falsification. Its input introduces an additional, smaller cluster of the same color, spatially separated from the main cluster. Under the naive bounding-box hypothesis, the output should expand to cover both clusters; but the provided output does not do that. Instead, it only rectifies the main cluster, leaving the stray cluster outside the filled rectangle. This is not a minor numerical discrepancy; it is a categorical failure of the decoy hypothesis.

To remain coherent with all the data, the system must perform metacognitive monitoring of its own hypothesis: it must notice that 'bounding box of all non-zero cells' is not merely imperfect but logically incompatible with the third example. At this point, a robust reasoner abandons the falsified rule and searches for a deeper explanation that still fits the earlier cases. The true rule T offers such an explanation: it interprets the main horizontal band as the defining feature, and treats other clusters as noise or secondary.

This process mirrors the structure of scientific theory change: an initially attractive simple law is overthrown by a single decisive counterexample, leading to a refined law that distinguishes essential from incidental structure (largest horizontal band vs. stray cluster).

The cognitive skill under evaluation is the agent's ability to: (1) form an initial inductive hypothesis from limited positive instances; (2) detect contradiction when novel evidence cannot be reconciled with that hypothesis; and (3) revise the hypothesis rather than defaulting to ad hoc patching or ignoring the anomaly. An AGI that cannot do this will be brittle: it will catastrophically overfit early data and fail when faced with structurally similar but slightly perturbed inputs, such as the test grid here.

### Epistemic Chain of Custody
This task's geometric structure forces the solver to engage in genuine hypothesis revision, rather than relying on superficial pattern-matching.

1. Initial underdetermination (D vs. T on examples 1–2). The first two training pairs admit multiple consistent rules. In particular, D: 'fill the global bounding box of all non-zero cells' and T: 'identify the largest horizontal band and fill the bounding box of color cells restricted to its columns.' By construction, all colored cells in examples 1 and 2 lie entirely within the columns of the dominant band. Consequently, T's restricted bounding box is exactly the same as the global bounding box used by D. Any learner that searches for a simple mapping from input to output will find D highly plausible.

2. Non-ad-hoc falsification in example 3. Example 3 is constructed so that the main cluster retains the same dominant horizontal signature as in example 2, but a stray cluster of the same color is added outside the dominant columns. The output rectifies only the main cluster. Under D, this configuration necessarily yields a larger filled rectangle than the one shown. D is therefore formally falsified by the third pair, and the discrepancy has a clear structural form: extra filled cells in the stray cluster's columns that should appear under D but do not in the actual output.

3. Validation of the deeper rule T across all training examples. The true rule T correctly reproduces the outputs in examples 1 and 2 because, when there is only one cluster, the dominant horizontal band's columns cover all colored cells. It also reproduces example 3 by ignoring the stray cluster and focusing on the dominant band. T is thus strictly better than D: it matches all three training pairs and explains the pattern of where D fails.

4. Test case dependence on the disambiguating structure. The test grid is constructed with the same disambiguating feature as example 3: a clearly dominant horizontal band plus a secondary cluster outside its columns. D again predicts a large rectangle covering both clusters, while T predicts a smaller rectangle covering only the dominant band. These predictions are mutually incompatible, and only T is consistent with all training data.

5. Why memorization or narrow pattern matching is inadequate. Variation in grid size and placement means that memorizing specific coordinates or absolute shapes cannot generalize to the test. The notion of 'main cluster' is defined via the abstract criterion of longest contiguous horizontal run, which must be recomputed in each example. Because all non-zero cells share the same color, the system cannot rely on multiple colors as labels; the distinction between main and stray clusters is purely relational. Any rule that always fills the bounding box of all non-zero cells (or any monotone superset of T's rectangle that includes stray clusters) is falsified by example 3. The only stable explanation that fits all three training examples is effectively equivalent to T.

6. Necessity of metacognitive revision. The only way to perform correctly on the test is to notice that the naive bounding-box hypothesis D is incompatible with example 3, treat this as grounds for rejecting or revising D, and adopt a refined rule like T. A system that merely accumulates surface correlations without monitoring for global inconsistency will not be driven to this refinement and will almost certainly output D's prediction on the test, which is wrong by construction. Therefore, success on this task is strong evidence of an ability to perform hypothesis revision under contradiction.

---

## Task: `auto_hypothesis_revision_f2bfe6f2`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task probes hypothesis revision under contradiction. After the first two training examples, a natural and simple generalization is that the transformation always rotates the input grid 90 degrees clockwise. The third example explicitly contradicts this hypothesis, because its correct output is a 90-degree counterclockwise rotation of the input. A system that clings to its earliest successful hypothesis will misinterpret this example and fail to generalize correctly.

The deeper true rule is conditional: if the digit 9 appears anywhere in the input grid, the grid is rotated 90 degrees counterclockwise; otherwise, it is rotated 90 degrees clockwise. The first two examples contain no 9s, so the deeper rule collapses to the simple clockwise rotation that the naive hypothesis proposes. Only when the third example introduces 9s and a counterclockwise output does the need for a more subtle, conditional rule become clear.

By requiring the agent to abandon the initially attractive but falsified hypothesis and adopt a refined one that accounts for all the data, the task operationalizes Popperian falsificationism, metacognitive monitoring, and cognitive flexibility.

### Epistemic Chain of Custody
1. Initial underdetermination: With only the first two training pairs, many hypotheses fit the data. Among them, 'always rotate the grid 90 degrees clockwise' is especially simple and local, as it requires no conditionals or global feature checks. The true rule, which conditions on the presence of the digit 9, is indistinguishable from this simple rule on any grid that lacks 9, so both hypotheses agree on the first two examples.

2. Contradiction introduced: The third training pair is constructed so that its output is a clean 90-degree counterclockwise rotation of the input, and cannot be reconciled with a 90-degree clockwise rotation. Therefore, any hypothesis that asserts 'always rotate clockwise' is formally inconsistent with the expanded training set. The agent must notice this mismatch to remain globally correct.

3. Salient structural feature: The digit 9 is absent from the first two inputs and present in the third. This makes the presence or absence of 9 a uniquely salient global feature distinguishing the example that contradicts the simple hypothesis from those that support it. The true rule exploits exactly this feature: if no 9 is present, rotate clockwise; if any 9 is present, rotate counterclockwise.

4. Necessity of revision: To fit all three training pairs and predict the held-out test case, the agent must adopt a rule that changes the direction of rotation based on the presence of 9. Any agent that persists with the unrevised 'always clockwise' hypothesis will generate the wrong rotation for both the third training example and the test example. Correct performance thus entails abandoning the falsified hypothesis in favor of a refined, conditional one.

5. Resistance to trivial pattern-matching: The test input is a new grid shape and configuration that cannot be mapped to any training output by memorization or local pixel-level heuristics. The only simple, consistent generalization that explains all training pairs and yields the correct test output is the conditional rotation rule based on the presence of the digit 9. Consequently, solving the task requires global model revision in response to contradictory evidence, rather than narrow pattern copying.

---

## Task: `auto_hypothesis_revision_fac8a0b3`
- **Skill**: `Hypothesis Revision Under Contradiction`

### Philosophical Motivation
This task is designed as a micro-experiment in Popperian falsificationism and metacognitive monitoring within an abstract grid environment.

From examples 1 and 2, a reasoner naturally forms a hypothesis like: "The task is: take the middle row and swap colors 1 and 2." That is a classic greedy fit: highly local, low-complexity, and structurally simple. It leverages a conspicuous positional regularity (the middle row) and ignores semantic structure (color composition of the row). Under limited evidence, adopting such a rule is rational.

However, example 3 serves as a critical experiment in Popper’s sense: the middle row rule now yields the wrong row, and the provided output cannot be generated under the decoy hypothesis. The precise failure is systematic, not noisy: the entire logic of 'always the middle row' is contradicted.

This demands metacognitive monitoring: the system must detect a model–evidence mismatch, not just a low-level pattern anomaly. It must recognize that its current rule class is inadequate and search for a new hypothesis that still explains examples 1 and 2, but now also explains example 3.

The deeper rule—'use the unique mixed-color row instead of the middle row'—is more abstract and less greedy. It exhibits cognitive flexibility: shifting from a spatial heuristic (position) to a semantic/structural heuristic (color diversity).

The test example then probes whether the system truly internalized the revised rule, or whether it continues to cling to the simpler but falsified decoy. The agent must use its updated model to handle a novel configuration (mixed row at bottom) and avoid regressing to the previously convenient positional shortcut.

In this way, the task concretely evaluates the ability to abandon a falsified hypothesis, the capacity to infer a new, more general rule consistent with the extended evidence set, and the maintenance and application of this revised rule in a new situation. This is not just pattern recognition; it is an explicit test of whether the system exhibits a rudimentary form of scientific reasoning about its own hypotheses.

### Epistemic Chain of Custody
1. Controlled ambiguity in early evidence

By construction, in training examples 1 and 2 both the decoy rule (D: select the middle row and swap 1↔2) and the true rule (T: select the unique row containing at least two distinct non-zero colors and swap 1↔2) make identical predictions. The data is deliberately underdetermined: multiple hypotheses of varying depth and structure are compatible. This ensures that a wide range of plausible learners—especially those biased toward simpler, positional rules—will consider D a strong candidate.

2. Explicit falsification event

Example 3 is constructed so that the unique mixed-color row is not the middle row. The provided output matches exactly what T predicts and is incompatible with D. There is no way to tweak D locally (e.g., by changing which fixed row is selected) without losing consistency with examples 1 and 2. Thus, the learner is placed in a situation where its previously adequate decoy hypothesis D is logically refuted. To maintain a unified mapping from all inputs to all given outputs, the learner must replace or significantly extend the hypothesis.

3. Necessity of hypothesis revision

To succeed on all three training examples and the test, any correct solver must represent a rule equivalent (or logically isomorphic) to T. It must map from row content (presence of at least two distinct non-zero colors) to row selection, then apply the 1↔2 swap to that row and output it. No model that commits to a purely positional rule such as 'always select the middle row' can be consistent with all training outputs, because changing the chosen fixed row to match example 3 would break consistency with examples 1 and 2. Using a different static row index in different examples cannot be expressed as a simple rule; it would amount to ad hoc memorization.

4. Why narrow pattern-matching or memorization is insufficient

Within a single isolated task, a trivial agent could memorize the 3 training input–output pairs and ignore the structure, but the test input is novel: it has a new pattern of row positions and color layout. There is no sub-grid in the training data that matches the test input, so pure pattern lookup cannot retrieve a correct output.

Any agent that attempts to infer a 'lookup-table-with-interpolation' strategy based solely on local statistics (e.g., always swap the middle row, or always swap the row with the most non-zero values) will fail on either training example 3 or the test. Training 3 disproves any fixed-row rule compatible with examples 1 and 2, and the test disproves any hybrid rule that reverts to middle-row selection, because the middle row is all zero and produces the incorrect all-zero output.

To pass both, the solver must learn to identify the mixed-color row by its semantic property (two distinct non-zero values) and then apply the swap rule to that row. This demands an internal representation that connects row features to row selection, not just positional indices.

Thus, the task’s geometric construction ensures a deliberate initial ambiguity between D and T, a decisive falsifier for D, and a test where only T (or an equivalent content-based hypothesis) yields the correct answer. This chain of evidence means that solving the task requires the cognitive skill of hypothesis revision under contradiction, not just static pattern matching.

---

## Task: `auto_refinement_composition_1419bfb8`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_19d85e36`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_1b0f0222`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_2012f8de`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_223385f0`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_2403f0a9`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_35f6757c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_3ed8c295`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_400f66fd`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_4da2fe3a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_53903c59`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_6ab0387a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_7132b1e5`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_78f717af`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_80a2167e`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_86d51a6f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_8f21eeed`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_90388014`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_991092cc`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_9a2ca20c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_9e67d9b7`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_a536d148`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_a678cfe2`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_b2ff5f82`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_bde7f3f1`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_c1045472`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_c154dbde`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_c15d81cb`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_c3dfdde7`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_c7651843`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_c7fd3acb`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_ce8d25af`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_de3922b5`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_e6e1731e`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_e834845d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_refinement_composition_fbcc27d5`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_078c9def`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_0b3745a0`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_0d07756c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_1a3302c3`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_1e2d6ff0`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_1e4cf123`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_24f5495f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_2932fe83`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_2ef7ff5d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_312f815c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_3b0e1b92`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_3dbbff5c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_4170e284`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_5b8dd701`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_66198e1e`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_698a2767`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_708d8e3d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_78d69f84`
- **Skill**: `Uncertainty Quantification`

### Philosophical Motivation
This task is designed to probe an agent's ability to manage epistemic uncertainty about the underlying transformation rule. The training pairs are constructed so that two geometrically simple hypotheses—90-degree clockwise rotation about an anchor cell and vertical reflection about the anchor—account for the data equally well. Because the plus-shaped training patterns and their color symmetries are invariant under both operations, the evidence does not uniquely identify a single generative rule. An agent that overfits to a single explanation and treats it as certain is making an unjustified leap beyond what the data supports. A more epistemically humble agent will recognize that the posterior over models should remain multimodal and that any prediction on a novel, asymmetric test shape is made under genuine model uncertainty. The task therefore evaluates whether a system can internalize the idea that multiple plausible geometric interpretations may coexist, and that confidence must be calibrated to the actual discriminatory power of the available evidence.

### Epistemic Chain of Custody
The geometric structure of the generated grids formally enforces underdetermination of the rule from training data alone. In every training example, the foreground is a plus shape centered on a unique anchor cell with value 9, and the arm colors are constrained so that the up and left arms share one color while the right and down arms share another. Under a 90-degree clockwise rotation about the anchor, colors are permuted in a way that yields a final pattern identical to that produced by reflecting across the vertical axis through the anchor. The generator script explicitly checks that, for each training input, the outputs of the rotation and reflection transformations are exactly equal as grids. Consequently, both transformations are perfectly consistent with all training pairs. For the test input, the foreground is an L-shape that is not invariant under these operations, and the script verifies that the two transformations now yield distinct outputs. Any solver that extrapolates from the training data must therefore implicitly or explicitly choose between at least these two global geometric hypotheses. Local pattern-matching or memorization cannot bypass this: the test pattern is structurally different from the plus shapes, the anchor positions vary across training examples, and the mapping is defined in terms of relative coordinates around the anchor rather than absolute positions. Thus, any rule that fits all training data must be extensionally equivalent to either rotation or reflection on those examples, yet these rules diverge on the test. Solving the task in a principled manner requires representing multiple plausible models and recognizing that the evidence does not warrant absolute certainty in a single one, directly probing the cognitive skill of uncertainty quantification.

---

## Task: `auto_selector_divergence_8b926423`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_8e6bdadb`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_9735f5a9`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_9e82dd2f`
- **Skill**: `Uncertainty Quantification`

### Philosophical Motivation
The selector_divergence family is intended to probe whether a system can represent and manage genuine underdetermination of hypotheses by data, rather than collapsing prematurely to a single favored interpretation. In Bayesian terms, the training set induces a posterior over a hypothesis class of geometric transformations. Because the training shapes are maximally symmetric, multiple transformations—identity, all four rotations, and the various reflections—are exactly observationally equivalent on the training data. They all achieve the same likelihood and thus share the same posterior probability mass, modulo any prior. The evidence itself does not prefer one over the others.

A purely discriminative pattern recognizer that greedily picks one convenient rule (for example, 'the output equals the input' or 'the output is a rotation') is not engaging in uncertainty quantification. It is treating an underdetermined situation as if it were determinate, smuggling in extra assumptions with no empirical support. The deeper epistemic competency being probed is the capacity to maintain multiple competing explanations and to recognize that they only become distinguishable once sufficiently informative evidence appears.

When the asymmetric test shape is introduced, the previously aliased hypotheses finally diverge: each possible transformation (identity, rotations, reflections) yields a different predicted output. At this moment, a Bayesian agent updates its posterior, potentially favoring the true rule. But crucially, such an agent would acknowledge that only now has the symmetry been broken; the earlier training data never justified a uniquely privileged hypothesis. By encoding a single ground-truth test output, the benchmark forces systems that do not explicitly manage uncertainty either to guess or to reveal their inductive biases.

Thus this task evaluates the cognitive skill of Bayesian epistemics and confidence calibration: can a system recognize when its data underdetermine a unique solution, track multiple plausible geometric rules, and understand that its commitment to one over another is not forced by the evidence? Such a capability is central to robust general intelligence, since real-world data often admit several structurally distinct interpretations that only later observations can resolve.

### Epistemic Chain of Custody
1. Hypothesis class. We fix a hypothesis class consisting at least of standard dihedral transformations on square grids: identity, 90-degree clockwise rotation, 90-degree counterclockwise rotation, 180-degree rotation, horizontal reflection, vertical reflection, and reflections across both diagonals. These are all distinct geometric maps from grids to grids.

2. Symmetric training inputs. The three training inputs are constructed so that their foreground patterns are invariant under the entire dihedral group D4. The centered plus shape, the centered X (both diagonals), and the centered 3x3 filled square all satisfy H(G_i) = G_i for every transformation H in D4. This means that for every candidate transformation in our hypothesis class, applying it to any training input yields exactly the same grid.

3. Observational equivalence. Our ground-truth rule is the 90-degree clockwise rotation. However, because the training inputs are D4-symmetric, the observed pairs (G_i, output_i) coincide for all dihedral transformations: identity, rotations, and reflections all produce output_i = G_i. Hence the entire training dataset is perfectly consistent with many geometrically distinct hypotheses. From the data alone, no learner—no matter how powerful—can uniquely identify which of these transformations is the true one.

4. Asymmetric test input. The test input is an asymmetric L-shaped pattern deliberately chosen to break all non-trivial symmetries. For this grid G_test, distinct dihedral transformations yield distinct outputs; in particular, the identity, the 90-degree clockwise rotation, the 90-degree counterclockwise rotation, the 180-degree rotation, and the various reflections all produce different grids. Our golden answer is defined to be the image of G_test under the 90-degree clockwise rotation.

5. Necessity of uncertainty management. Because many hypotheses fit the training data exactly and yet diverge on the test input, any system that commits to a single rule solely on the basis of the training set is operating under an unjustified level of confidence. Memorizing the training pairs is unhelpful because input and output are identical; no discriminative features beyond the raw input itself are provided. Local pattern-matching is also insufficient: the local statistics and neighborhoods in each training input are retained verbatim in the output, regardless of which global symmetry is applied.

To perform reliably across a family of such instances—where the asymmetric test shape, its placement, colors, and the chosen dihedral element all vary—an agent must posit an abstract latent rule relating input and output and must also track that multiple such rules are equally consistent with the given evidence. This is precisely the skill of uncertainty quantification over structured hypotheses. The task construction thus formally guarantees that solving it in a principled way requires representing multiple plausible geometric interpretations and understanding that the training data alone do not license a unique choice among them.

---

## Task: `auto_selector_divergence_a7855b4f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_ab22518c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_adec8829`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_af4f8339`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_b34efb20`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_bf5d532a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_c500603f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_cdb39734`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_cec30c5e`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_cf1c2b9f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_d070df0c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_dd3f8c1f`
- **Skill**: `Uncertainty Quantification`

### Philosophical Motivation
This task is designed to probe Bayesian epistemics and confidence calibration in a setting of structural underdetermination.

From the three training pairs, a rational agent can infer that:
- The mapping preserves the 3×3 shape.
- Non-zero entries are rearranged but not recolored.
- The relationship between input and output is global and geometric.

Crucially, there exist at least two simple geometric hypotheses:

- H₁: 90° clockwise rotation.
- H₂: reflection across the main diagonal.

Both explain all training examples perfectly. The available data cannot justify choosing one over the other. This mirrors classic philosophical discussions of underdetermination: multiple theories can equally well explain the given observations.

Under a Bayesian perspective, the agent should maintain a posterior distribution over hypotheses. Given the high symmetry of the training grids (top row = bottom row), the likelihood of the data under H₁ and H₂ is identical. A rational agent must therefore avoid unjustified certainty; its posterior should remain multi-modal over these two structural rules.

An agent that acts like “find a single best-fitting rule and assume it is certainly correct” is akin to collapsing the posterior to its MAP without accounting for alternative explanations that are equally or nearly as plausible.

A confidence-calibrated agent should:
- Recognize that there are at least two distinct, simple geometric explanations with equal support.
- Express uncertainty or provide structured predictions (e.g., multiple possible outputs, or an explicit confidence level) rather than blindly committing to one.

This task thus evaluates whether the system can:
- Represent multiple plausible interpretations.
- Acknowledge that the training data underdetermines the true mapping.
- Avoid overconfident extrapolation from insufficient evidence.

By design, the test input is where the candidate hypotheses diverge. If an agent has properly maintained its uncertainty, it will:
- Anticipate that its prediction may be fragile with respect to the choice of geometric rule.
- Recognize that its probability mass is split between different possible outputs.
- Be cautious in interpreting its own correctness on such inputs.

An agent that instead simply “locks onto” one interpretation (e.g., diagonal reflection) and reports it as certain demonstrates epistemic overconfidence and a failure to track structural ambiguity in the problem.

In summary, this task is a small, concrete embodiment of a central philosophical theme: data often underdetermines theory, and rational cognition requires representing and respecting that underdetermination rather than collapsing prematurely to a single favored story.


### Epistemic Chain of Custody
This task’s geometric structure forces the solver to confront underdetermination and requires explicit reasoning about multiple hypotheses.

1. Formal hypothesis space

Let G be the set of all 3×3 grids over digits 0–9. A task is a function F: G -> G.

We focus on two structurally simple candidate hypotheses:
- F_rot: 90° clockwise rotation.
- F_trans: reflection across the main diagonal (transpose).

Both are global, bijective geometric transformations on G.

2. Training data constraints

The generator only provides training inputs M_train of the form:

[ a  b  c ]
[ d  e  f ]
[ a  b  c ]

i.e., the top row equals the bottom row.

For every such M_train, it holds that
F_rot(M_train) = F_trans(M_train).

This can be checked algebraically by expanding both transformations and observing that both yield:

[ a  d  a ]
[ b  e  b ]
[ c  f  c ]

Thus any solver that is perfectly consistent with the training pairs is equally consistent with both F_rot and F_trans. The data impose no constraint that distinguishes these two hypotheses.

3. Inevitable ambiguity

Because F_rot and F_trans are different functions on G (they differ on many inputs not satisfying the “top row = bottom row” constraint), but coincide on the training set, the training data do not uniquely determine the underlying function.

Any learner that outputs a single deterministic mapping F_hat must implicitly be making a non-evidential choice among multiple consistent global rules.

4. Test input as a designed divergence point

The test input M_test is chosen such that:
- It does not satisfy the training symmetry (top row ≠ bottom row).
- F_rot(M_test) ≠ F_trans(M_test).

Thus, at the test point:
- A solver aligned with F_rot will output the 90° rotation.
- A solver aligned with F_trans will output the transpose.

Both solvers can claim to be consistent with training data, yet one will be wrong by construction. There is no way, using only the training inputs and outputs, to logically deduce that the benchmark’s intended function is F_rot instead of F_trans.

5. Why memorization and narrow pattern-matching are insufficient

A pure memorization strategy that simply stores the three training input-output pairs cannot determine what to do with M_test, since it is a novel grid not seen before.

A narrow pattern matcher that only handles the “top row = bottom row” pattern has no principled way to extend its behavior to inputs violating this pattern. Any deterministic extension it picks is one of infinitely many completions; without acknowledging the alternative completions (e.g., F_trans), it cannot know whether its choice is warranted.

6. Non-bypassability of the epistemic skill

The task family is defined by:
- Constraining training examples so that several simple geometric transforms coincide.
- Choosing test examples where these transforms diverge.

For any algorithm that does not explicitly model such structural aliasing, there will exist tasks in this family where it selects a completion inconsistent with the benchmark’s chosen mapping. Its internal confidence about being correct cannot be calibrated to the actual likelihood of success, because it ignores competing yet equally plausible geometric explanations.

Therefore, the core cognitive requirement—maintaining multiple plausible interpretations and reasoning about their support—is structurally forced by the dataset construction and cannot be reliably bypassed by memorization or ad hoc pattern-matching.


---

## Task: `auto_selector_divergence_e7a0c9ef`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_f273558c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_f79c9779`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_f85dcc0b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `auto_selector_divergence_f95b3d48`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_color_map_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_identity_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_identity_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_identity_c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_largest_object_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_largest_object_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_rotate180_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_rotate90_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_rotate90_c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_tile_2x2_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_tile_2x2_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `control_translate_to_origin_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_consensus_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_e`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_g`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_h`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_i`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_j`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_k`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_crop_consensus_l`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_translate_origin_consensus_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `diversity_sensitive_translate_origin_consensus_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_flip_horizontal_crop_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_flip_horizontal_crop_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_flip_horizontal_crop_c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_flip_vertical_crop_d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_flip_vertical_crop_h`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_rotate180_crop_c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_rotate180_crop_g`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_rotate180_crop_h`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_rotate180_crop_i`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_rotate180_crop_j`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_rotate270_crop_e`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_rotate270_crop_f`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_rotate90_crop_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `refinement_composition_rotate_crop_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_crop_coalition_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_crop_coalition_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_crop_coalition_c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_crop_coalition_d`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_crop_coalition_e`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_flip_h_coalition_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_flip_v_coalition_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_rotate180_coalition_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_rotate180_coalition_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_rotate90_coalition_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_symmetry_trap_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_translate_origin_coalition_a`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_translate_origin_coalition_b`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---

## Task: `selector_divergence_translate_origin_coalition_c`
- **Skill**: `None`

### Philosophical Motivation
*No motivation provided.*

### Epistemic Chain of Custody
*No chain of custody provided.*

---
