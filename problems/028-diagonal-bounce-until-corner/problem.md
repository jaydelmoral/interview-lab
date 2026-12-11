# Diagonal Bounce Until Corner

A laser sensor moves through a room modelled as a matrix of `rows × cols` cells. It starts at cell `(r, c)` and at every step moves one cell diagonally, in direction `dir`: `"UL"`, `"UR"`, `"DL"` or `"DR"` (U = up, D = down, L = left, R = right). If the next step would take it out of the matrix at the top or the bottom, it reverses its vertical component; if it would take it out at a side, it reverses the horizontal one. Every step in which it reverses something counts as a bounce, and in that same step it already moves with the new direction. The walk ends when it reaches any of the 4 corners.

Return how many bounces there were before reaching a corner, or -1 if it never reaches one.

Implement `int bouncesUntilCorner(int rows, int cols, int r, int c, String dir)` in class `Solution`. Target complexity: O(rows × cols).

```java
bouncesUntilCorner(3, 4, 1, 1, "DR")  // 3
bouncesUntilCorner(3, 3, 1, 0, "UR")  // -1
```
