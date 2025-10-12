## Alisa Skok za Pitsu

Yandex Alice skill that counts how much everyone needs to pay for pizza.

### Setup
- Install [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Create .env file with `OPENAI_API_KEY=...`, `OPENAI_BASE_URL=...`, `OPENAI_MODEL=...`

### Run
```
uv run --env-file .env index.py
```

### Usage
1. Say how much for each piece of pizza (e.g., "50 рублей за кусок")
2. Every time someone eats a piece, say "Алиса, [имя] съел кусок" (e.g., "Руслан съел кусок")
3. Ask "Алиса, сколько [имя] должен?" to check individual or "сколько все должны?" for everyone
4. Say "Алиса, пицца кончилась" to see final totals and end dialog
