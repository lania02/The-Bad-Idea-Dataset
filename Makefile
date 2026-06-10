# Convenience targets. On Windows without `make`, run the python commands directly
# (see README Quickstart) or use:  python validation/ci_validate.py  etc.

.PHONY: install validate test build dry-run resolvable all

install:
	pip install -r requirements.txt

validate:
	python validation/ci_validate.py

test:
	python validation/test_guards.py

build:
	python build/compile.py

dry-run:
	python build/compile.py --dry-run

resolvable:
	python validation/list_resolvable.py

all: validate test build
