package store

import (
	"context"
	"testing"
)

func TestMemoryCreateAndGet(t *testing.T) {
	m := NewMemory()
	created, err := m.Create(context.Background(), Item{Name: "bolt", Quantity: 3})
	if err != nil {
		t.Fatal(err)
	}
	got, err := m.Get(context.Background(), created.ID)
	if err != nil || got.Name != "bolt" {
		t.Fatalf("got %+v, %v", got, err)
	}
}
