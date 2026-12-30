.PHONY:
	lint
	test
	all
all:
	@make lint
	@make test
test:
	python -m unittest discover -s tests -p *test*.py
test-full:
	@make test DONT_IGNORE_WIKIPEDIA=1
lint:
	flake8 --exclude .venv
