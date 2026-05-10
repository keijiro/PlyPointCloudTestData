# PLY Point Cloud Test Data

This repository generates synthetic `.ply` point cloud files for testing Unity
plugins that import PLY point clouds.

The generated data intentionally covers more than the minimal path: ASCII,
binary little-endian, binary big-endian, common vertex attributes, header
metadata, property order variants, and mixed numeric property types. The
standard set stays small enough to keep under version control.

## Setup

```sh
python3 -m pip install -r requirements.txt
```

## Generate

```sh
python3 generate.py
```

The script recreates `TestData/` and writes `TestData/manifest.json`.

Optional large stress data is generated only when requested:

```sh
python3 generate.py --large
```

## Data Layout

- `TestData/valid/`: normal import success cases.
- `TestData/edge_cases/`: format and header variations that importers often mishandle.
- `TestData/stress/`: lightweight performance and display tests.
- `TestData/manifest.json`: path, point count, format, properties, and metadata for each generated file.

## Standard Cases

- `xyz_ascii.ply`: minimal ASCII `x y z`.
- `xyz_binary_le.ply`: minimal binary little-endian `x y z`.
- `xyz_binary_be.ply`: minimal binary big-endian `x y z`.
- `xyz_rgb_ascii.ply`: ASCII `x y z red green blue`.
- `xyz_rgba_binary_le.ply`: binary little-endian `x y z red green blue alpha`.
- `xyz_normal_binary_le.ply`: binary little-endian `x y z nx ny nz`.
- `xyz_intensity_confidence.ply`: additional scalar properties.
- `property_order_variant.ply`: position properties ordered as `z x y`.
- `comments_object_info.ply`: header `comment` and `obj_info` records.
- `mixed_numeric_types.ply`: mixed scalar numeric types.
- `small_grid_10k.ply`: 10k point lightweight stress case.
- `sphere_rgb_50k.ply`: 50k point display and loading case.

All generated data is deterministic. Re-running the script with the same
arguments produces the same files.

## Reproducibility

The generator avoids NumPy's random number generator so the same point sets can
be reproduced from C# or Unity.

- The seed is `12345`.
- The sequence value is `54`.
- Random values use the `PCG32` implementation in `pcg32.py`.
- `uniform01()` returns `NextUInt32() / 4294967296.0`.
- Integer ranges use `minimum + NextUInt32() % (maximum - minimum)`.

Most structured shapes are generated directly from vertex indices:

- Grids use `linspace` coordinates in fixed ranges.
- Spheres use a Fibonacci sphere distribution plus a `PCG32` radius in `0.9..1.0`.
- Gradient planes use a fixed sine/cosine height function.

Only the clustered points, cube-surface sample placement, sphere radius
variation, labels, and scan IDs consume `PCG32` random values.
