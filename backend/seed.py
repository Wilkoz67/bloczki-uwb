"""Seed demo data: 3 example diagrams"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, engine, Base
from app.models import Diagram, Block, Connection
from datetime import datetime, timezone

Base.metadata.create_all(bind=engine)

db = SessionLocal()

def create_diagram_with_data(name, description, blocks_data, connections_data):
    d = Diagram(name=name, description=description)
    db.add(d)
    db.flush()
    for b in blocks_data:
        block = Block(id=b["id"], diagram_id=d.id, type=b["type"],
                      content=b.get("content",""), position_x=b.get("x",0), position_y=b.get("y",0))
        db.add(block)
    for c in connections_data:
        conn = Connection(id=c["id"], diagram_id=d.id,
                          from_block_id=c["from"], to_block_id=c["to"], label=c.get("label",""))
        db.add(conn)
    db.commit()
    print(f"Created diagram: {name} (id={d.id})")
    return d.id

# 1. Sprawdzenie liczby parzystej
create_diagram_with_data(
    "Sprawdzenie liczby parzystej",
    "Algorytm sprawdzający czy liczba jest parzysta",
    [
        {"id":"p1","type":"START","content":"START","x":300,"y":50},
        {"id":"p2","type":"IO","content":"wczytaj n","x":300,"y":150},
        {"id":"p3","type":"CONDITION","content":"n mod 2 = 0","x":300,"y":260},
        {"id":"p4","type":"IO","content":"wypisz 'Liczba parzysta'","x":150,"y":380},
        {"id":"p5","type":"IO","content":"wypisz 'Liczba nieparzysta'","x":450,"y":380},
        {"id":"p6","type":"STOP","content":"STOP","x":300,"y":490},
    ],
    [
        {"id":"pc1","from":"p1","to":"p2"},
        {"id":"pc2","from":"p2","to":"p3"},
        {"id":"pc3","from":"p3","to":"p4","label":"TAK"},
        {"id":"pc4","from":"p3","to":"p5","label":"NIE"},
        {"id":"pc5","from":"p4","to":"p6"},
        {"id":"pc6","from":"p5","to":"p6"},
    ]
)

# 2. Obliczanie silni
create_diagram_with_data(
    "Obliczanie silni",
    "Algorytm obliczający silnię liczby n",
    [
        {"id":"s1","type":"START","content":"START","x":300,"y":50},
        {"id":"s2","type":"IO","content":"wczytaj n","x":300,"y":150},
        {"id":"s3","type":"OPERATION","content":"wynik := 1","x":300,"y":230},
        {"id":"s4","type":"OPERATION","content":"i := 1","x":300,"y":310},
        {"id":"s5","type":"WHILE","content":"i <= n","x":300,"y":400},
        {"id":"s6","type":"OPERATION","content":"wynik := wynik * i","x":150,"y":490},
        {"id":"s7","type":"OPERATION","content":"i := i + 1","x":150,"y":570},
        {"id":"s8","type":"IO","content":"wypisz wynik","x":300,"y":650},
        {"id":"s9","type":"STOP","content":"STOP","x":300,"y":730},
    ],
    [
        {"id":"sc1","from":"s1","to":"s2"},
        {"id":"sc2","from":"s2","to":"s3"},
        {"id":"sc3","from":"s3","to":"s4"},
        {"id":"sc4","from":"s4","to":"s5"},
        {"id":"sc5","from":"s5","to":"s6","label":"TAK"},
        {"id":"sc6","from":"s6","to":"s7"},
        {"id":"sc7","from":"s7","to":"s5"},
        {"id":"sc8","from":"s5","to":"s8","label":"NIE"},
        {"id":"sc9","from":"s8","to":"s9"},
    ]
)

# 3. Wyszukiwanie maksimum z tablicy
create_diagram_with_data(
    "Wyszukiwanie maksimum z tablicy",
    "Algorytm wyszukujący maksymalny element tablicy",
    [
        {"id":"m1","type":"START","content":"START","x":300,"y":50},
        {"id":"m2","type":"IO","content":"wczytaj n, tablica[1..n]","x":300,"y":150},
        {"id":"m3","type":"OPERATION","content":"max := tablica[1]","x":300,"y":230},
        {"id":"m4","type":"OPERATION","content":"i := 2","x":300,"y":310},
        {"id":"m5","type":"WHILE","content":"i <= n","x":300,"y":400},
        {"id":"m6","type":"CONDITION","content":"tablica[i] > max","x":150,"y":490},
        {"id":"m7","type":"OPERATION","content":"max := tablica[i]","x":50,"y":590},
        {"id":"m8","type":"OPERATION","content":"i := i + 1","x":150,"y":690},
        {"id":"m9","type":"IO","content":"wypisz max","x":300,"y":770},
        {"id":"m10","type":"STOP","content":"STOP","x":300,"y":850},
    ],
    [
        {"id":"mc1","from":"m1","to":"m2"},
        {"id":"mc2","from":"m2","to":"m3"},
        {"id":"mc3","from":"m3","to":"m4"},
        {"id":"mc4","from":"m4","to":"m5"},
        {"id":"mc5","from":"m5","to":"m6","label":"TAK"},
        {"id":"mc6","from":"m6","to":"m7","label":"TAK"},
        {"id":"mc7","from":"m6","to":"m8","label":"NIE"},
        {"id":"mc8","from":"m7","to":"m8"},
        {"id":"mc9","from":"m8","to":"m5"},
        {"id":"mc10","from":"m5","to":"m9","label":"NIE"},
        {"id":"mc11","from":"m9","to":"m10"},
    ]
)

db.close()
print("Seed completed!")
