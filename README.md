# Shaft Deflection and Support Movement

[![tests](https://github.com/dr-modestagitonga/shaft-deflection-supports/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-modestagitonga/shaft-deflection-supports/actions/workflows/tests.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-7b1931.svg)](LICENSE)

**Shaft deflection by beam theory, with support movement separated from true bending.**

Students often measure a loaded shaft with dial gauges and find that it bends more than theory predicts. Part of that movement comes from the supports. This package predicts the deflection of uniform and stepped shafts and removes support movement, so the comparison with beam theory is fair.

![Result of the example](docs/figure.png)

## Install

```bash
git clone https://github.com/dr-modestagitonga/shaft-deflection-supports.git
cd shaft-deflection-supports
pip install -e ".[dev]"
```

Python 3.10 or later.

## Use

```python
from shaft_deflection import remove_support_movement, solve_shaft

x, rigid = solve_shaft([0, 250, 550, 800], [25, 35, 25], {400: 500}, supports=(0, 800))
x, soft = solve_shaft(
    [0, 250, 550, 800], [25, 35, 25], {400: 500}, (0, 800), support_stiffness=2000
)
corrected = remove_support_movement(x, soft, (0, 800), (soft[0], soft[-1]))
print(f"{soft.max():.3f} mm read, {corrected.max():.3f} mm of bending")
```

Run `python examples/demo.py` to redraw the figure. It prints:

```text
modulus used in the simulation: 207 GPa
from raw gauge readings:        185 GPa
after removing support movement: 207 GPa
```

## How it is checked

- Finite element results match the exact beam formula for loads at three positions.
- Swapping load and gauge positions gives the same deflection, as reciprocity requires.
- Removing support movement recovers the rigid-support result, and the correct modulus with it.

Run the checks with `pytest`.

## Limits

- Small deflections and linear elastic material only.
- Shear deflection is ignored, so short, thick shafts will bend slightly more than predicted.
- Two supports. The correction needs a gauge reading at each one.

## Background

This project relates to the shaft-deflection practical I redesigned for students at JKUAT. It is new code written in 2026 with simulated examples. It does not contain thesis code, plant records or research data.

## References

- Budynas, R. G. and Nisbett, J. K. *Shigley's Mechanical Engineering Design*. McGraw-Hill.

## Author

**Dr. Modesta Gitonga**, Senior Lecturer in Mechanical Engineering, JKUAT, Kenya
[ORCID](https://orcid.org/0009-0000-1687-0674) · [GitHub](https://github.com/dr-modestagitonga) · [LinkedIn](https://www.linkedin.com/in/dr-modesta-nkatha-b49b52457/)

Code, tests and documentation were prepared with help from Claude, an AI assistant by Anthropic. The author is responsible for the work.

To cite it, use the "Cite this repository" button on GitHub or [CITATION.cff](CITATION.cff). Released under the [MIT Licence](LICENSE).
