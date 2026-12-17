# S4 — Pages publiques partenaires : cible HTTP locale

Le ZIP contient 360 pages HTML synthétiques. Pour réaliser un vrai scénario de web scraping, elles doivent être consultées via HTTP.

## Démarrage
```bash
python serve_pages_http.py --port 8082
```

Point d'entrée :
- `http://127.0.0.1:8082/`

Les pages partenaires sont accessibles sous :
- `/partners/partner_0001.html`
- ...
- `/partners/partner_0360.html`

La Squad choisit sa stratégie de parcours, d'extraction et de gestion des erreurs.
