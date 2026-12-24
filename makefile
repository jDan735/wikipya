.PHONY:
	lint
	test
	all
all:
	@make lint
	@make test
test:
	python -m unittest discover -s tests -p *test*.py
lint:
	flake8 --exclude .venv
