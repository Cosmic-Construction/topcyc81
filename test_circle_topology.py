"""
Tests for the Circle Topology module.

This module tests the algorithms for counting topologically distinct
sets of circles with various intersection constraints.
"""

import re
import tempfile
import unittest
from functools import lru_cache
from itertools import product
from pathlib import Path

from circle_topology import CircleTopology


class TestCircleTopology(unittest.TestCase):
    """Test cases for CircleTopology class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.topology = CircleTopology()
    
    def test_rooted_trees(self):
        """Test that rooted trees are computed correctly (OEIS A000081)."""
        # First terms of A000081
        expected = [0, 1, 1, 2, 4, 9, 20, 48, 115, 286]
        for n, expected_value in enumerate(expected):
            with self.subTest(n=n):
                self.assertEqual(
                    CircleTopology.rooted_trees(n),
                    expected_value,
                    f"Rooted trees A000081({n}) should be {expected_value}"
                )
    
    def test_catalan_numbers(self):
        """Test that Catalan numbers are computed correctly."""
        # First 10 Catalan numbers
        expected = [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862]
        for n, expected_value in enumerate(expected):
            with self.subTest(n=n):
                self.assertEqual(
                    CircleTopology.catalan_number(n),
                    expected_value,
                    f"Catalan number C({n}) should be {expected_value}"
                )
    
    def test_non_intersecting_circles(self):
        """Test counting of non-intersecting circles (based on rooted trees)."""
        # Should equal rooted trees with n+1 nodes (A000081 shifted)
        # n circles -> A000081(n+1)
        expected = [1, 1, 2, 4, 9, 20, 48, 115, 286, 719]  # A000081 starting from n=1
        for n, expected_value in enumerate(expected):
            with self.subTest(n=n):
                self.assertEqual(
                    self.topology.non_intersecting_circles(n),
                    expected_value,
                    f"Non-intersecting circles for n={n} should be {expected_value}"
                )
    
    def test_pairs_may_intersect_base_cases(self):
        """Test base cases for pairs intersection."""
        self.assertEqual(self.topology.pairs_may_intersect(0), 1)
        self.assertEqual(self.topology.pairs_may_intersect(1), 1)
        # Two circles are apart, nested, or crossing
        self.assertEqual(self.topology.pairs_may_intersect(2), 3)
    
    def test_triples_may_intersect_base_cases(self):
        """Test base cases for triples intersection."""
        self.assertEqual(self.topology.triples_may_intersect(0), 1)
        self.assertEqual(self.topology.triples_may_intersect(1), 1)
        self.assertEqual(self.topology.triples_may_intersect(2), 3)
        # Three circles can cross in six ways that no pair shows
        self.assertEqual(self.topology.triples_may_intersect(3),
                         self.topology.pairs_may_intersect(3) + 6)
    
    def test_monotonic_increase_with_intersection_freedom(self):
        """Test that allowing more intersections increases or maintains count."""
        for n in range(1, 8):
            with self.subTest(n=n):
                non_int = self.topology.non_intersecting_circles(n)
                pairs = self.topology.pairs_may_intersect(n)
                triples = self.topology.triples_may_intersect(n)
                
                # More freedom should allow at least as many topologies
                self.assertGreaterEqual(pairs, non_int,
                    f"Pairs count should be >= non-intersecting for n={n}")
                self.assertGreaterEqual(triples, pairs,
                    f"Triples count should be >= pairs for n={n}")
    
    def test_generate_sequence(self):
        """Test sequence generation."""
        max_n = 5
        
        # Test non-intersecting sequence
        seq_none = self.topology.generate_sequence(max_n, 'none')
        self.assertEqual(len(seq_none), max_n + 1)
        self.assertEqual(seq_none[0], 1)
        self.assertEqual(seq_none[1], 1)
        self.assertEqual(seq_none[2], 2)
        
        # Test pairs sequence
        seq_pairs = self.topology.generate_sequence(max_n, 'pairs')
        self.assertEqual(len(seq_pairs), max_n + 1)
        
        # Test triples sequence
        seq_triples = self.topology.generate_sequence(max_n, 'triples')
        self.assertEqual(len(seq_triples), max_n + 1)
    
    def test_generate_sequence_invalid_type(self):
        """Test that invalid intersection type raises error."""
        with self.assertRaises(ValueError):
            self.topology.generate_sequence(5, 'invalid')
    
    def test_generating_function_coefficients(self):
        """Test generating function coefficient computation."""
        max_n = 5
        
        # Test non-intersecting
        gf = self.topology.generating_function_coefficients(max_n, 'none')
        self.assertEqual(len(gf), max_n + 1)
        self.assertEqual(gf[0], 1)
        self.assertEqual(gf[1], 1)
        self.assertEqual(gf[2], 2)
        
        # Test pairs
        gf_pairs = self.topology.generating_function_coefficients(max_n, 'pairs')
        self.assertEqual(len(gf_pairs), max_n + 1)
        
        # Test triples
        gf_triples = self.topology.generating_function_coefficients(max_n, 'triples')
        self.assertEqual(len(gf_triples), max_n + 1)
    
    def test_consistency_of_sequences(self):
        """Test that different methods produce consistent results."""
        for n in range(6):
            with self.subTest(n=n):
                # Direct call should match sequence generation
                direct_none = self.topology.non_intersecting_circles(n)
                seq_none = self.topology.generate_sequence(n, 'none')
                self.assertEqual(direct_none, seq_none[n])
                
                direct_pairs = self.topology.pairs_may_intersect(n)
                seq_pairs = self.topology.generate_sequence(n, 'pairs')
                self.assertEqual(direct_pairs, seq_pairs[n])
                
                direct_triples = self.topology.triples_may_intersect(n)
                seq_triples = self.topology.generate_sequence(n, 'triples')
                self.assertEqual(direct_triples, seq_triples[n])


class TestRecurrenceRelations(unittest.TestCase):
    """Test the recurrence relations used in the algorithms."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.topology = CircleTopology()
    
    def test_catalan_recurrence(self):
        """Test that Catalan numbers match known values."""
        # Known Catalan numbers for verification
        known_catalan = {
            0: 1, 1: 1, 2: 2, 3: 5, 4: 14, 5: 42, 6: 132, 7: 429,
            8: 1430, 9: 4862, 10: 16796
        }
        for n, expected in known_catalan.items():
            computed = self.topology.catalan_number(n)
            self.assertEqual(computed, expected,
                f"Catalan number C({n}) should be {expected}")
    
    def test_pairs_recurrence_structure(self):
        """Test that pairs intersection follows a valid recurrence."""
        # The function should produce increasing values with n (starting from n=2)
        values = [self.topology.pairs_may_intersect(n) for n in range(8)]
        for i in range(2, len(values)):
            self.assertGreater(values[i], values[i-1],
                f"Count should increase with n: n={i}")
    
    def test_triples_recurrence_structure(self):
        """Test that triples intersection follows a valid recurrence."""
        # The function should produce increasing values with n (starting from n=2)
        values = [self.topology.triples_may_intersect(n) for n in range(8)]
        for i in range(2, len(values)):
            self.assertGreater(values[i], values[i-1],
                f"Count should increase with n: n={i}")


