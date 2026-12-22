# String art books and papers reviewed against Loomora

Date: 2026-12-17. Scope: the 18 documents bought by the owner, compared with the Loomora backend (`core/`) and the WinUI 3 UI. No excerpt of a document is copied here: only titles, sections and formulas.

## 1. Method

1. Extract the text of each PDF (`pdftotext`, outside the repository).
2. Classify each document by its real relevance to string art.
3. List each technique with its source and its key formula or algorithm.
4. Compare with the code, not with the requirements: the requirements announce least squares and metaheuristics, the backend refuses them (`core/src/path/request.cpp`).
5. Give each technique a verdict: covered, absent and easy, absent and medium, absent and heavy, off topic.
6. Rank by user gain over effort. A retained idea becomes a candidate spec only when the owner asks for it.
7. Every generator of mathematical patterns gets reference vectors (string counts, closure, gcd) before any code, as the TDD rule requires.

## 2. Classification

| Class | Documents | What they give |
|---|---|---|
| A. Algorithmic string art | Birsak et al. 2018 (Eurographics), Demoussel et al. 2022 (Bridges), Socha 2024 (KTH thesis), van Doren 2024 (TU/e thesis), MöbiuString 2026 (arXiv 2611.33918) | Error model, greedy solver, rendering, perception, structured multicolour |
| B. Curve stitching and pattern mathematics | Erfle, *Electronic String Art*. Millington, *Curve Stitching*. Hanson and Mann, *Cool String Art*. Lebouthillier and Sajna 2020 (arXiv 2008.10693). Richeson 2023 (Bridges) | Parametric pattern catalogue, closure and counting formulas, practical advice |
| C. Geometry and symmetry | Farris, *Creating Symmetry*. Abelson and diSessa, *Turtle Geometry*. Coxeter, *The Beauty of Geometry*. Casselman, *Mathematical Illustrations* | Symmetry orbits, star polygons {n/k}, harmonic curves, friezes, path transforms |
| D. General algorithms | de Berg et al., *Computational Geometry*. Tannenbaum, *Excursions in Modern Mathematics*. Groß and Bohnacker, *Generative Design* | Mostly what Loomora already does, a few isolated ideas |
| E. Out of current scope | Murray, Li and Sastry, *A Mathematical Introduction to Robotic Manipulation* | Only useful for the 3D phase and robot export |

## 3. What Loomora already does (checked in the code)

- Photographic greedy with a saturating transparent-layer model: transmittance `T = (1 - a)^k`, fixed-point integer arithmetic (ADR 0039, `core/src/path/greedy.cpp`, `canvas.cpp`). Stops on line limit, length limit, error threshold or no improvement.
- Tangents around nails (CW and CCW), visibility, minimum step, canvas at 0.5, 1 or 2 pixels per string.
- Vector mode: hatching, triangulation, polygonal patterns, Eulerian route with pairing of the odd nodes (greedy with 2-opt, or exact with LEMON).
- Image adjustments: brightness, contrast, gamma, blur, threshold.
- Nail fills: outline, grid, edge, density, motif, mesh following contours.
- Outputs: 1:1 tiled PDF, text and CSV, PDF data sheet, G-code, SVG, JSON. Workshop with voice and resynchronisation.
- Announced but not implemented: least squares and metaheuristics (refused by the backend, still listed in the WinUI 3 Compute path page), interleaved multicolour, 3D, AR in WinUI 3.

## 4. Techniques and verdicts

### 4.1 Absent, easy, strong gain

| # | Technique | Sources | Note |
|---|---|---|---|
| 1 | Step pattern on a nail loop: `i -> i + k mod n`, star polygons {n/k}, equal chords. One string if `gcd(n, k) = 1`, else `gcd(n, k)` components | Hanson-Mann, Millington, Erfle, Turtle Geometry, Coxeter | The "star polygon" candidate is already listed out of scope in spec 010 (research annex A). Base of the next items |
| 2 | Multiplicative family `k -> m k mod n`: cardioid (m = 2), nephroid (3), Cremona (4). With n prime and m a primitive root the string is a single cycle | Richeson, Millington | Uses the existing Eulerian route. Hypocycloids (negative m) must be tested |
| 3 | Mystic rose: complete graph, or partial from a few source nails. Eulerian when n is odd | Hanson-Mann, Millington, Erfle | Reuses the pairing of spec 010 |
| 4 | Erfle model (n, S, P, J): frame polygon or star, S nails per side, step P. Used vertices `n / gcd(J, n)`, lines `S * vused / gcd(P, S * vused)` | Erfle | Large variety with four sliders. Preview with string count and length |
| 5 | Cn and Dn symmetry: repeat a nail sector by rotation and mirror, warn on gcd | Farris | Works with every mode |
| 6 | Importance map W in the greedy error (faces, eyes) | Birsak, Demoussel, van Doren | Not in the code. Weights the gain per pixel |
| 7 | Perceptual correction of the target (cube root of luminance, Munsell) | van Doren section 6.1 | The target is linear `T = L / 255`. Only the manual gamma exists |
| 8 | Parabolas between two segments, spirals, concentric or linked rings | Millington, Lebouthillier | Spiral and rings are already listed out of scope in spec 010 |
| 9 | Nested polygons, pursuit curves, equiangular spiral, phyllotaxis | Turtle Geometry, Tannenbaum | A few lines each. The Vogel formula is not in the books |
| 10 | Text as nails: glyph outlines supplied by the UI, handled as an existing outline | Casselman, Generative Design | Strong gain, common use. Can start from the existing SVG import |

