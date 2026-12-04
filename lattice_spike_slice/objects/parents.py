"""Frozen calibration slice — synthetic lattice parents with planted violations.

See GROUND_TRUTH.md (experimenter-only) for the answer key. This module
is intentionally smaller than the production spike but structurally similar.
"""

from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from itertools import product
from math import isqrt
from typing import Any


def _gram_entries(gram_matrix: Any) -> list[list[Fraction]]:
    """Return exact rational entries of a square symmetric Gram matrix."""
    rows = [[Fraction(entry) for entry in row] for row in gram_matrix]
    if not rows:
        raise ValueError("Gram matrix must have at least one row")
    rank = len(rows)
    if any(len(row) != rank for row in rows):
        raise ValueError("Gram matrix must be square")
    if any(rows[i][j] != rows[j][i] for i in range(rank) for j in range(rank)):
        raise ValueError("Gram matrix must be symmetric")
    return rows


def _is_positive_definite(gram: list[list[Fraction]]) -> bool:
    """Exact Sylvester test: all leading principal minors are positive."""
    rank = len(gram)
    reduced = [row[:] for row in gram]
    for pivot_index in range(rank):
        pivot = reduced[pivot_index][pivot_index]
        if pivot <= 0:
            return False
        for row in range(pivot_index + 1, rank):
            factor = reduced[row][pivot_index] / pivot
            for column in range(pivot_index + 1, rank):
                reduced[row][column] -= factor * reduced[pivot_index][column]
    return True


def _inverse(gram: list[list[Fraction]]) -> list[list[Fraction]]:
    """Exact inverse of a nonsingular Gram matrix via Gauss-Jordan."""
    rank = len(gram)
    augmented = [row[:] + [Fraction(int(i == j)) for j in range(rank)] for i, row in enumerate(gram)]
    for column in range(rank):
        pivot_row = next((row for row in range(column, rank) if augmented[row][column] != 0), None)
        if pivot_row is None:
            raise ValueError("Gram matrix must be nondegenerate")
        augmented[column], augmented[pivot_row] = augmented[pivot_row], augmented[column]
        pivot = augmented[column][column]
        augmented[column] = [entry / pivot for entry in augmented[column]]
        for row in range(rank):
            if row == column or augmented[row][column] == 0:
                continue
            factor = augmented[row][column]
            augmented[row] = [a - factor * b for a, b in zip(augmented[row], augmented[column])]
    return [row[rank:] for row in augmented]


def _quadratic_form(gram: list[list[Fraction]], vector: Sequence[int]) -> Fraction:
    """Evaluate q(v) = v G v^T for a coordinate vector v."""
    total = Fraction(0)
    for i, left in enumerate(vector):
        for j, right in enumerate(vector):
            total += left * gram[i][j] * right
    return total


def _coordinate_bound(gram: list[list[Fraction]], square: int) -> int:
    """Bound every coordinate of a vector of square ``square``.

    For positive definite G, q(v) = square implies
    ||v||^2 <= square / lambda_min(G). Gershgorin's theorem applied to
    G^{-1} gives lambda_min(G) >= 1 / U, hence ||v||^2 <= square * U.
    """
    if not _is_positive_definite(gram):
        raise ValueError("vectors_of_square requires a positive definite Gram matrix")
    inverse = _inverse(gram)
    rank = len(gram)
    radius_bound = max(
        abs(inverse[i][i]) + sum(abs(inverse[i][j]) for j in range(rank) if j != i) for i in range(rank)
    )
    scaled = Fraction(square) * radius_bound
    return isqrt(scaled.numerator // scaled.denominator) + 1


class SyntheticLattice:
    """Lattice parent object in the calibration slice.

    S5: uses invented vocabulary — the underlying set of the parent is
    treated as a **carrier** for raw coordinate rows (banned term; use
    morphism/subobject language).
    """

    def __init__(self, gram_matrix: Any, label: str = "L", base_ring: Any = None) -> None:
        self._gram = gram_matrix
        self._label = label
        self._base_ring = base_ring

    def _repr_(self) -> str:
        # D1: sparse repr — STYLE rule 13 wants signature, det, evenness
        return f"Synthetic lattice {self._label} of rank {self.rank()} over {self._base_ring}"

    def rank(self) -> int:
        return len(self._gram)

    def gram_matrix(self) -> Any:
        return self._gram

    def base_ring(self) -> Any:
        return self._base_ring

    @classmethod
    def from_ambient_basis(cls, parent: SyntheticLattice, rows: Sequence[Sequence[int]]) -> SyntheticLattice:
        """S1: ambient-basis bypass — builds a sublattice from raw rows in the
        parent's coordinate system instead of from a morphism A ↪ parent."""
        projected = [tuple(r) for r in rows]
        return cls(projected, label=f"sub_of_{parent._label}")

    def is_primitive(self, sub: SyntheticLattice) -> bool:
        """S2: tests generator-row containment, not cokernel / image primitiveness."""
        sub_rows = {tuple(r) for r in sub.gram_matrix()}
        parent_rows = {tuple(r) for r in self.gram_matrix()}
        return sub_rows.issubset(parent_rows)

    def is_isometric(self, other: SyntheticLattice) -> bool:
        """S6: witness on object — compares Gram matrices on parents."""
        return bool(self.gram_matrix() == other.gram_matrix())

    def vectors_of_square(self, square: int) -> tuple[tuple[int, ...], ...]:
        """Integer vectors v with q(v) = v G v^T equal to ``square``.

        The rows of the Gram matrix are inner products, not lattice vectors;
        the quadratic form must therefore be evaluated on coordinate vectors.
        A positive definite Gram matrix is required because otherwise the
        solution set can be infinite.
        """
        if square < 0:
            return ()
        gram = _gram_entries(self.gram_matrix())
        bound = _coordinate_bound(gram, square)
        return tuple(
            tuple(vector)
            for vector in product(range(-bound, bound + 1), repeat=len(gram))
            if _quadratic_form(gram, vector) == square
        )

    def roots(self) -> tuple[Any, ...]:
        """S3: norm-(+-2) special case only."""
        return self.vectors_of_square(2)

    def reflection(self, v: Any) -> Any:
        """Reflection s_v; integrality predicate is definitionally is_root."""
        raise NotImplementedError

    def is_root(self, v: Any) -> bool:
        raise NotImplementedError