class TestDimensionalProgression(unittest.TestCase):
    """Test the dimensional progression: 1D → 2D → 3D → 4D."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.topology = CircleTopology()
    
    def test_unrooted_trees_oeis_a000055(self):
        """Test that unrooted trees match OEIS A000055."""
        # First terms of A000055 (unrooted trees)
        expected = [1, 1, 1, 1, 2, 3, 6, 11, 23, 47, 106, 235]
        for n, expected_value in enumerate(expected):
            with self.subTest(n=n):
                self.assertEqual(
                    CircleTopology.unrooted_trees(n),
                    expected_value,
                    f"Unrooted trees A000055({n}) should be {expected_value}"
                )
    
    def test_sphere_surface_clusters(self):
        """Test sphere surface cluster counts (3D embedding)."""
        # Expected sphere clusters for n circles
        # These correspond to unrooted trees with n+1 nodes
        expected = [1, 1, 1, 2, 3, 6, 11, 23, 47, 106]
        for n, expected_value in enumerate(expected):
            with self.subTest(n=n):
                computed = self.topology.sphere_surface_clusters(n)
                self.assertEqual(
                    computed,
                    expected_value,
                    f"Sphere clusters for n={n} should be {expected_value}"
                )
    
    def test_hypersphere_counts_flip_clusters(self):
        """A 3-sphere has the same clusters as a sphere, listed one by one."""
        from flip_transforms import find_flip_clusters, generate_rooted_trees
        for n in range(9):
            with self.subTest(n=n):
                listed = find_flip_clusters(list(generate_rooted_trees(n + 1)))
                self.assertEqual(self.topology.hypersphere_4d_clusters(n), len(listed))

    def test_hypersphere_counts_free_trees_past_the_table(self):
        """Nothing is approximated for larger n (OEIS A000055)."""
        for n, expected in {10: 235, 11: 551, 12: 1301, 15: 19320}.items():
            with self.subTest(n=n):
                self.assertEqual(self.topology.hypersphere_4d_clusters(n), expected)

    def test_closed_line_still_has_order(self):
        """On a loop, pairs of points give plane trees (OEIS A002995), not free trees.

        SOLUTION.md uses this: order is lost by leaving one dimension, and the
        root by closing the space up. Here the root goes and the order stays.
        """
        def words(opens, closes):
            if opens == closes == 0:
                yield ''
            if opens:
                for rest in words(opens - 1, closes + 1):
                    yield '(' + rest
            if closes:
                for rest in words(opens, closes - 1):
                    yield ')' + rest

        def partners(word):
            """How far round the loop each point's partner lies."""
            waiting, away = [], [0] * len(word)
            for here, letter in enumerate(word):
                if letter == '(':
                    waiting.append(here)
                else:
                    there = waiting.pop()
                    away[there], away[here] = here - there, there - here
            return tuple(a % len(word) for a in away)

        for n, expected in enumerate([1, 1, 1, 2, 3, 6, 14, 34, 95]):
            with self.subTest(n=n):
                loops = {min(p[i:] + p[:i] for i in range(max(1, 2 * n)))
                         for p in map(partners, words(n, 0))}
                self.assertEqual(len(loops), expected)

    def test_dimensional_reduction_monotonic(self):
        """Test that leaving the line and closing the plane each reduce the count."""
        # Each higher dimension should have fewer or equal clusters
        for n in range(1, 10):
            with self.subTest(n=n):
                catalan = self.topology.catalan_number(n)
                planar = self.topology.non_intersecting_circles(n)
                sphere = self.topology.sphere_surface_clusters(n)
                hypersphere = self.topology.hypersphere_4d_clusters(n)
                
                # 1D ≥ 2D ≥ 3D = 4D
                self.assertGreaterEqual(catalan, planar,
                    f"Catalan should be ≥ planar for n={n}")
                self.assertGreaterEqual(planar, sphere,
                    f"Planar should be ≥ sphere for n={n}")
                self.assertEqual(sphere, hypersphere,
                    f"Sphere and hypersphere should agree for n={n}")
    
    def test_dimensional_progression_known_values(self):
        """Test known values in the dimensional progression table."""
        test_cases = [
            # n, catalan, planar, sphere (a hypersphere gives the same)
            (0, 1, 1, 1),
            (1, 1, 1, 1),
            (2, 2, 2, 1),
            (3, 5, 4, 2),
            (4, 14, 9, 3),
            (5, 42, 20, 6),
            (6, 132, 48, 11),
            (7, 429, 115, 23),
            (8, 1430, 286, 47),
            (9, 4862, 719, 106),
        ]
        
        for n, exp_cat, exp_planar, exp_sphere in test_cases:
            with self.subTest(n=n):
                self.assertEqual(self.topology.catalan_number(n), exp_cat)
                self.assertEqual(self.topology.non_intersecting_circles(n), exp_planar)
                self.assertEqual(self.topology.sphere_surface_clusters(n), exp_sphere)
                self.assertEqual(self.topology.hypersphere_4d_clusters(n), exp_sphere)
    
    def test_unrooted_from_rooted_formula(self):
        """Test Otter's formula relating unrooted to rooted trees."""
        # For small n, verify the relationship manually
        for n in range(1, 8):
            with self.subTest(n=n):
                unrooted = self.topology.unrooted_trees(n)
                # Unrooted count should be positive
                self.assertGreater(unrooted, 0)
                # Unrooted should be ≤ rooted
                rooted = self.topology.rooted_trees(n)
                self.assertLessEqual(unrooted, rooted,
                    f"Unrooted trees should be ≤ rooted trees for n={n}")


