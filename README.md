# Bloczki UWB - System tworzenia schematow blokowych i pseudokodu

Projekt 11 - UWB. System graficzny do tworzenia schematow blokowych algorytmow z automatycznym generowaniem pseudokodu i walidacja logiczna.

## Uruchomienie (Docker)

```bash
docker-compose up --build
```

Aplikacja dostepna pod: http://localhost:3000
API: http://localhost:8000

## Uruchomienie lokalne

### Backend
```bash
cd backend
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Testy
```bash
cd backend
pytest tests/ -v
```

## Technologie

- **Frontend**: React 18 + TypeScript + Vite + React Flow + Tailwind CSS
- **Backend**: Python FastAPI + SQLAlchemy + SQLite
- **Testy**: pytest + httpx
- **Deployment**: Docker Compose

## API Endpoints

| Method | Endpoint | Opis |
|--------|----------|------|
| GET | /diagrams | Lista diagramow |
| POST | /diagrams | Utworz diagram |
| GET | /diagrams/{id} | Pobierz diagram |
| PUT | /diagrams/{id} | Zapisz diagram (bloki + polaczenia) |
| DELETE | /diagrams/{id} | Usun diagram |
| POST | /diagrams/{id}/validate | Walidacja logiczna |
| POST | /diagrams/{id}/generate | Generuj pseudokod |
| POST | /diagrams/{id}/export?format=json\|pdf\|png | Eksport |

## Typy blokow

- **START** - punkt startowy algorytmu
- **STOP** - punkt koncowy algorytmu
- **OPERACJA** - przypisanie, obliczenie
- **WEJSCIE/WYJSCIE** - wczytaj / wypisz
- **WARUNEK** - decyzja if/else (TAK/NIE)
- **PETLA WHILE** - petla warunkowa
- **PETLA FOR** - petla zliczajaca

## Dane demonstracyjne

System zawiera 3 przykladowe diagramy (ladowane przez seed.py):
1. Sprawdzenie liczby parzystej
2. Obliczanie silni
3. Wyszukiwanie maksimum z tablicy
