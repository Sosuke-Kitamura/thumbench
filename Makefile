CFLAGS = -std=c11 -O2 -Wall -Wextra -Wpedantic
thumb: thumb.c
	$(CC) $(CFLAGS) $< -o $@
.PHONY: test bench clean
test: thumb
	python3 test.py
bench: test
	python3 bench.py
clean:
	rm -f thumb