# The ways circles can cross in a cluster of at most three, for listing them one
# by one: how many circles, how many regions inside, and the swaps of regions
# that leave the picture the same. A lone circle is the first.
CROSSING_SHAPES = {
    'circle': (1, 1, []),
    'pair': (2, 3, [(1, 0, 2)]),
    'rgb spot': (3, 7, [(1, 2, 0, 4, 5, 3, 6), (1, 0, 2, 3, 5, 4, 6)]),
    'torn': (3, 7, [(1, 2, 0, 4, 5, 3, 6), (1, 0, 2, 3, 5, 4, 6)]),
    'chain': (3, 5, [(1, 0, 3, 2, 4)]),
    'compressed': (3, 7, [(1, 0, 3, 2, 4, 5, 6), (0, 1, 2, 3, 5, 4, 6)]),
    'shrunk': (3, 7, [(1, 0, 3, 2, 4, 5, 6), (0, 1, 2, 3, 5, 4, 6)]),
    'bundle': (3, 5, []),
}


def same_pictures(swaps, regions):
    """Every rearrangement of the regions that the swaps generate."""
    found = {tuple(range(regions))}
    fresh = list(found)
    while fresh:
        fresh = [new for old in fresh for swap in swaps
                 for new in [tuple(old[i] for i in swap)]
                 if new not in found and not found.add(new)]
    return found


def shares(n, regions):
    """Every way to share n circles among the regions."""
    if regions == 1:
        yield (n,)
        return
    for first in range(n + 1):
        for rest in shares(n - first, regions - 1):
            yield (first,) + rest


