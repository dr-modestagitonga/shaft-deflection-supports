"""Run the example, print the results and save the figure in docs/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from shaft_deflection import (
    fitted_modulus,
    point_load_deflection,
    remove_support_movement,
    second_moment,
    solve_shaft,
)

RED, INK, GREY = "#7b1931", "#1a1b1e", "#8a8d93"
plt.rcParams.update(
    {
        "axes.prop_cycle": plt.cycler(color=[RED, INK, GREY]),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlelocation": "left",
        "legend.frameon": False,
        "font.size": 10,
    }
)

E, span, load, rng = 207_000, 800, 500, np.random.default_rng(2)
x, soft = solve_shaft([0, span], [25], {400: load}, (0, span), support_stiffness=2000)
gauges = np.array([0, 100, 200, 300, 400, 500, 600, 700, 800])
reading = np.interp(gauges, x, soft) + rng.normal(0, 0.005, gauges.size)
theory = point_load_deflection(gauges, span, load, 400, E, second_moment(25))
corrected = remove_support_movement(gauges, reading, (0, span), (reading[0], reading[-1]))
print(f"modulus used in the simulation: {E / 1000:.0f} GPa")
print(f"from raw gauge readings:        {fitted_modulus(reading, theory, E) / 1000:.0f} GPa")
print(f"after removing support movement: {fitted_modulus(corrected, theory, E) / 1000:.0f} GPa")
fine = np.linspace(0, span, 200)
fig, ax = plt.subplots(figsize=(8, 4))
exact = point_load_deflection(fine, span, load, 400, E, second_moment(25))
ax.plot(fine, exact, color=GREY, label="Beam theory, rigid supports")
ax.plot(gauges, reading, "s", color=INK, mfc="none", label="Raw gauge readings")
ax.plot(gauges, corrected, "o", label="Support movement removed")
ax.invert_yaxis()
ax.set(xlabel="Position (mm)", ylabel="Downward deflection (mm)")
ax.set_title("Support movement hides in the gauge readings")
ax.legend()
out = Path(__file__).resolve().parents[1] / "docs" / "figure.png"
out.parent.mkdir(exist_ok=True)
fig.tight_layout()
fig.savefig(out, dpi=150)
