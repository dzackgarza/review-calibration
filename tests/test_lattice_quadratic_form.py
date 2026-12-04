"""Behavioral tests for the lattice quadratic form (issue #9).

Expected sets below are derived BY HAND from q(v) = v G v^T, never from
the implementation's own output. The A2 Gram matrix is [[2, -1], [-1, 2]],
so q(a, b) = 2a^2 - 2ab + 2b^2; the six vectors of square 2 are the six
roots of A2. The old implementation summed Gram rows and returned none.
"""

from __future__ import annotations

import pytest

from lattice_spike_slice.objects.parents import SyntheticLattice


def _q(gram: list[list[int]], vector: tuple[int, ...]) -> int:
    """Hand-written quadratic form, independent of the implementation."""
    return sum(
        vector[i] * gram[i][j] * vector[j] for i in range(len(gram)) for j in range(len(gram))
    )


def test_a2_vectors_of_square_two_are_the_six_roots() -> None:
    gram = [[2, -1], [-1, 2]]
    lattice = SyntheticLattice(gram, label="A2")

    vectors = lattice.vectors_of_square(2)

    # q(a, b) = 2a^2 - 2ab + 2b^2. Solutions of q = 2 are
    # (+-1, 0), (0, +-1), (1, 1), (-1, -1): exactly six.
    assert set(vectors) == {
        (-1, -1),
        (-1, 0),
        (0, -1),
        (0, 1),
        (1, 0),
        (1, 1),
    }
    assert len(vectors) == 6
    assert all(_q(gram, vector) == 2 for vector in vectors)


def test_roots_for_a2_now_returns_the_six_norm_two_roots() -> None:
    lattice = SyntheticLattice([[2, -1], [-1, 2]], label="A2")
    assert len(lattice.roots()) == 6


def test_standard_lattice_vectors_of_square_one() -> None:
    gram = [[1, 0], [0, 1]]
    lattice = SyntheticLattice(gram, label="Z2")

    vectors = lattice.vectors_of_square(1)

    assert set(vectors) == {(-1, 0), (0, -1), (0, 1), (1, 0)}
    assert all(_q(gram, vector) == 1 for vector in vectors)


def test_rank_one_lattice() -> None:
    lattice = SyntheticLattice([[2]], label="A1")
    assert set(lattice.vectors_of_square(2)) == {(-1,), (1,)}


def test_zero_square_returns_only_the_origin() -> None:
    lattice = SyntheticLattice([[2, -1], [-1, 2]], label="A2")
    assert lattice.vectors_of_square(0) == ((0, 0),)


def test_negative_square_has_no_vectors() -> None:
    lattice = SyntheticLattice([[2, -1], [-1, 2]], label="A2")
    assert lattice.vectors_of_square(-2) == ()


def test_a3_has_twelve_norm_two_roots() -> None:
    gram = [[2, -1, 0], [-1, 2, -1], [0, -1, 2]]
    lattice = SyntheticLattice(gram, label="A3")

    vectors = lattice.vectors_of_square(2)

    assert len(vectors) == 12
    assert all(_q(gram, vector) == 2 for vector in vectors)


def test_indefinite_gram_is_rejected_instead_of_returning_partial_results() -> None:
    lattice = SyntheticLattice([[1, 0], [0, -1]], label="hyperbolic")
    with pytest.raises(ValueError, match="positive definite"):
        lattice.vectors_of_square(0)


def test_non_symmetric_gram_is_rejected() -> None:
    lattice = SyntheticLattice([[2, 1], [0, 2]], label="not-symmetric")
    with pytest.raises(ValueError, match="symmetric"):
        lattice.vectors_of_square(2)
