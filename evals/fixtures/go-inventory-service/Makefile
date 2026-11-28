.PHONY: build test lint deploy

build:
	go build -o bin/server ./cmd/server

test:
	go test ./...

lint:
	go vet ./...

deploy:
	./scripts/deploy.sh production