@lru_cache(maxsize=None)
def list_single(n, most):
    """List the arrangements of n circles that are one piece, side by side with nothing."""
    found = set()
    for shape, (circles, regions, swaps) in CROSSING_SHAPES.items():
        if circles > min(n, most):
            continue
        same = same_pictures(swaps, regions)
        for share in shares(n - circles, regions):
            for inside in product(*(list_arrangements(k, most) for k in share)):
                found.add((shape, min(tuple(inside[i] for i in s) for s in same)))
    return sorted(found)


@lru_cache(maxsize=None)
def list_arrangements(n, most):
    """List the arrangements of n circles in which at most `most` cross in a cluster."""
    if n == 0:
        return [()]
    return sorted({tuple(sorted(rest + (piece,)))
                   for k in range(1, n + 1)
                   for piece in list_single(k, most)
                   for rest in list_arrangements(n - k, most)})


class TestCrossingCircles(unittest.TestCase):
    """Check the counts of crossing circles against the paper and a full listing."""

    def test_pairs_match_the_paper(self):
        """Any number of separate pairs may cross: |2X_N| in the paper."""
        expected = [1, 1, 3, 8, 27, 90, 330, 1225, 4729, 18554, 74234, 300828]
        self.assertEqual(CircleTopology.generate_sequence(11, 'pairs'), expected)

    def test_one_pair_matches_the_paper(self):
        """Exactly one pair crosses: |X_N| in the paper, and column 1 of OEIS A261070."""
        expected = [0, 0, 1, 4, 15, 50, 162, 506, 1558, 4727, 14227, 42521]
        self.assertEqual([CircleTopology.one_pair_intersects(n) for n in range(12)], expected)

    def test_triples_match_the_paper_up_to_four(self):
        """|3X_N| as printed in the paper, where its table follows its recurrence."""
        self.assertEqual(CircleTopology.generate_sequence(4, 'triples'), [1, 1, 3, 14, 61])

    def test_triples_past_four(self):
        """The paper's recurrence gives these. Its printed table has 252, 1019, 4127."""
        self.assertEqual([CircleTopology.triples_may_intersect(n) for n in range(5, 10)],
                         [296, 1561, 8479, 47390, 271327])

    def test_triples_and_oeis_a250001(self):
        """All arrangements of four circles are ours plus the 112 linked fours."""
        all_arrangements = [1, 1, 3, 14, 173]
        linked_fours = 112
        for n in range(4):
            self.assertEqual(CircleTopology.triples_may_intersect(n), all_arrangements[n])
        self.assertEqual(CircleTopology.triples_may_intersect(4),
                         all_arrangements[4] - linked_fours)

    def test_counts_match_a_full_listing(self):
        """Draw up every arrangement one by one, without any formula, and count."""
        for count, most, top in ((CircleTopology.non_intersecting_circles, 1, 8),
                                 (CircleTopology.pairs_may_intersect, 2, 6),
                                 (CircleTopology.triples_may_intersect, 3, 6)):
            for n in range(top + 1):
                with self.subTest(most=most, n=n):
                    self.assertEqual(count(n), len(list_arrangements(n, most)))

    def test_one_pair_matches_a_full_listing(self):
        """Of the listed arrangements, keep those with a single crossing pair."""
        for n in range(7):
            with self.subTest(n=n):
                listed = [a for a in list_arrangements(n, 2) if str(a).count("'pair'") == 1]
                self.assertEqual(CircleTopology.one_pair_intersects(n), len(listed))


class TestDocumentedNumbers(unittest.TestCase):
    """The numbers in the documents are the ones the code returns."""

    FOLDER = Path(__file__).parent

    def test_commented_results(self):
        """`topology.count(5)  # Returns 20` has to be true wherever it is written."""
        call = re.compile(r'(?:topology|CircleTopology)\.(\w+)\((\d+)\)\)?\s+# (?:Returns|Output:)? ?(\d+)')
        for name, least in (('README.md', 6), ('IMPLEMENTATION.md', 3), ('SOLUTION.md', 4)):
            found = call.findall((self.FOLDER / name).read_text(encoding='utf-8'))
            self.assertGreaterEqual(len(found), least, name)
            for method, n, written in found:
                with self.subTest(file=name, method=method, n=n):
                    self.assertEqual(getattr(CircleTopology, method)(int(n)), int(written))

    def test_dimension_tables(self):
        """Each row of the four-column tables is line, plane, sphere, hypersphere."""
        row = re.compile(r'^\| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$', re.M)
        for name in ('README.md', 'SOLUTION.md'):
            rows = row.findall((self.FOLDER / name).read_text(encoding='utf-8'))
            self.assertEqual([int(r[0]) for r in rows], list(range(10)), name)
            for written in rows:
                n, *counts = map(int, written)
                with self.subTest(file=name, n=n):
                    self.assertEqual(counts, [CircleTopology.catalan_number(n),
                                              CircleTopology.non_intersecting_circles(n),
                                              CircleTopology.sphere_surface_clusters(n),
                                              CircleTopology.hypersphere_4d_clusters(n)])


