# RISC-V Instruction YAML ↔ C Round-Trip

This repo shows an end-to-end, _loss-less_ round-trip of RISC-V instruction
metadata:

YAML (1) - to - C - to - YAML (2) - to - C - to - YAML (3)

```yaml
If the second and third YAMLs would differ by even **one byte**, the build
fails.
```

---

## 📁 Project Layout

| File / dir | Purpose |
|------------|---------|
| `parse_and_emit.py`        | YAML → **`rv_instruction.h`** |
| `main.c`                   | prints YAML from the header (all scalars safely quoted) |
| `reparse_and_emit.py`      | re-parses **`roundtrip.yaml`** → **`rv_instruction2.h`** |
| `verify_headers.py`        | Compares every `.field = "value"` in the two headers |
| `Makefile`                 | One-command pipeline, accepts any instruction file |
| `sample_*.yaml`            | A few sample UDB files (`add`, `div`, `fadd.s`, `orn`) |

---

## 🚀 Quick Start

```bash
# default sample
make all                          # parses sample_add.yaml

# any instruction in the repo
make clean
make all YAML_SRC=sample_divide.yaml
```

If you see " All fields match!" the round-trip is perfect.

## 🔧 Make Targets

| Target | What it does |
|--------|-------------|
| `make all` (default) | run build → emit → re-parse → verify |
| `make roundtrip-test` | generate third.yaml from rv_instruction2.h and diff it with roundtrip.yaml (visual proof that YAML #2 ≡ YAML #3) |
| `make build` | only parse YAML and build the C binary |
| `make verify` | compare the two headers (skips build) |
| `make clean` | delete generated files |
| `make help` | list all targets |

Use `YAML_SRC=<file>` with any target.

##  C Header Schema (`rv_instruction.h`)

All fields are simple escaped strings so no dynamic allocation is
needed in C.

| Field | Notes |
|-------|-------|
| `name`, `long_name`, `description`, `assembly` | Direct text from YAML (new-lines collapsed) |
| `definedBy` | Extension letter(s) or `{anyOf: …}` object rendered as JSON |
| `match` | Encoding pattern or empty if not present |
| `variables` | `name:location` tuples separated by `;` (empty if none) |
| `access_s`, `access_u`, `access_vs`, `access_vu` | Permission strings |
| `data_independent_timing` | `"True"` / `"False"` / `""` |
| `operation` | Multi-line Sail/pseudocode flattened and fully preserved |

All scalars are quoted when the C program prints YAML, so `#` inside the
string is not treated as a YAML comment.

## 🛡️ Robustness Features

- **Optional keys** (`variables`, `match`, `data_independent_timing`) handled via `or []` / empty-string fall-backs.
- **`operation()` vs `operation` vs `operation32` …** → first key matching `^operation` is used.
- **Escaping in `main.c`** (`\`→ `\\`, `"`→ `\"`) keeps the C header valid.
- **Verifier ignores whitespace and braces** inside strings—parses every `.field = "value"` pair anywhere in the header.

##  Round-Trip Proof

```bash
make all YAML_SRC=sample_orn.yaml     # shows green ticks
make roundtrip-test                   # creates third.yaml & diffs
sha256sum roundtrip.yaml third.yaml   # identical hashes
```

If either hash differed, `roundtrip-test` would fail and CI could catch it.

## 📦 Dependencies

- Python 3.8+ (`pip install pyyaml`)
  - (`ruamel.yaml` also works; only PyYAML used here)
- GCC / clang with C11 support
- GNU make
