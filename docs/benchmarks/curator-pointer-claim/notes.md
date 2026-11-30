# Renderer notes

- **N1.** Cloth colors blend toward canvas by 0.3 (`tint()`, `render.py:12`).
- **N2.** A remembered plan runs `rebuild()` (`render.py:20`): always one draw and one check, counted by `draws` and `checks`.
