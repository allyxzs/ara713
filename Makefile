.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara713 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara713 demo

grafico:
	./bin/ara713 grafico assets/grafico.svg

serve:
	./bin/ara713 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara713 grafico /tmp/ara713-grafico-check.svg
	diff assets/grafico.svg /tmp/ara713-grafico-check.svg
	./bin/ara713 demo > /dev/null

clean:
	rm -rf __pycache__ src/release_manager/__pycache__ tests/__pycache__
