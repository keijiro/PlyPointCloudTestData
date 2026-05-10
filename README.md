# PLY Point Cloud Test Data

This repository contains a small Python generator for synthetic `.ply` point
cloud files used to test Unity PLY point cloud importers.

The generator covers ASCII PLY, binary little-endian PLY, binary big-endian
PLY, common vertex attributes, header metadata, property order variants, and
mixed numeric property types. Generated files are written to `TestData/`, which
is intentionally ignored by Git.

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

## Test Data Specification

See [TEST_DATA.md](TEST_DATA.md) for the complete data specification. That file
describes the generated files, point layouts, property values, PRNG, and
generation order in enough detail to reproduce the same test data from C#.
