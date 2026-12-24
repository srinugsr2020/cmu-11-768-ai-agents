# Work on Assignment 1 against the pinned upstream starter in ./upstream.
# Only our changed files live in ./solution; `apply` overlays them onto upstream.
UPSTREAM := upstream
SOLUTION := solution
FILES := $(shell cd $(SOLUTION) && find src -type f -name '*.py' | sort)

.PHONY: setup apply collect test reset zip bonus

setup:
	cd $(UPSTREAM) && uv sync && git submodule update --init

apply:
	@for f in $(FILES); do cp $(SOLUTION)/$$f $(UPSTREAM)/$$f; done
	@echo "Applied $(words $(FILES)) solution file(s) to $(UPSTREAM)"

collect:
	@cd $(UPSTREAM) && git diff --name-only -- src | while read f; do mkdir -p ../$(SOLUTION)/$$(dirname $$f); cp $$f ../$(SOLUTION)/$$f; echo "collected $$f"; done

# Public tests + my extra edge-case tests + the bonus end-to-end run. All free.
test: apply
	cd $(UPSTREAM) && uv run --with ./chess_app pytest -p no:cacheprovider -m "not modal" \
		tests ../tests ../bonus/test_bonus_offline.py

reset:
	cd $(UPSTREAM) && git checkout -- src

zip: apply
	cd $(UPSTREAM) && rm -f ../submission.zip && zip -qr ../submission.zip src/assignment/agent artifacts ../AI_USAGE.md 2>/dev/null; ls -la ../submission.zip

# Live bonus run on the bundled DSA task (needs OPENAI_* env vars; billable).
bonus: apply
	cd $(UPSTREAM) && uv run python ../bonus/run_local.py --repo ../bonus/tasks/dsa-min-window/repo \
		--task-file ../bonus/tasks/dsa-min-window/problem_statement.md
