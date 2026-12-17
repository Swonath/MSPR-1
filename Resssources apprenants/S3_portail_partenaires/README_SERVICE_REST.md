# S3 — Portail partenaires : service REST local

Le fichier JSON brut est fourni comme trace technique, mais la collecte demandée doit être testée contre le service HTTP local.

## Démarrage
```bash
python serve_portail_rest.py --port 8092
```

## Contrat minimal
- `GET /health`
- `GET /api/v1/events?offset=0&limit=50`
- `GET /api/v1/events?event_type=service.updated&offset=0&limit=50`
- `GET /api/v1/services/{service_id}`
- `GET /api/v1/partners/{partner_id}/services`

La pagination est obligatoire sur `/api/v1/events` et `limit` est plafonné à 200.

La Squad doit écrire son propre code de collecte. Le serveur fourni ne constitue pas une solution d'ETL.

Les objets de prestation peuvent varier selon les versions du portail : certains champs facultatifs sont absents et certaines structures imbriquees different. Les identifiants et l'enveloppe de pagination restent stables.
