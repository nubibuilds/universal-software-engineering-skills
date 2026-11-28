package httpapi

import (
	"encoding/json"
	"net/http"

	"example.com/inventory/internal/gen"
	"example.com/inventory/internal/store"
)

type API struct{ store store.Store }

func New(s store.Store) *API { return &API{store: s} }

func (a *API) Routes() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /items/{id}", a.getItem)
	mux.HandleFunc("POST /items", a.createItem)
	return mux
}

func (a *API) getItem(w http.ResponseWriter, r *http.Request) {
	item, err := a.store.Get(r.Context(), r.PathValue("id"))
	if err != nil {
		http.Error(w, "not found", http.StatusNotFound)
		return
	}
	_ = json.NewEncoder(w).Encode(item)
}

func (a *API) createItem(w http.ResponseWriter, r *http.Request) {
	var req gen.CreateItemRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "bad request", http.StatusBadRequest)
		return
	}
	if err := req.Validate(); err != nil {
		http.Error(w, err.Error(), http.StatusUnprocessableEntity)
		return
	}
	item, err := a.store.Create(r.Context(), store.Item{Name: req.Name, Quantity: req.Quantity})
	if err != nil {
		http.Error(w, "internal error", http.StatusInternalServerError)
		return
	}
	w.WriteHeader(http.StatusCreated)
	_ = json.NewEncoder(w).Encode(item)
}
