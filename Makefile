# Cloudflare Pages hosting for french-lessons/
# First time:  make setup   (login + create project, once)
# Every time:  make         (deploys)

export PATH := $(HOME)/.local/bin:$(PATH)   # wrangler installed with npm --prefix ~/.local
PROJECT ?= french-lessons
DIR     := french-lessons
BRANCH  ?= main

.DEFAULT_GOAL := deploy
.PHONY: deploy setup login create check help

deploy: check ## upload french-lessons/ to Cloudflare Pages (production)
	wrangler pages deploy $(DIR) --project-name $(PROJECT) --branch $(BRANCH)

setup: login create ## one-time: login + create the Pages project

login: ## browser login to Cloudflare
	wrangler login

create: ## create the Pages project (run once)
	wrangler pages project create $(PROJECT) --production-branch $(BRANCH)

check:
	@command -v wrangler >/dev/null || { echo "wrangler missing: npm install -g wrangler"; exit 1; }
	@test -f $(DIR)/index.html || { echo "$(DIR)/index.html missing"; exit 1; }

help: ## show targets
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/'
