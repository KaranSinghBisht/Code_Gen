#############################################################################
# Variables
#############################################################################
PYTHON      ?= python3
YAML_SRC    ?= sample_add.yaml          # ← overridable at make-time
HEADER1     = rv_instruction.h
ROUNDTRIP   = roundtrip.yaml
HEADER2     = rv_instruction2.h
C_PROG      = main
VERIFY      = verify_headers.py
THIRD_YAML  = third.yaml
#############################################################################

all: build test verify

build: $(HEADER1) $(C_PROG)

$(HEADER1): $(YAML_SRC)
	@echo "Step 1: generating header from $(YAML_SRC)"
	$(PYTHON) parse_and_emit.py $(YAML_SRC)

$(C_PROG): main.c $(HEADER1)
	@echo "Step 2: compiling C program..."
	gcc -std=c11 -o $(C_PROG) $<

$(ROUNDTRIP): $(C_PROG)
	@echo "Step 3: running C program -> YAML..."
	./$(C_PROG) > $(ROUNDTRIP)

$(HEADER2): $(ROUNDTRIP)
	@echo "Step 4: regenerating header from roundtrip YAML"
	$(PYTHON) reparse_and_emit.py $(ROUNDTRIP)

$(THIRD_YAML): $(HEADER2)       # after rv_instruction2.h is in place
	@echo "Step 5: generating third YAML from second header..."
	./$(C_PROG) > $(THIRD_YAML)

test: $(HEADER2)

verify: $(HEADER1) $(HEADER2) $(THIRD_YAML)
	@echo "Step 6: verifying headers..."
	$(PYTHON) $(VERIFY) $(HEADER1) $(HEADER2)

roundtrip-test: $(THIRD_YAML)
	@echo "Step 7: comparing roundtrip YAML files..."
	@if diff -u $(ROUNDTRIP) $(THIRD_YAML); then \
		echo "✅ Roundtrip test passed - files are identical"; \
	else \
		echo "❌ Roundtrip test failed - files differ"; \
		exit 1; \
	fi

clean:
	rm -f $(HEADER1) $(HEADER2) $(C_PROG) $(ROUNDTRIP) $(THIRD_YAML)

.PHONY: all build test verify clean roundtrip-test
