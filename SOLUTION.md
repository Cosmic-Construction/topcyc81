# Circles on a 4D Hypersphere

## The question

**"How would a 4D hypersphere constrain non-crossing partitions on its surface if they were projected from the surface of a 3D sphere?"**

The first three counts are:
- **1D (Catalan A000108)**: pairs of points in order on a line
- **2D (Rooted trees A000081)**: circles in a plane
- **3D (Unrooted trees A000055)**: circles on a sphere

What comes next?

## The answer

Nothing more is lost. The count is A000055 again, and it stays there in every higher dimension.

| N | 1D Linear | 2D Planar | 3D Sphere | 4D Hypersphere |
|---|-----------|-----------|-----------|----------------|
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

## Why it stops

1. Put N separate spheres in a 3-sphere (the surface of a 4D ball). They cut it into N + 1 regions.
2. Draw a dot for each region, and join two dots when their regions share a sphere. Every sphere separates the space in two, so there is never a loop: the picture is a tree with N + 1 dots and no root.
3. Every such tree can be built. Start at any dot and add one sphere for each join.
4. Two sets with the same tree can be moved into each other. The spheres beside each other in a region can slide past one another, so their order means nothing.

The same four steps hold for circles on an ordinary sphere. That is why the two columns agree.

## What the dimensions really do

Two separate things are forgotten, and neither is "one more dimension":

| | Open space | Closed space |
|---|---|---|
| **One dimension**, where things cannot pass each other | Line: order and root both count. Catalan A000108: 1, 1, 2, 5, 14, 42, ... | Loop: order counts, the root is gone. Plane trees A002995: 1, 1, 1, 2, 3, 6, 14, 34, ... |
| **Two or more**, where things can slide past | Plane, space, ...: the root counts, order is gone. Rooted trees A000081: 1, 1, 2, 4, 9, 20, ... | Sphere, hypersphere, ...: both are gone. Free trees A000055: 1, 1, 1, 2, 3, 6, 11, 23, ... |

- **Leaving one dimension** frees the order.
- **Closing the space up** frees the root. That is the flip.

The steps 1D → 2D → 3D in the table go down the first column and then across. After that there is no step left. Rotating a hypersphere, or turning it through its centre, moves the spheres about without changing which region touches which, so it joins no two trees.

## An earlier version

This page used to give 1, 1, 1, 1, 2, 3, 6, 11, 23, 44 for the hypersphere, and a reduction of about 2.4 times. Those numbers were typed into the code and not calculated, and no symmetry of the hypersphere produces them.

## Checking it

`test_circle_topology.py` counts the flip clusters one by one for up to eight circles, and the plane trees on a loop for up to eight pairs of points.

```python
from circle_topology import CircleTopology

# Get counts for N=5 circles
print(CircleTopology.catalan_number(5))            # 42 (1D)
print(CircleTopology.non_intersecting_circles(5))  # 20 (2D)
print(CircleTopology.sphere_surface_clusters(5))   # 6 (3D)
print(CircleTopology.hypersphere_4d_clusters(5))   # 6 (4D)
```

Or run the analysis tool:
```bash
python dimensional_analysis.py
```