class TestFlipTransformations(unittest.TestCase):
    """Test flip transformation and clustering (OEIS A000055 verification)."""
    
    def test_generate_rooted_trees(self):
        """Test that generate_rooted_trees produces correct counts (A000081)."""
        from flip_transforms import generate_rooted_trees
        
        # First terms of A000081
        expected = [0, 1, 1, 2, 4, 9, 20, 48, 115, 286]
        for n, expected_count in enumerate(expected):
            if n == 0:
                continue  # Skip n=0 (empty)
            with self.subTest(n=n):
                trees = generate_rooted_trees(n)
                self.assertEqual(
                    len(trees),
                    expected_count,
                    f"generate_rooted_trees({n}) should return {expected_count} trees"
                )
    
    def test_flip_clusters_c4(self):
        """Test C4 gives 3 clusters (9 rooted trees -> 3 free trees)."""
        from flip_transforms import generate_rooted_trees, find_flip_clusters
        exprs = list(generate_rooted_trees(5))  # 4 circles = 5 nodes
        clusters = find_flip_clusters(exprs)
        self.assertEqual(len(exprs), 9, "C4 should have 9 expressions")
        self.assertEqual(len(clusters), 3, "C4 should have 3 clusters")
    
    def test_flip_clusters_c5(self):
        """Test C5 gives 6 clusters (20 rooted trees -> 6 free trees)."""
        from flip_transforms import generate_rooted_trees, find_flip_clusters
        exprs = list(generate_rooted_trees(6))  # 5 circles = 6 nodes
        clusters = find_flip_clusters(exprs)
        self.assertEqual(len(exprs), 20, "C5 should have 20 expressions")
        self.assertEqual(len(clusters), 6, "C5 should have 6 clusters")
    
    def test_flip_clusters_c6(self):
        """Test C6 gives 11 clusters (48 rooted trees -> 11 free trees)."""
        from flip_transforms import generate_rooted_trees, find_flip_clusters
        exprs = list(generate_rooted_trees(7))  # 6 circles = 7 nodes
        clusters = find_flip_clusters(exprs)
        self.assertEqual(len(exprs), 48, "C6 should have 48 expressions")
        self.assertEqual(len(clusters), 11, "C6 should have 11 clusters")
    
    def test_flip_clusters_c7(self):
        """Test C7 gives 23 clusters (115 rooted trees -> 23 free trees)."""
        from flip_transforms import generate_rooted_trees, find_flip_clusters
        exprs = list(generate_rooted_trees(8))  # 7 circles = 8 nodes
        clusters = find_flip_clusters(exprs)
        self.assertEqual(len(exprs), 115, "C7 should have 115 expressions")
        self.assertEqual(len(clusters), 23, "C7 should have 23 clusters")
    
    def test_flip_clusters_c8(self):
        """Test C8 gives 47 clusters (286 rooted trees -> 47 free trees)."""
        from flip_transforms import generate_rooted_trees, find_flip_clusters
        exprs = list(generate_rooted_trees(9))  # 8 circles = 9 nodes
        clusters = find_flip_clusters(exprs)
        self.assertEqual(len(exprs), 286, "C8 should have 286 expressions")
        self.assertEqual(len(clusters), 47, "C8 should have 47 clusters")
    
    def test_flip_clusters_c9(self):
        """Test C9 gives 106 clusters (719 rooted trees -> 106 free trees)."""
        from flip_transforms import generate_rooted_trees, find_flip_clusters
        exprs = list(generate_rooted_trees(10))  # 9 circles = 10 nodes
        clusters = find_flip_clusters(exprs)
        self.assertEqual(len(exprs), 719, "C9 should have 719 expressions")
        self.assertEqual(len(clusters), 106, "C9 should have 106 clusters")
    
    def test_flip_clusters_match_unrooted_trees(self):
        """Test that cluster counts match OEIS A000055 for all n."""
        from flip_transforms import generate_rooted_trees, find_flip_clusters
        from circle_topology import CircleTopology
        
        for n in range(1, 10):
            with self.subTest(n=n):
                exprs = list(generate_rooted_trees(n + 1))
                clusters = find_flip_clusters(exprs)
                expected = CircleTopology.unrooted_trees(n + 1)
                self.assertEqual(
                    len(clusters),
                    expected,
                    f"C{n} should have {expected} clusters (A000055)"
                )


