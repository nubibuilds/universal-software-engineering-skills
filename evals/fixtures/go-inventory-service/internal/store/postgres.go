package store

import (
	"context"
	"database/sql"
)

type Postgres struct{ db *sql.DB }

func NewPostgres(url string) (*Postgres, error) {
	db, err := sql.Open("pgx", url)
	if err != nil {
		return nil, err
	}
	return &Postgres{db: db}, nil
}

func (p *Postgres) Get(ctx context.Context, id string) (Item, error) {
	var it Item
	err := p.db.QueryRowContext(ctx, `SELECT id, name, quantity FROM items WHERE id = $1`, id).Scan(&it.ID, &it.Name, &it.Quantity)
	return it, err
}

func (p *Postgres) Create(ctx context.Context, it Item) (Item, error) {
	err := p.db.QueryRowContext(ctx,
		`INSERT INTO items (id, name, quantity) VALUES (gen_random_uuid(), $1, $2) RETURNING id`,
		it.Name, it.Quantity).Scan(&it.ID)
	return it, err
}
