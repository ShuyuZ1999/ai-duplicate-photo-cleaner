.PHONY: install test clean lint

install:
	pip install -r requirements.txt

test:
	python -m pytest tests/ -v

lint:
	python -m flake8 cleaner/ main.py gui.py --max-line-length=120

clean:
	find . -type d -name '__pycache__' -exec rm -rf {} +
	find . -name '*.pyc' -delete
	rm -rf *.egg-info build dist
