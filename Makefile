.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara998 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara998 demo

grafico:
	./bin/ara998 grafico assets/grafico.svg

serve:
	./bin/ara998 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara998 grafico /tmp/ara998-grafico-check.svg
	diff assets/grafico.svg /tmp/ara998-grafico-check.svg
	./bin/ara998 demo > /dev/null
	./bin/ara998 simular exemplo/rede.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
