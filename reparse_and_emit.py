#!/usr/bin/env python3
"""
Re-parse roundtrip YAML and emit second C header file.
"""

import yaml
import sys
import os
import re
from typing import Dict, Any, List


def load_yaml_file(filepath: str) -> Dict[str, Any]:
    """Load and parse a YAML file."""
    try:
        with open(filepath, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Error: File {filepath} not found")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"Error parsing YAML: {e}")
        sys.exit(1)


def _norm(value: Any) -> str:
    """Return a clean string; map None/False-y to ''.  Always str()."""
    if value is None:
        return ''
    return str(value)


def get_operation_field(data: Dict[str, Any]) -> str:
    """
    Return the first mapping value whose key matches r'^operation'.
    Falls back to '' if none found.
    """
    for k, v in data.items():
        if re.match(r'^operation', k, re.IGNORECASE):
            return v or ''
    return ''


def flatten_instruction_data(data: Dict[str, Any]) -> Dict[str, str]:
    """Flatten the instruction data into simple string fields."""
    flattened = {}

    # Basic fields
    flattened['name'] = _norm(data.get('name'))
    flattened['long_name'] = _norm(data.get('long_name'))
    flattened['description'] = _norm(
        data.get('description')).replace('\n', ' ').strip()
    flattened['definedBy'] = _norm(data.get('definedBy'))
    flattened['assembly'] = _norm(data.get('assembly'))

    # Encoding
    encoding = data.get('encoding', {})
    match_val = _norm(encoding.get('match'))
    flattened['match'] = match_val

    # Variables as a simple string representation
    variables = encoding.get('variables') or []
    var_str = []
    for var in variables:
        var_str.append(
            f"{_norm(var.get('name'))}:{_norm(var.get('location'))}")
    flattened['variables'] = ';'.join(var_str)

    # Access
    access = data.get('access', {})
    flattened['access_s'] = _norm(access.get('s'))
    flattened['access_u'] = _norm(access.get('u'))
    flattened['access_vs'] = _norm(access.get('vs'))
    flattened['access_vu'] = _norm(access.get('vu'))

    # Other fields
    flattened['data_independent_timing'] = _norm(
        data.get('data_independent_timing'))
    flattened['operation'] = (
        get_operation_field(data)
        .replace('\n', ' ')
        .strip()
    )

    return flattened


def emit_c_header(instruction_data: Dict[str, str], output_file: str = 'rv_instruction2.h'):
    """Emit C header file with instruction data."""

    header_content = f"""/*
 * Generated RISC-V instruction header (Round-trip)
 * Auto-generated from roundtrip YAML source
 */

#ifndef RV_INSTRUCTION2_H
#define RV_INSTRUCTION2_H

#include <stdint.h>

typedef struct {{
    const char* name;
    const char* long_name;
    const char* description;
    const char* definedBy;
    const char* assembly;
    const char* match;
    const char* variables;
    const char* access_s;
    const char* access_u;
    const char* access_vs;
    const char* access_vu;
    const char* data_independent_timing;
    const char* operation;
}} rv_instruction_t;

// Instruction data
static const rv_instruction_t rv_instruction = {{
    .name = "{instruction_data['name']}",
    .long_name = "{instruction_data['long_name']}",
    .description = "{instruction_data['description']}",
    .definedBy = "{instruction_data['definedBy']}",
    .assembly = "{instruction_data['assembly']}",
    .match = "{instruction_data['match']}",
    .variables = "{instruction_data['variables']}",
    .access_s = "{instruction_data['access_s']}",
    .access_u = "{instruction_data['access_u']}",
    .access_vu = "{instruction_data['access_vu']}",
    .access_vs = "{instruction_data['access_vs']}",
    .data_independent_timing = "{instruction_data['data_independent_timing']}",
    .operation = "{instruction_data['operation']}"
}};

#endif // RV_INSTRUCTION2_H
"""

    with open(output_file, 'w') as f:
        f.write(header_content)

    print(f"Generated C header: {output_file}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 reparse_and_emit.py <yaml_file>")
        print("Example: python3 reparse_and_emit.py roundtrip.yaml")
        sys.exit(1)

    yaml_file = sys.argv[1]

    # Load and parse YAML
    print(f"Loading roundtrip YAML file: {yaml_file}")
    data = load_yaml_file(yaml_file)

    # Flatten the data
    flattened_data = flatten_instruction_data(data)

    # Emit C header
    emit_c_header(flattened_data)

    print("Successfully parsed roundtrip YAML and generated C header!")


if __name__ == "__main__":
    main()
