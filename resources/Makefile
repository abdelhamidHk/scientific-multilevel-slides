# ============================================================================
# Multi-level scientific presentation — build pipeline
#   make doctor          pick a working pdflatex (writes .toolchain.mk), check tools
#   make sync            regenerate registry, decks.mk, wrappers, main.tex from decks.json
#   make all             standalone PDFs + bundle main.pdf + check + web viewer
#   make standalone      one PDF per deck (pdf/<dir>/<file>.pdf), cross-PDF links
#   make bundle          pdf/main.pdf: every deck in one PDF, internal links
#   make check           link + deck-tree check, then charter lint (fails on errors)
#   make png [DECK=id]   PNG per slide + contact sheet in png/<id>/ for visual review
#   make margins [DECK=id]    free margins of every slide, in cm
#   make fill SLIDE=label    make a slide fill its width (then make all)
#   make web             web/index.html + single-file web/presentations.html
#   make pages           all + update local orphan gh-pages branch
#   make clean           remove build/, pdf/, web/, png/
# Override the compiler: make PDFLATEX=/usr/bin/pdflatex
# ============================================================================
# .toolchain.mk is written by scripts/doctor.py on first use; a missing working
# pdflatex stops the build here with the doctor's report.
include .toolchain.mk
PDFLATEX ?= pdflatex
PYTHON   ?= $(shell command -v python3 || echo python3)
BUILD    := build
PDF_DIR  := pdf
WEB_DIR  := web
export PDFLATEX

include decks.mk

STANDALONE_PDFS := $(addprefix $(PDF_DIR)/,$(addsuffix .pdf,$(DECKS)))
THEME := common/style_scientific.sty common/decks_registry.tex

.PHONY: doctor sync all standalone bundle overleaf check check-links lint png margins fill web pages clean

.toolchain.mk:
	@$(PYTHON) scripts/doctor.py --write $@

doctor:
	@rm -f .toolchain.mk
	@$(PYTHON) scripts/doctor.py --write .toolchain.mk

sync:
	@$(PYTHON) scripts/sync_decks.py .

all: standalone bundle check web

standalone: $(STANDALONE_PDFS)

bundle: $(PDF_DIR)/main.pdf
overleaf: bundle

$(PDF_DIR)/main.pdf: main.tex $(THEME) $(ALL_CONTENT)
	@mkdir -p $(BUILD)/main $(PDF_DIR)
	@$(PYTHON) scripts/compile.py main.tex $(BUILD)/main
	@cp $(BUILD)/main/main.pdf $@
	@echo "[OK] $@ (bundle)"

define BUILD_DECK
$(PDF_DIR)/$(1).pdf: $(1).tex $(dir $(1))content.tex $(THEME)
	@mkdir -p $(BUILD)/$(dir $(1)) $(PDF_DIR)/$(dir $(1))
	@$(PYTHON) scripts/compile.py $(1).tex $(BUILD)/$(dir $(1))
	@cp $(BUILD)/$(1).pdf $$@
	@echo "[OK] $$@"
endef

$(foreach d,$(DECKS),$(eval $(call BUILD_DECK,$(d))))

check: check-links lint

check-links: standalone bundle
	@$(PYTHON) scripts/check_links.py $(PDF_DIR) --manifest decks.json

lint: standalone
	@$(PYTHON) scripts/lint_deck.py $(DECK)

png: standalone
	@$(PYTHON) scripts/render_png.py $(DECK)

margins: standalone
	@$(PYTHON) scripts/fill_width.py --report $(DECK)

fill: standalone
	@$(PYTHON) scripts/fill_width.py $(SLIDE)

web: standalone
	@$(PYTHON) scripts/build_web.py decks.json $(PDF_DIR) $(WEB_DIR) $(WEB_DIR)/presentations.html

pages: all
	@bash scripts/update_gh_pages.sh

clean:
	rm -rf $(BUILD) $(PDF_DIR) $(WEB_DIR) png
