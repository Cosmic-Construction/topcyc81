# Implementation Summary

## Overview

This repository implements algorithms from the paper ["Topologically Distinct Sets of Non-intersecting Circles in the Plane"](https://arxiv.org/abs/1603.00077) by Richard J. Mathar, with extensions to analyze dimensional progressions up to a 4D hypersphere embeddings.

## Dimensional Progression Framework

### The Four Dimensions of Circle Topology

This implementation explores how circle topologies reduce as we move through dimensions:

| Dimension | OEIS | Description | Symmetry Operation |
|-----------|------|-------------|-------------------|
| **1D** | A000108 | Catalan numbers - all labeled/ordered arrangements | None (full labeling) |
| **2D** | A000081 | Rooted trees - planar embeddings | Quotient by ordering (commutative) |
| **3D** | A000055 | Unrooted trees - sphere surface | Quotient by root choice (flip transformations) |
| **4D** | A000055 | Unrooted trees - hypersphere surface | None: nothing more to forget |

**Key Insight**: Two steps reduce the count. Leaving the line frees the order, and closing the plane into a sphere frees the root. Further dimensions free nothing, so the count stops falling.

### Example Progression for Small N

```
N=4: 14 (1D) → 9 (2D) → 3 (3D) → 3 (4D)
N=5: 42 (1D) → 20 (2D) → 6 (3D) → 6 (4D)
N=6: 132 (1D) → 48 (2D) → 11 (3D) → 11 (4D)
```

## Mathematical Framework

### Non-Intersecting Circles (Section 2)

Non-intersecting circles in the plane correspond to **rooted trees** (OEIS A000081). For n circles, the count is given by the rooted tree recurrence:

- a(0) = 0, a(1) = 1
- a(n) = (1/(n-1)) × Σ(i=1 to n-1) a(i) × Σ(d|n-i) d × a(d)

**Sequence**: 0, 1, 1, 2, 4, 9, 20, 48, 115, 286, 719, 1842, 4766...

The generating function satisfies:
```
C(z) = exp(Σ(j≥1) z^j × C(z^j) / j)
```

### Sphere Embedding (Section 2.2) - 3D Implementation

When circles are embedded on a sphere surface instead of the plane, topologies that differ by a "flip transformation" become equivalent. This corresponds to **unrooted trees** (OEIS A000055).

**Otter's Formula**: t(n) = a(n) - b(n)
- Where a(n) is rooted trees
- b(n) accounts for bicentered (edge-rooted) trees
- b(n) = (1/2)[Σ a(k)×a(n-k) - a(n/2)] for even n

**Sphere cluster counts**:
- n=0: 1 cluster
- n=1: 1 cluster
- n=2: 1 cluster (2 planar → 1 sphere)
- n=3: 2 clusters (4 planar → 2 sphere)
- n=4: 3 clusters (9 planar → 3 sphere)
- n=5: 6 clusters (20 planar → 6 sphere)
- n=6: 11 clusters (48 planar → 11 sphere)

These sphere counts follow OEIS A000055 (unrooted/free trees).

### Matula Numbers and the Integer Partition Index

Each parentheses expression is the forest of children of the implicit root (the plane). Its Matula-Göbel number is the product of the primes indexed by the Matula numbers of those factors. The empty forest is 1, and a leaf factor `()` is the first prime, 2. The same product written with indices descending is the prime word: `(())()` is `p2p1` = 3 × 2 = 6.

The integer partition index is those same factors measured by how many circles they contain, written largest part first: `((()))()` is `[3+1]`. It is a partition of n, not of the Matula number.

Flip-equivalence clusters are sets of Matula numbers (the rooted representatives of one free tree). That classification is not the partition index:

| n | orthogonal (every cell size ≤ 1) | how the labels cross |
|---|----------------------------------|----------------------|
| 1 | yes | a single expression |
| 2 | yes | the one cluster holds both partitions |
| 3 | yes | `[3]` meets `{5,6}` and `{7,8}` |
| ≥ 4 | no | `[n]` meets every cluster; some cluster contains two expressions of partition `[n]` |

For 3 circles the two labels are orthogonal coordinates of the four expressions. For 4 circles they still cross — `[4]` meets all three clusters, and `[3+1]` meets two — but cluster `{12,13,14,17}` contains both `p7 = 17` and `p6 = 13`, two expressions of partition `[4]`. `python flip_transforms.py` prints the incidence for every Cn with n < 10.

### 4D Hypersphere Embedding

Separate spheres in a 3-sphere are counted by A000055 again, and so are their counterparts in every higher dimension. [SOLUTION.md](SOLUTION.md) explains why.

### One Pair Intersecting (Section 4)

Exactly one pair of circles crosses, at two points. The pair has three regions inside: the lens and two sides that can swap.

**Sequence |X_n|**: 0, 0, 1, 4, 15, 50, 162, 506, 1558, 4727, 14227... (the column of OEIS A261070 with two crossing points)

### Any Number of Pairs Intersecting (Section 4.4)

Any number of pairs may cross, as long as no circle crosses more than one other.

**Sequence |²X_n|**: 1, 1, 3, 8, 27, 90, 330, 1225, 4729, 18554, 74234...

### Triples Intersecting (Section 5)

Three circles can cross in six more ways, each with its own symmetry.

**Sequence |³X_n|**: 1, 1, 3, 14, 61, 296, 1561, 8479, 47390, 271327...

**Where this differs from the paper**: the printed table has 252, 1019, 4127, 17242, 74007 from five circles on. It agrees with the paper's recurrence up to four circles and falls below it after that. The tests list every arrangement of up to six circles without using the recurrence, and find 296 and 1561.

**OEIS A250001** (1, 1, 3, 14, 173, 16951) counts circles crossing in any way, so it includes clusters of four and more. For four circles, 173 = 61 + 112, where 112 is the number of clusters of four.

## Files in This Repository

### Core Implementation

- **`circle_topology.py`**: Main implementation
  - `rooted_trees(n)`: Computes OEIS A000081
  - `unrooted_trees(n)`: Computes OEIS A000055 using Otter's formula
  - `sphere_surface_clusters(n)`: Maps n circles to 3D sphere embeddings
  - `hypersphere_4d_clusters(n)`: The same count for spheres in a 3-sphere
  - `catalan_number(n)`: Computes Catalan numbers (for reference)
  - `non_intersecting_circles(n)`: Maps to rooted_trees(n+1)
  - `one_pair_intersects(n)`: Exactly one crossing pair, |X_n|
  - `pairs_may_intersect(n)`: Any number of separate crossing pairs, |²X_n|
  - `triples_may_intersect(n)`: Crossing clusters of two or three, |³X_n|
  - `CROSSINGS`: The kinds of cluster, each with the cycle index of its regions
  - Generating function coefficient computation

- **`flip_transforms.py`**: Flip transformation analysis
  - `generate_rooted_trees(n)`: Generates all rooted trees with n nodes as canonical parenthesis expressions (A000081)
  - `expr_to_tree()` / `tree_to_expr()`: Convert between expressions and tree structures
  - `re_root_at_path()` / `flip_top_level()`: Re-root trees to perform flip transformations
  - `find_flip_clusters()`: Groups topologies by flip equivalence
  - `matula_number(expr)`: Matula-Göbel number of the expression, including the implicit plane root (OEIS A061773)
  - `factor_size_partition(expr)`: Integer partition index, the descending sizes of the top-level factors
  - `format_flip_analysis(n)`: Cluster membership plus the crossing of Matula clusters and partition indices
  - Visualization utilities for understanding sphere embeddings

- **`generate_eps.py`**: EPS diagram generator (requires Graphviz)
  - Generates DOT files and EPS diagrams for C4-C9 flip transformation graphs
  - Usage: `python generate_eps.py [n ...]` (default: all of C4-C9; `1` through `9` covers every Cn with n < 10)

### Testing and Documentation

- **`test_circle_topology.py`**: Comprehensive test suite
  - Unit tests covering all major functions
  - Validation against known OEIS sequences (A000108, A000081, A000055)
  - Dimensional progression tests (1D→2D→3D→4D)
  - Recurrence relation tests
  - Crossing circles checked against the paper and a full listing
  - Numbers in the documents checked against the code
  - Otter's formula verification
  - Flip transformation cluster tests (C4-C9 verified against A000055)

- **`README.md`**: User documentation with examples

- **`EXPRESSIONS.md`**: Technical catalog of parentheses expressions for every Cn with n < 10
  - Form A: EPS/DOT generation counts (nodes, edges, rooted trees, clusters)
  - Form B: flip-equivalence cluster size summaries
  - Form C: cluster membership and every factor flip of the form `A (B)` → `(A) B`

- **`requirements.txt`**: No external dependencies (Python stdlib only)

## Key Algorithms Implemented

### 1. Rooted Trees (A000081)

```python
def rooted_trees(n: int) -> int:
    if n == 0: return 0
    if n == 1: return 1
    if n == 2: return 1
    
    result = 0
    for i in range(1, n):
        divisor_sum = 0
        remainder = n - i
        for d in range(1, remainder + 1):
            if remainder % d == 0:
                divisor_sum += d * rooted_trees(d)
        result += rooted_trees(i) * divisor_sum
    
    return result // (n - 1)
```

### 2. Unrooted Trees (A000055) - NEW

```python
def unrooted_trees(n: int) -> int:
    """Otter's formula for free/unrooted trees."""
    if n <= 2: return 1
    
    a_n = rooted_trees(n)
    
    # Correction term for bicentered trees
    correction = 0
    for k in range(n + 1):
        correction += rooted_trees(k) * rooted_trees(n - k)
    
    if n % 2 == 0:
        middle_term = rooted_trees(n // 2)
        correction -= middle_term
    
    correction = correction // 2
    return a_n - correction
```

### 3. Crossing Circles

The same three steps serve one circle, pairs and triples:
1. A piece is a circle round anything, or a cluster with anything in its regions
2. The fillings of a cluster are counted by its cycle index (Pólya)
3. An arrangement is any collection of pieces (Euler transform)

### 4. Triples Intersecting

Extends pairs with 6 new fundamental topologies:
1. RGB spot diagram (3 circles, all mutually intersecting)
2. Torn version (3 circles, pairwise intersecting, no common center)
3. Linear chain
4. Compressed chain
5. Shrunk center variation
6. Asymmetric bundle

Each has specific symmetry groups (C₂, S₃, etc.)

## Usage Examples

```python
from circle_topology import CircleTopology

# Non-intersecting circles
print(CircleTopology.non_intersecting_circles(5))  # Output: 20

# Pairs may intersect  
print(CircleTopology.pairs_may_intersect(5))  # Output: 90

# Triples may intersect
print(CircleTopology.triples_may_intersect(5))  # Output: 296

# Generate sequence
seq = CircleTopology.generate_sequence(10, 'none')
print(seq)  # [1, 1, 2, 4, 9, 20, 48, 115, 286, 719, 1842]
```

## Testing

Run the test suite:
```bash
python test_circle_topology.py
```

The tests validate:
- Correct rooted tree computation
- Catalan number accuracy
- Non-intersecting circle counts
- Pairs and triples intersection logic
- Sequence consistency
- Recurrence relations

## References

1. Mathar, R. J. (2016). "Topologically Distinct Sets of Non-intersecting Circles in the Plane." arXiv:1603.00077

2. OEIS Sequences:
   - A000081: Number of unlabeled rooted trees
   - A000108: Catalan numbers
   - A261070: Circles by number of crossing points (one pair: the column with two)
   - A250001: Circles crossing in any way
   - A002995: Plane trees (pairs of points on a loop)

3. Related combinatorics:
   - Dyck paths and nested parentheses
   - Cycle indices and P<C3><B3>lya enumeration theorem
   - Rooted forests and matching theory

## Future Work

Potential extensions:
- Complete flip transformation cluster analysis for arbitrary n
- Implement exact formulas from the paper's generating functions
- Visualization of circle arrangements
- Higher-order intersections (4+ circles)
- Computational verification of OEIS sequences for larger n

## License

GNU Affero General Public License v3.0 (AGPL-3.0)
