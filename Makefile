.PHONY: build test demo grafico serve assets check clean
build:
	./bin/ara1210 --version
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1210 demo
grafico:
	./bin/ara1210 grafico assets/grafico.svg
serve:
	./bin/ara1210 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1210 grafico /tmp/ara1210-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1210-grafico-check.svg
	./bin/ara1210 demo > /dev/null
	./bin/ara1210 manage exemplo/estoque.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