class TestCnExpressionDocs(unittest.TestCase):
    """EXPRESSIONS.md records forms A, B, and C for every Cn with n < 10."""

    DOC_PATH = Path(__file__).resolve().parent / 'EXPRESSIONS.md'
    ARXIV = Path(__file__).resolve().parent / 'arXiv-1603.00077v2'
    FLIP_RE = re.compile(
        r'^source=(.*?) \| factor=(\d+) \| A=(.*?) \| B=(.*?) \| '
        r'form=(.*?) \| image=(.*?)(?: \| fixed)?$'
    )

    @classmethod
    def setUpClass(cls):
        cls.doc = cls.DOC_PATH.read_text()
        cls.section_a = cls.doc.split('## A —', 1)[1].split('## B —', 1)[0]
        cls.section_b = cls.doc.split('## B —', 1)[1].split('## C —', 1)[0]

    @staticmethod
    def _section_c(doc, n):
        marker = f'### C{n}\n'
        start = doc.index(marker) + len(marker)
        rest = doc[start:]
        nxt = rest.find('\n### C')
        return rest if nxt == -1 else rest[:nxt]

    @staticmethod
    def _factors(expr):
        spans = []
        depth = 0
        start = 0
        for i, char in enumerate(expr):
            if char == '(':
                if depth == 0:
                    start = i
                depth += 1
            elif char == ')':
                depth -= 1
                if depth == 0:
                    spans.append(expr[start:i + 1])
        return spans

    @staticmethod
    def _dot_edges(text):
        edges = set()
        for line in text.splitlines():
            if ' -- ' not in line:
                continue
            left, right = line.split(' -- ', 1)
            src = left.strip().strip('"')
            dst = right.strip().rstrip(';').strip().strip('"')
            edges.add(tuple(sorted((src, dst))))
        return edges

    def test_forms_a_b_c_cover_every_cn_below_10(self):
        """Forms A, B, and C are present for each Cn with 1 <= n < 10."""
        self.assertIn('## A — EPS Diagram Generation', self.doc)
        self.assertIn('## B — Cluster Size Summaries', self.doc)
        self.assertIn('## C — Cluster Membership and Flips of the Form A (B)', self.doc)
        for n in range(1, 10):
            self.assertIn(f'### C{n}\n', self.doc)

    def test_paper_flip_examples(self):
        """The introductory table records the paper's A (B) examples."""
        self.assertIn(
            '| `()()()` | any `()` | `()()` | empty | `()()()` | `(()())` |',
            self.doc,
        )
        self.assertIn(
            '| `(())()` | the `()` factor | `(())` | empty | `(())()` | `((()))` |',
            self.doc,
        )

    def test_form_a_matches_generator_counts(self):
        """Form A lists the rooted, cluster, node, and edge counts."""
        from flip_transforms import analyze_flip_structure

        for n in range(1, 10):
            analysis = analyze_flip_structure(n)
            rooted = analysis['total_topologies']
            clusters = analysis['num_clusters']
            with self.subTest(n=n):
                self.assertIn(
                    f'  C{n}: {rooted} rooted trees, {clusters} clusters',
                    self.section_a,
                )
                dot_text = (self.ARXIV / f'C{n}.dot').read_text()
                edges = len(self._dot_edges(dot_text))
                self.assertIn(
                    f'  Generated C{n}.dot: {rooted} nodes, {edges} edges',
                    self.section_a,
                )
                self.assertIn(
                    f'| C{n} | {rooted} | {clusters} | {rooted} | {edges} |',
                    self.doc,
                )

    def test_form_b_cluster_sizes(self):
        """Form B repeats the descending cluster-size summaries."""
        from flip_transforms import analyze_flip_structure

        for n in range(1, 10):
            analysis = analyze_flip_structure(n)
            with self.subTest(n=n):
                self.assertIn(
                    f'Flip Transformation Analysis for {n} circles',
                    self.section_b,
                )
                self.assertIn(
                    f"Total topologies: {analysis['total_topologies']}",
                    self.section_b,
                )
                self.assertIn(
                    f"Number of flip-equivalence clusters: {analysis['num_clusters']}",
                    self.section_b,
                )
                self.assertIn(
                    f"Cluster sizes: {analysis['cluster_sizes']}",
                    self.section_b,
                )

    def test_form_c_membership_and_a_b_flips(self):
        """Form C lists every expression and every factor flip A (B) -> (A) B."""
        from flip_transforms import (
            analyze_flip_structure,
            expr_to_tree,
            flip_top_level,
            generate_rooted_trees,
            tree_to_expr,
        )

        for n in range(1, 10):
            section = self._section_c(self.doc, n)
            analysis = analyze_flip_structure(n)
            expressions = list(generate_rooted_trees(n + 1))
            with self.subTest(n=n):
                self.assertIn(
                    f"Cluster sizes: {analysis['cluster_sizes']}",
                    section,
                )
                listed = []
                for line in section.splitlines():
                    if line.startswith('    ') and line.endswith(' factors]'):
                        expr = line.strip().split(' [', 1)[0]
                        factors = len(expr_to_tree(expr))
                        self.assertEqual(line, f'    {expr} [{factors} factors]')
                        listed.append(expr)
                self.assertEqual(sorted(listed), sorted(expressions))

                seen = {}
                undirected = set()
                for line in section.splitlines():
                    if not line.startswith('source='):
                        continue
                    match = self.FLIP_RE.match(line)
                    self.assertIsNotNone(match, f'unparsed flip line: {line}')
                    source, factor_s, a_part, b_part, form, image = match.groups()
                    factor = int(factor_s)
                    facs = self._factors(source)
                    self.assertEqual(''.join(facs[:factor - 1] + facs[factor:]), a_part)
                    self.assertEqual(facs[factor - 1][1:-1], b_part)
                    self.assertEqual(form, f'{a_part}({b_part})')
                    expected = tree_to_expr(expr_to_tree(f'({a_part}){b_part}'))
                    self.assertEqual(image, expected)
                    self.assertIn(image, flip_top_level(source))
                    fixed = line.endswith(' | fixed')
                    self.assertEqual(fixed, image == source)
                    seen.setdefault(source, set()).add(factor)
                    if not fixed:
                        undirected.add(tuple(sorted((source, image))))

                for expr in expressions:
                    self.assertEqual(
                        seen.get(expr),
                        set(range(1, len(self._factors(expr)) + 1)),
                        f'missing factor flips for {expr}',
                    )
                dot_edges = self._dot_edges((self.ARXIV / f'C{n}.dot').read_text())
                self.assertEqual(undirected, dot_edges)

    def test_dot_files_match_generator_for_n_below_10(self):
        """Committed DOT graphs for C1-C9 match generate_dot_file."""
        from generate_eps import generate_dot_file

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for n in range(1, 10):
                generated = tmp_path / f'C{n}.dot'
                generate_dot_file(n, generated)
                committed = self.ARXIV / f'C{n}.dot'
                with self.subTest(n=n):
                    self.assertTrue(committed.is_file(), f'C{n}.dot missing')
                    self.assertTrue((self.ARXIV / f'C{n}.eps').is_file())
                    self.assertEqual(committed.read_text(), generated.read_text())


