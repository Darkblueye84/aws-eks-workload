.PHONY: install test lint render docker-build up

install:
	pip install -r requirements.txt

test:
	PYTHONPATH=. pytest -q

render-dev:
	python -m ops.cli render --env dev --out dist/

render-staging:
	python -m ops.cli render --env staging --out dist/

docker-build:
	docker build -t aws-eks-workload:local .

up:
	docker compose up --build