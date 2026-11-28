package store

import (
	"context"
	"crypto/rand"
	"errors"
	"fmt"
	"sync"
)

type Memory struct {
	mu    sync.Mutex
	items map[string]Item
}

func NewMemory() *Memory { return &Memory{items: map[string]Item{}} }

func (m *Memory) Get(_ context.Context, id string) (Item, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	it, ok := m.items[id]
	if !ok {
		return Item{}, errors.New("not found")
	}
	return it, nil
}

func (m *Memory) Create(_ context.Context, it Item) (Item, error) {
	b := make([]byte, 16)
	if _, err := rand.Read(b); err != nil {
		return Item{}, err
	}
	it.ID = fmt.Sprintf("%x", b)
	m.mu.Lock()
	m.items[it.ID] = it
	m.mu.Unlock()
	return it, nil
}
