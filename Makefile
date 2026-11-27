.PHONY: data demo test docs diagrams
export PYTHONPATH := src

data:
	python scripts/generate_synthetic_data.py --out data/sample --seed 42

demo:
	python -m me_model.runner --data data/sample --report

test:
	python -m pytest -q

docs:
	python -m me_model.registry

diagrams:   ## requires graphviz (dot) and the Inter font
	cd docs/diagrams && python build_diagrams.py
