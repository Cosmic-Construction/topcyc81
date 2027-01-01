# topcyc81 - Topologically Distinct Sets of Non-intersecting Circles

Implementation of algorithms for counting topologically distinct arrangements of circles in the plane, based on the paper ["Topologically Distinct Sets of Non-intersecting Circles in the Plane"](https://arxiv.org/abs/1603.00077) by Richard J. Mathar (arXiv:1603.00077).

## Overview

This project provides computational tools to analyze and count different topological configurations of circles in the plane under various intersection constraints. The implementation explores:

1. **Non-intersecting circles**: Circles are completely separated (nested or disjoint) - corresponds to rooted trees
2. **One pair intersects**: Exactly one pair of circles crosses, at two points
3. **Pairs may intersect**: Any number of pairs may cross, but no circle crosses more than one other
4. **Triples may intersect**: Circles may cross in clusters of two or three
5. **Dimensional progression**: What a line, a plane, a sphere and a hypersphere each let you forget (1D→2D→3D→4D)

## Mathematical Background

The problem of counting topologically distinct circle arrangements is related to:
- **Catalan numbers (OEIS A000108)**: All labeled/ordered arrangements
- **Rooted trees (OEIS A000081)**: Count non-intersecting nested structures (quotient by ordering)
- **Unrooted trees (OEIS A000055)**: Sphere surface embeddings (quotient by root choice/flip transformations)
- **Matching forests**: Represent intersection patterns as rooted forests
- **Generating functions**: Encode the counting sequences
- **Recurrence relations**: Define recursive structure of the counts

### Dimensional Progression

The repository now includes analysis of how circle topologies reduce as we move through dimensions:

| N | 1D Linear<br/>(Catalan) | 2D Planar<br/>(Rooted) | 3D Sphere<br/>(Unrooted) | 4D Hypersphere<br/>(Unrooted) |
|---|---|---|---|---|
| 0 | 1 | 1 | 1 | 1 |
| 1 | 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 1 | 1 |
| 3 | 5 | 4 | 2 | 2 |
| 4 | 14 | 9 | 3 | 3 |
| 5 | 42 | 20 | 6 | 6 |
| 6 | 132 | 48 | 11 | 11 |
| 7 | 429 | 115 | 23 | 23 |
| 8 | 1430 | 286 | 47 | 47 |
| 9 | 4862 | 719 | 106 | 106 |

**Progression explanation:**
- **1D → 2D**: Forget order (commutative property)
- **2D → 3D**: Forget roots (flip transformations on sphere)
- **3D → 4D**: Nothing more to forget, so the count stays the same in every higher dimension ([why](SOLUTION.md))

### Key Results

For *n* circles:
- **Non-intersecting (|C_n|)**: Rooted trees sequence (1, 1, 2, 4, 9, 20, 48, 115, 286, 719, ...)  [OEIS A000081]
- **Sphere clusters**: Unrooted trees sequence (1, 1, 1, 2, 3, 6, 11, 23, 47, 106, ...) [OEIS A000055]
- **One pair intersecting (|X_n|)**: (0, 0, 1, 4, 15, 50, 162, 506, 1558, 4727, 14227, ...) [the column of OEIS A261070 with two crossing points]
- **Pairs may intersect (|²X_n|)**: (1, 1, 3, 8, 27, 90, 330, 1225, 4729, 18554, 74234, ...)
- **Triples may intersect (|³X_n|)**: (1, 1, 3, 14, 61, 296, 1561, 8479, 47390, 271327, ...)

The triples differ from the paper's printed table, which has 252, 1019, 4127, ... from five circles on. That table does not follow the paper's own recurrence. The recurrence gives the numbers above, and the tests list all 296 arrangements of five circles and all 1561 of six one by one. OEIS A250001 (1, 1, 3, 14, 173, 16951) also allows clusters of four or more, so it is a different sequence from four circles on: 173 is our 61 plus the 112 clusters of four.

As expected, allowing more complex intersections increases the number of distinct topologies.

## Installation

No external dependencies are required. The implementation uses only Python standard library.

```bash
git clone https://github.com/Cosmic-Construction/topcyc81.git
cd topcyc81
```

## Usage

### Running the Main Program

```bash
python circle_topology.py
```

This will display:
- **Dimensional progression table** (1D→2D→3D→4D)
- Counts for non-intersecting circles
- Counts for exactly one crossing pair
- Counts for case (i): pairs may intersect
- Counts for case (ii): triples may intersect
- Generating function coefficients

### Generating EPS Diagrams

The repository includes Graphviz-generated EPS diagrams showing flip
transformation graphs for circle topologies (matching Figures 1-3 in the paper).

```bash
# Generate all EPS files (C4-C9)
python generate_eps.py

# Generate specific figures
python generate_eps.py 7 8 9
```

This generates:
- **C4.eps**: 9 expressions → 3 clusters
- **C5.eps**: 20 expressions → 6 clusters
- **C6.eps**: 48 expressions → 11 clusters
- **C7.eps**: 115 expressions → 23 clusters
- **C8.eps**: 286 expressions → 47 clusters
- **C9.eps**: 719 expressions → 106 clusters

Requirements: Graphviz (`dot` command) must be installed.

### Analyzing Flip Transformations

```bash
python flip_transforms.py
```

This shows the flip transformation analysis for C1-C9, including:
- All expressions for each number of circles
- The equivalence clusters, each as a set of Matula-Göbel numbers
- The integer partition index of every expression (descending top-level factor sizes)
- How those Matula clusters sit across the partition index
- Cluster sizes and membership

A parentheses expression is a rooted tree on n+1 nodes, so it has a Matula-Göbel number (OEIS A061773, row n+1). The number is the product of the primes indexed by the Matula numbers of the top-level factors; that product is written `p3p1`, `p5`, and so on. The partition index is the same factors measured by circle count: `[3+1]`, `[4]`, `[1+1+1+1]`.

Those two labels classify the expressions differently. For n < 4 the Matula clusters are orthogonal to the partition index: every cluster/partition cell has one expression. From n = 4 they still cut across each other (the partition `[n]` meets every cluster), but a cell can hold more than one expression, so the classifications are transverse rather than orthogonal.

The counts, membership, and flips of the form `A (B)` → `(A) B` are recorded for every Cn with n < 10 in [EXPRESSIONS.md](EXPRESSIONS.md) (forms A, B, and C). The Matula labels and the crossing are what `python flip_transforms.py` prints on top of that membership.

### Using as a Module

```python
from circle_topology import CircleTopology

topology = CircleTopology()

# Count non-intersecting arrangements (2D planar)
count = topology.non_intersecting_circles(5)  # Returns 20

# Count sphere surface clusters (3D)
count = topology.sphere_surface_clusters(5)  # Returns 6

# Count 4D hypersphere clusters (the same as on a sphere)
count = topology.hypersphere_4d_clusters(5)  # Returns 6

# Count when exactly one pair intersects
count = topology.one_pair_intersects(5)  # Returns 50

# Count when pairs may intersect
count = topology.pairs_may_intersect(5)  # Returns 90

# Count when triples may intersect
count = topology.triples_may_intersect(5)  # Returns 296

# Generate dimensional progression
for n in range(10):
    cat = topology.catalan_number(n)
    planar = topology.non_intersecting_circles(n)
    sphere = topology.sphere_surface_clusters(n)
    hyper = topology.hypersphere_4d_clusters(n)
    print(f"n={n}: {cat} → {planar} → {sphere} → {hyper}")

# Generate sequences
sequence = topology.generate_sequence(10, 'pairs')
print(sequence)  # [1, 1, 3, 8, 27, 90, 330, 1225, 4729, 18554, 74234]

# Get generating function coefficients
coeffs = topology.generating_function_coefficients(7, 'triples')
print(coeffs)  # {0: 1, 1: 1, 2: 3, 3: 14, 4: 61, 5: 296, 6: 1561, 7: 8479}
```

## Running Tests

```bash
python test_circle_topology.py
```

The test suite includes:
- Verification of Catalan number computation
- Tests for rooted and unrooted trees (OEIS A000081, A000055)
- Dimensional progression validation (1D→2D→3D→4D)
- Tests for base cases and recurrence relations
- Crossing circles checked against the paper, and against a full listing of the arrangements
- The numbers in these documents checked against the code
- Consistency checks across different methods
- Validation that intersection freedom increases counts
- **Flip transformation clustering** (C4-C9 verified against A000055)

## API Reference

### CircleTopology Class

#### Methods

- **`catalan_number(n: int) -> int`**: Compute the n-th Catalan number (1D linear arrangements)
- **`rooted_trees(n: int) -> int`**: Compute OEIS A000081 (rooted trees with n nodes)
- **`unrooted_trees(n: int) -> int`**: Compute OEIS A000055 (unrooted trees with n nodes)
- **`non_intersecting_circles(n: int) -> int`**: Count 2D planar topologies with no intersections
- **`sphere_surface_clusters(n: int) -> int`**: Count 3D sphere surface equivalence classes
- **`hypersphere_4d_clusters(n: int) -> int`**: Count 3-sphere equivalence classes (equal to the sphere count)
- **`one_pair_intersects(n: int) -> int`**: Count topologies where exactly one pair intersects
- **`pairs_may_intersect(n: int) -> int`**: Count topologies where any number of separate pairs may intersect
- **`triples_may_intersect(n: int) -> int`**: Count topologies where clusters of two or three may intersect
- **`generate_sequence(max_n: int, intersection_type: str) -> List[int]`**: Generate counting sequence
- **`generating_function_coefficients(max_n: int, intersection_type: str) -> Dict[int, int]`**: Get generating function coefficients

#### Parameters

- `intersection_type`: One of `'none'`, `'pairs'`, or `'triples'`

## Example Output

```
Topologically Distinct Sets of Non-intersecting Circles
============================================================

Case: Non-intersecting circles (2D Planar)
------------------------------------------------------------
n= 0:      1 distinct topologies
n= 1:      1 distinct topologies
n= 2:      2 distinct topologies
n= 3:      4 distinct topologies
n= 4:      9 distinct topologies
...

Case: Exactly one pair of circles intersects
------------------------------------------------------------
n= 0:      0 distinct topologies
n= 1:      0 distinct topologies
n= 2:      1 distinct topologies
n= 3:      4 distinct topologies
n= 4:     15 distinct topologies
...

Case (i): Pairs of circles may intersect
------------------------------------------------------------
n= 0:      1 distinct topologies
n= 1:      1 distinct topologies
n= 2:      3 distinct topologies
n= 3:      8 distinct topologies
n= 4:     27 distinct topologies
...

Case (ii): Triples of circles may intersect
------------------------------------------------------------
n= 0:      1 distinct topologies
n= 1:      1 distinct topologies
n= 2:      3 distinct topologies
n= 3:     14 distinct topologies
n= 4:     61 distinct topologies
...
```

## Algorithm Details

### Recurrence Relations

The implementation uses recursive decomposition:

1. **Catalan numbers** (circles in order on a line):
   ```
   C(n) = Σ C(i) × C(n-1-i) for i=0 to n-1
   ```

2. **One piece**: the outside of a piece is either a single circle holding anything, or a cluster of crossing circles with anything in each of its regions. If S(n) counts the pieces and X(n) the arrangements,
   ```
   S(n) = X(n-1) + Σ (fillings of each kind of cluster by the circles left over)
   ```

3. **Fillings**: a cluster has symmetries that swap its regions, so its fillings are counted by its cycle index, with t_j replaced by X(z^j) (Pólya). Two crossing circles have three regions and the cycle index (t₁³ + t₁t₂)/2. Three circles cross in six ways. All of them are in the table `CROSSINGS` in `circle_topology.py`.

4. **Side by side**: an arrangement is any collection of pieces, so X is the Euler transform of S.

With no clusters this gives the rooted trees, with clusters of two it gives |²X_n|, and with clusters of two and three it gives |³X_n|.

### Caching

All recursive functions use `@lru_cache` for memoization, ensuring efficient computation even for larger values of n.

## References

- Original paper: [arXiv:1603.00077](https://arxiv.org/abs/1603.00077) - "Topologically Distinct Sets of Non-intersecting Circles in the Plane"
- Arrangements of crossing circles: [OEIS A250001](https://oeis.org/A250001), [OEIS A261070](https://oeis.org/A261070)
- Catalan numbers: [OEIS A000108](https://oeis.org/A000108)
- Matula-Göbel numbers of rooted trees: [OEIS A061773](https://oeis.org/A061773)
- Related to matching forests and nested structures in combinatorics

## License

This project is licensed under the GNU Affero General Public License v3.0 - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs, feature requests, or improvements to the algorithms.