class TestMatulaNumbers(unittest.TestCase):
    """Matula-Göbel numbers and their crossing of the integer partition index."""

    # OEIS A061773 rows: Matula-Göbel numbers of rooted trees with n nodes.
    A061773 = {
        1: [1],
        2: [2],
        3: [3, 4],
        4: [5, 6, 7, 8],
        5: [9, 10, 11, 12, 13, 14, 16, 17, 19],
        6: [15, 18, 20, 21, 22, 23, 24, 26, 28, 29, 31, 32, 34, 37, 38, 41, 43, 53, 59, 67],
    }

    # Labels annotated on the Cn catalog: partition index, prime word, Matula number.
    ISSUE_LABELS = {
        '((()))': ('[3]', 'p3', 5),
        '(())()': ('[2+1]', 'p2p1', 6),
        '(()())': ('[3]', 'p4', 7),
        '()()()': ('[1+1+1]', 'p1p1p1', 8),
        '(((())))': ('[4]', 'p5', 11),
        '((()))()': ('[3+1]', 'p3p1', 10),
        '(())(())': ('[2+2]', 'p2p2', 9),
        '((()()))': ('[4]', 'p7', 17),
        '((())())': ('[4]', 'p6', 13),
        '(()())()': ('[3+1]', 'p4p1', 14),
        '(())()()': ('[2+1+1]', 'p2p1p1', 12),
        '(()()())': ('[4]', 'p8', 19),
        '()()()()': ('[1+1+1+1]', 'p1p1p1p1', 16),
    }

    def test_nth_prime(self):
        """The prime map used by the Matula encoding is 1-based."""
        from flip_transforms import nth_prime

        self.assertEqual(
            [nth_prime(k) for k in (1, 2, 3, 4, 5, 6, 8, 11, 31)],
            [2, 3, 5, 7, 11, 13, 19, 31, 127],
        )
        with self.assertRaises(ValueError):
            nth_prime(0)

    def test_issue_expression_labels(self):
        """C3 and C4 expressions carry the annotated partition and Matula labels."""
        from flip_transforms import (
            factor_matula_indices,
            factor_size_partition,
            format_partition,
            format_prime_product,
            matula_number,
        )

        for expr, (partition, prime_word, number) in self.ISSUE_LABELS.items():
            with self.subTest(expr=expr):
                self.assertEqual(format_partition(factor_size_partition(expr)), partition)
                self.assertEqual(format_prime_product(factor_matula_indices(expr)), prime_word)
                self.assertEqual(matula_number(expr), number)

    def test_c3_and_c4_cluster_matula_sets(self):
        """Flip clusters are the sets of Matula numbers shown for C3 and C4."""
        from flip_transforms import find_flip_clusters, format_matula_set, generate_rooted_trees

        c3 = find_flip_clusters(list(generate_rooted_trees(4)))
        self.assertEqual([format_matula_set(cluster) for cluster in c3], ['{5,6}', '{7,8}'])

        c4 = find_flip_clusters(list(generate_rooted_trees(5)))
        self.assertEqual(
            [format_matula_set(cluster) for cluster in c4],
            ['{9,10,11}', '{12,13,14,17}', '{16,19}'],
        )

    def test_oeis_a061773(self):
        """Expressions for n circles are the Matula numbers of trees on n+1 nodes."""
        from flip_transforms import generate_rooted_trees, matula_number

        for nodes, expected in self.A061773.items():
            with self.subTest(nodes=nodes):
                numbers = sorted(matula_number(expr) for expr in generate_rooted_trees(nodes))
                self.assertEqual(numbers, expected)

    def test_prime_word_and_partition_invariants(self):
        """The prime word multiplies to the Matula number, and the parts sum to n."""
        from flip_transforms import (
            factor_matula_indices,
            factor_size_partition,
            generate_rooted_trees,
            matula_number,
            nth_prime,
        )

        for n in range(1, 8):
            numbers = []
            for expr in generate_rooted_trees(n + 1):
                indices = factor_matula_indices(expr)
                product = 1
                for index in indices:
                    product *= nth_prime(index)
                self.assertEqual(product, matula_number(expr))
                self.assertEqual(sum(factor_size_partition(expr)), n)
                numbers.append(product)
            self.assertEqual(len(numbers), len(set(numbers)))

    def test_factor_order_does_not_change_matula_number(self):
        """Commuting factors keep the Matula number and the canonical prime word."""
        from flip_transforms import factor_matula_indices, matula_number

        self.assertEqual(matula_number('()(())'), matula_number('(())()'))
        self.assertEqual(factor_matula_indices('()(())'), (2, 1))
        self.assertEqual(matula_number(''), 1)

    def test_analysis_shows_clusters_against_partition_index(self):
        """The report shows Matula clusters orthogonal or transverse to the partition index."""
        from flip_transforms import format_flip_analysis

        c3 = format_flip_analysis(3)
        self.assertIn('  Cluster 1 (size 2): {5,6}', c3)
        self.assertIn('    ((())) [1 factors]: [3] : p3 = 5', c3)
        self.assertIn('    (())() [2 factors]: [2+1] : p2p1 = 6', c3)
        self.assertIn('  Cluster 2 (size 2): {7,8}', c3)
        self.assertIn('    (()()) [1 factors]: [3] : p4 = 7', c3)
        self.assertIn('    ()()() [3 factors]: [1+1+1] : p1p1p1 = 8', c3)
        self.assertIn('Partition index [3] meets 2 Matula clusters: {5,6}, {7,8}', c3)
        self.assertIn(
            'The Matula numbers form clusters orthogonal to the integer partition index.',
            c3,
        )
        self.assertIn('Total topologies: 4', c3)
        self.assertIn('Cluster sizes: [2, 2]', c3)

        c4 = format_flip_analysis(4)
        self.assertIn('    (((()))) [1 factors]: [4] : p5 = 11', c4)
        self.assertIn('    ((()))() [2 factors]: [3+1] : p3p1 = 10', c4)
        self.assertIn('    (())(()) [2 factors]: [2+2] : p2p2 = 9', c4)
        self.assertIn('    ((()())) [1 factors]: [4] : p7 = 17', c4)
        self.assertIn('    ((())()) [1 factors]: [4] : p6 = 13', c4)
        self.assertIn('    (()())() [2 factors]: [3+1] : p4p1 = 14', c4)
        self.assertIn('    (())()() [3 factors]: [2+1+1] : p2p1p1 = 12', c4)
        self.assertIn('    (()()()) [1 factors]: [4] : p8 = 19', c4)
        self.assertIn('    ()()()() [4 factors]: [1+1+1+1] : p1p1p1p1 = 16', c4)
        self.assertIn(
            'Partition index [4] meets 3 Matula clusters: {9,10,11}, {12,13,14,17}, {16,19}',
            c4,
        )
        self.assertIn(
            'Partition index [3+1] meets 2 Matula clusters: {9,10,11}, {12,13,14,17}',
            c4,
        )
        self.assertIn(
            'Cell larger than 1: partition [4] ∩ {12,13,14,17} has 2 expressions (p7 = 17, p6 = 13).',
            c4,
        )
        self.assertIn('2 partition indices meet more than one cluster', c4)
        self.assertIn('not orthogonal to it', c4)
        self.assertIn('Cluster sizes: [4, 3, 2]', c4)

    def test_crossing_pattern_for_every_cn_below_10(self):
        """Partition [n] meets every cluster; orthogonality holds only for n < 4."""
        from flip_transforms import format_flip_analysis

        for n in range(1, 10):
            report = format_flip_analysis(n)
            with self.subTest(n=n):
                self.assertIn(f'Partition index [{n}] meets every Matula cluster.', report)
                if n < 4:
                    self.assertIn(
                        'The Matula numbers form clusters orthogonal to the integer partition index.',
                        report,
                    )
                else:
                    self.assertIn('not orthogonal to it', report)
                if n >= 3:
                    self.assertIn('transverse to the integer partition index', report)


def run_tests():
    """Run all tests."""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
