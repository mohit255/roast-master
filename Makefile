include .env
export

.PHONY: run

run:
	uvicorn main:app --reload --port $(PORT)
