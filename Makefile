PYTHON ?= python
COMMANDS := setup init doctor check proposal skripsi pdf diagram konfirmasi-cetak cetak-ulang test
.PHONY: $(COMMANDS)
$(COMMANDS):
	$(PYTHON) kit.py $@ $(ARGS)
