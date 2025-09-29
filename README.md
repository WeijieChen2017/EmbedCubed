# EmbedCubed

Render embedding vectors as rows of softly shaded cubes for visual inspection or presentation. The CLI lets you explore every row, pick a colour map, and generate an aggregated summary embedding using the reduction of your choice.

## Features

- Render each embedding row to a shaded cube strip PNG with adjustable DPI and perspective.
- Select a colour map (`jet` by default), any Matplotlib palette, or plug in your own callable.
- Aggregate the full embedding set with `max`, `mean`, `median`, or a custom Python function.
- Generate a matching vertical colour bar with the same cube count for print/reference output.
- Optional helper script for synthesising random embedding matrices.

## Repository layout

- `src/embedcubed/` — core library: rendering, colour maps, aggregation, CLI entry point.
- `scripts/` — helper executables (e.g. `generate_embeddings.py`).
- `data/` — example `.npy` files (`embeddings.npy`).
- `examples/` — sample outputs and reusable custom callables (`custom_mappers.py`).
- `render_colored_rows.py` — compatibility shim that forwards to the new CLI.

## Installation

```bash
python3 -m pip install -e .
```

This installs the `embedcubed` console script and exposes the package for imports. For ad-hoc usage without installation, prepend `PYTHONPATH=src` to the commands shown below.

## Quick start

1. (Optional) make sample data:
   ```bash
   python3 scripts/generate_embeddings.py --rows 8 --length 16 --out data/embeddings.npy
   ```
2. Render cube rows and the aggregated embedding:
   ```bash
   python3 -m embedcubed.cli \
       --embeddings data/embeddings.npy \
       --output-dir artifacts/latest \
       --colormap jet \
       --aggregation max
   ```
   or simply:
   ```bash
   embedcubed --embeddings data/embeddings.npy
   ```

Outputs include `embedding_XX.png`, an aggregation image/array pair (e.g. `aggregation_max.png` and `.npy`), and a `colorbar.png` unless `--no-colorbar` is passed.

## Demo pipelines

All sample screenshots in this repository were generated from the same synthetic matrix:

```bash
python3 scripts/generate_embeddings.py --rows 8 --length 16 --out data/demo_embeddings.npy
```

### Jet + max aggregation

```bash
embedcubed --embeddings data/demo_embeddings.npy --output-dir examples/demo_jet --colormap jet --aggregation max
```

Key artefacts:
- `examples/demo_jet/embedding_stack.png` – eight rows with a compact colour bar.
- `examples/demo_jet/aggregation_max.png` – max-reduced summary vector.
- `examples/demo_jet/colorbar.png` – original full-height colour bar.

Rendered rows (before aggregation) with the matching vertical colour bar:

![Jet embeddings stack](examples/demo_jet/embedding_stack.png)

![Jet aggregation preview](examples/demo_jet/aggregation_max.png)

### Hot + median aggregation

```bash
embedcubed --embeddings data/demo_embeddings.npy --output-dir examples/demo_hot --colormap examples/custom_mappers.py:hot_map --aggregation median --edge-px 10 --dpi 280 --depth-scale 0.60 --depth-deg 35
```

Key artefacts:
- `examples/demo_hot/embedding_stack.png` – eight rows with a compact colour bar.
- `examples/demo_hot/aggregation_median.png` – median-reduced summary vector.
- `examples/demo_hot/colorbar.png` – original full-height colour bar.

Rendered rows (before aggregation) with the matching vertical colour bar:

![Hot embeddings stack](examples/demo_hot/embedding_stack.png)

![Hot aggregation preview](examples/demo_hot/aggregation_median.png)


## Custom aggregation and colour maps

- Choose a built-in aggregation (`max`, `mean`, `median`) or load any callable:
  ```bash
  embedcubed --aggregation examples/custom_mappers.py:rms
  ```
  Custom functions receive the embeddings array (`numpy.ndarray`) with shape `(rows, length)` and must return a 1D array.
- Use a Matplotlib palette (`--colormap viridis`) or register your own callable:
  ```bash
  embedcubed --colormap examples/custom_mappers.py:hot_map
  ```
  Custom colour functions receive a float in `[0, 1]` and should return RGB or RGBA values in either `[0, 1]` floats or `0-255` integers.

See `examples/custom_mappers.py` for working references.

## Rendering options

- `--edge-px`, `--dpi`, `--depth-scale`, and `--depth-deg` control cube geometry and pixel density.
- Disable the colour bar with `--no-colorbar`.
- The CLI prints a short summary of generated assets for traceability.

## Legacy assets

Legacy renders from the original project live in `examples/legacy_output/` for comparison. They will not be regenerated automatically but remain useful as regression fixtures.

## Development

- Run formatting/linting as needed (the project intentionally keeps dependencies minimal).
- Execute the CLI under `PYTHONPATH=src` if you skip installation:
  ```bash
  PYTHONPATH=src python3 -m embedcubed.cli --help
  ```

Contributions welcome—open an issue or PR describing your idea or improvement.
