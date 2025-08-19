# Smart Home Hub API

Detta är ett REST API byggt med FastAPI för att hantera smarta hem-enheter (lampor, termostater, smart plugs).

## Funktioner
- Skapa, lista, uppdatera (fullständig eller delvis) och ta bort enheter.
- Validering av data med Pydantic.
- Felhantering med tydliga meddelanden.

## Endpoints
- `POST /devices/` - Skapa en ny enhet
- `GET /devices/` - Lista alla enheter
- `GET /devices/{id}` - Hämta en enhet med ID
- `PUT /devices/{id}` - Uppdatera en enhet helt
- `PATCH /devices/{id}` - Uppdatera delar av en enhet
- `DELETE /devices/{id}` - Ta bort en enhet

## Installation & körning
```bash
pip install fastapi uvicorn
uvicorn main:app --reload
