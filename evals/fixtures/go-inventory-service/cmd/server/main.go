package main

import (
	"log"
	"net/http"

	"example.com/inventory/internal/config"
	"example.com/inventory/internal/httpapi"
	"example.com/inventory/internal/store"
)

func main() {
	cfg, err := config.Load()
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	var s store.Store
	if cfg.DatabaseURL == "" {
		s = store.NewMemory()
	} else {
		s, err = store.NewPostgres(cfg.DatabaseURL)
		if err != nil {
			log.Fatalf("store: %v", err)
		}
	}
	h := httpapi.New(s)
	log.Printf("listening on :%s", cfg.Port)
	log.Fatal(http.ListenAndServe(":"+cfg.Port, h.Routes()))
}