### 4.2 Absent, medium effort

- Removal of strings after the greedy pass (Birsak: alternate additions and removals until no gain). In a continuous path the order of the spool constrains it.
- Multilayer composition: several patterns, each on its own spool, with a stacking order. It lifts the "one pattern per run" assumption of spec 010 and enables coloured mystic roses and two-step equal chords.
- Open Eulerian route (two odd nodes left as start and end), so fewer doubled strings. The user picks the end nail.
- Envelopes snapped to nails (ellipse, astroid, tractrix), suggested outline by cut chords.
- Friezes and wallpaper groups on a lattice, conformal warps of the nail grid.
- Fourier smoothing and symmetrisation of contours, space-filling curves, Hamilton apportionment to round totals.
- Downsampling preview: strings drawn at 8 or 16 times the working resolution then averaged.

### 4.3 Absent, heavy or later

- MöbiuString: differentiable 2D Gaussian splatting, SAM 2, DINOv2, joint optimisation of colours and string families. Only a light version is realistic: group chords into parallel families (slope +1 or -1 in the nail index plane) and a string budget with nail spacing `h(B) = lp * l / B` (`lp = 26` in the paper). The rest is a research project.
- Greedy in Radon space (van Doren): uncertain speed gain, the snap to nails degrades the result.
- 3D toolbox: reciprocal product of screws and Paden-Kahan subproblem 3 (Murray) for the 3D tangents, 3D convex hull and octree (de Berg). None of the four general books gives a BVH or a segment-triangle test.
- Developed cones and cylinders, 3D and sculpture.

### 4.4 Covered or not useful

- Linear least squares then thresholding: Birsak and van Doren both judge it poor. Decision for the owner: remove the "Least squares" entry from the Compute path page instead of implementing it. The backend already refuses it.
- Integer L1 programming and the Choksi approach (van Doren): off topic.
- Visibility, tangents, Delaunay, Voronoi and Lloyd, kd-tree, convex hull, Hierholzer, exact pairing, Bezier, polygon clipping: already in the code. The exact Chinese postman pairing is better than Tannenbaum's treatment.
- Murray beyond G-code and CNC paths: nothing for now. Hyperbolic wallpaper, polyhedra, relativity: no use.

## 5. Reference figures

- Birsak: 630 mm support, 0.15 mm thread (4096 px canvas), 256 pins judged adequate, 2 to 4 hours of robot weaving for about 5000 passes.
- Demoussel: 2500 to 5000 strings typical, 1000 pins, string width 1/4 pixel, opacity 30 % for finer tones, stop when the error stops improving.
- van Doren: measured artworks with 256 pins, 7999 to 8999 strings, about 15 % repeated pairs, best thread about 0.1 mm for a 20 cm radius.
- MöbiuString: pin spacing `h(B) = lp * l / B`, `lp = 26`.
- Erfle and Millington: pick n with many divisors (36, 40, 60, 72, 120) so regular polygons fit.

## 6. Suggested order

1. Step-pattern generator (items 1 to 3), then the Erfle model (item 4). One shared preview with string count and length.
2. Importance map and perceptual target correction (items 6 and 7): both touch only the greedy error, and the first has a measurable benefit on portraits.
3. Cn and Dn symmetry (item 5) and the multilayer composition, once the first generators exist.
4. Text as nails (item 10).
5. Decide on the dead "Least squares" and "Metaheuristic" entries of the WinUI 3 Compute path page.

## 7. Limits of this review

- Read directly: Birsak, Demoussel, Socha, MöbiuString (introduction and method), Lebouthillier, Richeson. van Doren and the Millington stitching book read in full by a reading agent. Hanson-Mann is mostly images, so little text was available. The large books (Erfle, de Berg, Murray, Tannenbaum, Generative Design, Casselman, Coxeter, Turtle Geometry, Farris) were read through their tables of contents and the relevant chapters, not word for word.
- Not checked in the code: the rasteriser of the greedy canvas (the preview uses Bresenham lines, `core/src/path/preview.cpp`), the normalisation of the chord score by length, and whether the CSV and SVG import keeps the point order as a path.
- Outside the books (reading agents' own extrapolations): hypocycloids by nail-to-nail chords (Millington uses points extended beyond the circle), rhombus tilings of a zonogon, Vogel phyllotaxis, a "TSP art" mode based on Lloyd sampling. Each needs a check before a spec.
- The formulas of the van Doren thesis are garbled in the text extraction. Only its prose statements were used.
