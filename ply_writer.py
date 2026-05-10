import struct
from dataclasses import dataclass
from pathlib import Path

import numpy as np


PLY_TYPES = {
    "char": ("b", np.int8),
    "uchar": ("B", np.uint8),
    "short": ("h", np.int16),
    "ushort": ("H", np.uint16),
    "int": ("i", np.int32),
    "uint": ("I", np.uint32),
    "float": ("f", np.float32),
    "double": ("d", np.float64),
}


@dataclass(frozen=True)
class Property:
    name: str
    ply_type: str

    @property
    def numpy_type(self):
        return PLY_TYPES[self.ply_type][1]

    @property
    def struct_code(self):
        return PLY_TYPES[self.ply_type][0]


def write_ply(path, properties, columns, fmt="ascii", comments=None, obj_infos=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    comments = comments or []
    obj_infos = obj_infos or []
    point_count = _validate_columns(properties, columns)

    if fmt == "ascii":
        format_line = "format ascii 1.0"
    elif fmt == "binary_little_endian":
        format_line = "format binary_little_endian 1.0"
    elif fmt == "binary_big_endian":
        format_line = "format binary_big_endian 1.0"
    else:
        raise ValueError(f"Unsupported PLY format: {fmt}")

    header = _build_header(format_line, point_count, properties, comments, obj_infos)
    mode = "w" if fmt == "ascii" else "wb"

    with path.open(mode) as file:
        if fmt == "ascii":
            file.write(header)
            _write_ascii(file, properties, columns, point_count)
        else:
            file.write(header.encode("ascii"))
            _write_binary(file, properties, columns, point_count, fmt)


def binary_payload_size(properties, point_count):
    return sum(np.dtype(prop.numpy_type).itemsize for prop in properties) * point_count


def _validate_columns(properties, columns):
    if len(properties) != len(columns):
        raise ValueError("Property and column counts differ")

    lengths = {len(column) for column in columns}
    if len(lengths) != 1:
        raise ValueError("All columns must have the same length")

    return lengths.pop() if lengths else 0


def _build_header(format_line, point_count, properties, comments, obj_infos):
    lines = ["ply", format_line]
    lines += [f"comment {comment}" for comment in comments]
    lines += [f"obj_info {obj_info}" for obj_info in obj_infos]
    lines.append(f"element vertex {point_count}")
    lines += [f"property {prop.ply_type} {prop.name}" for prop in properties]
    lines.append("end_header")
    return "\n".join(lines) + "\n"


def _write_ascii(file, properties, columns, point_count):
    arrays = [_as_column(prop, column) for prop, column in zip(properties, columns)]

    for index in range(point_count):
        values = [_format_ascii_value(array[index]) for array in arrays]
        file.write(" ".join(values) + "\n")


def _write_binary(file, properties, columns, point_count, fmt):
    endian = "<" if fmt == "binary_little_endian" else ">"
    row_format = endian + "".join(prop.struct_code for prop in properties)
    pack = struct.Struct(row_format).pack
    arrays = [_as_column(prop, column) for prop, column in zip(properties, columns)]

    for index in range(point_count):
        file.write(pack(*(array[index].item() for array in arrays)))


def _as_column(prop, column):
    return np.asarray(column, dtype=prop.numpy_type)


def _format_ascii_value(value):
    if isinstance(value, np.floating):
        return f"{value:.7g}"

    return str(value.item() if hasattr(value, "item") else value)
