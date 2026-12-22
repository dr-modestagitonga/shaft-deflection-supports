import numpy as np
import pytest

from shaft_deflection import (
    fitted_modulus,
    point_load_deflection,
    remove_support_movement,
    second_moment,
    solve_shaft,
)

E, SPAN, D = 207_000, 800, 25


def test_exact_formula_at_mid_span():
    y = point_load_deflection(400, SPAN, 500, 400, E, second_moment(D))
    assert y == pytest.approx(500 * SPAN**3 / (48 * E * second_moment(D)))


@pytest.mark.parametrize("at", [150, 400, 610])
def test_finite_elements_match_the_exact_formula(at):
    x, y = solve_shaft([0, SPAN], [D], {at: 500}, (0, SPAN))
    exact = point_load_deflection(x, SPAN, 500, at, E, second_moment(D))
    assert y == pytest.approx(exact, abs=1e-7)


def test_stepped_shaft_lies_between_its_two_uniform_limits():
    peak = lambda ends, d: solve_shaft(ends, d, {400: 500}, (0, SPAN))[1].max()  # noqa: E731
    stepped = peak([0, 250, 550, SPAN], [25, 35, 25])
    assert peak([0, SPAN], [35]) < stepped < peak([0, SPAN], [25])


def test_reciprocity():
    ends, d = [0, 300, SPAN], [25, 32]
    x1, y1 = solve_shaft(ends, d, {200: 100, 600: 0}, (0, SPAN))
    x2, y2 = solve_shaft(ends, d, {600: 100, 200: 0}, (0, SPAN))
    assert np.interp(600, x1, y1) == pytest.approx(np.interp(200, x2, y2), rel=1e-6)


def test_removing_movement_recovers_pure_bending():
    loads, k = {300: 500}, 4000
    x, soft = solve_shaft([0, SPAN], [D], loads, (0, SPAN), support_stiffness=k)
    _, rigid = solve_shaft([0, SPAN], [D], loads, (0, SPAN))
    assert soft[0] == pytest.approx(500 * 500 / 800 / k)
    corrected = remove_support_movement(x, soft, (0, SPAN), (soft[0], soft[-1]))
    assert corrected == pytest.approx(rigid, abs=1e-8)


def test_modulus_is_wrong_until_supports_are_corrected():
    x, soft = solve_shaft([0, SPAN], [D], {400: 500}, (0, SPAN), support_stiffness=2000)
    exact = point_load_deflection(x, SPAN, 500, 400, E, second_moment(D))
    corrected = remove_support_movement(x, soft, (0, SPAN), (soft[0], soft[-1]))
    assert fitted_modulus(soft, exact, E) < 0.98 * E
    assert fitted_modulus(corrected, exact, E) == pytest.approx(E, rel=1e-6)


def test_bad_layouts_are_refused():
    with pytest.raises(ValueError):
        solve_shaft([0, 100], [20, 30], {50: 1}, (0, 100))
    with pytest.raises(ValueError):
        solve_shaft([0, 100], [20], {150: 1}, (0, 100))
    with pytest.raises(ValueError):
        point_load_deflection(10, 100, 5, 100, E, 1)
