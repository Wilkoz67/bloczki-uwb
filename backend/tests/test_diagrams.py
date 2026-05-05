import pytest
from fastapi.testclient import TestClient
import sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

TEST_DB_URL = "sqlite:///./test_bloczki.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def uid():
    """Return a unique string prefix to avoid ID collisions between tests."""
    return str(int(time.time() * 1000000) % 10**9)

def make_simple_diagram(name="Test"):
    r = client.post("/diagrams", json={"name": name, "description": ""})
    assert r.status_code == 201
    return r.json()["id"]

def save_blocks(diagram_id, blocks, connections):
    return client.put(f"/diagrams/{diagram_id}", json={"blocks": blocks, "connections": connections})

# -- VALIDATION TESTS --

def test_validate_missing_start():
    did = make_simple_diagram("No START")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "STOP", "content": "STOP", "position_x": 0, "position_y": 0}
    ], [])
    r = client.post(f"/diagrams/{did}/validate")
    data = r.json()
    assert not data["is_valid"]
    assert any("START" in e for e in data["errors"])

def test_validate_two_starts():
    did = make_simple_diagram("Two STARTs")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "START", "content": "", "position_x": 100, "position_y": 0},
        {"id": f"{p}_b3", "type": "STOP", "content": "", "position_x": 200, "position_y": 0},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b3", "label": ""},
        {"id": f"{p}_c2", "from_block_id": f"{p}_b2", "to_block_id": f"{p}_b3", "label": ""},
    ])
    r = client.post(f"/diagrams/{did}/validate")
    data = r.json()
    assert not data["is_valid"]
    assert any("START" in e for e in data["errors"])

def test_validate_missing_stop():
    did = make_simple_diagram("No STOP")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "OPERATION", "content": "x := 1", "position_x": 100, "position_y": 0},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b2", "label": ""},
    ])
    r = client.post(f"/diagrams/{did}/validate")
    data = r.json()
    assert not data["is_valid"]
    assert any("STOP" in e for e in data["errors"])

def test_validate_block_without_output():
    did = make_simple_diagram("Block no output")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "OPERATION", "content": "x := 1", "position_x": 100, "position_y": 0},
        {"id": f"{p}_b3", "type": "STOP", "content": "", "position_x": 200, "position_y": 0},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b3", "label": ""},
        # b2 has no output connection
    ])
    r = client.post(f"/diagrams/{did}/validate")
    data = r.json()
    assert not data["is_valid"]

def test_validate_condition_missing_branches():
    did = make_simple_diagram("Condition no NIE")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "CONDITION", "content": "x > 0", "position_x": 100, "position_y": 0},
        {"id": f"{p}_b3", "type": "STOP", "content": "", "position_x": 200, "position_y": 0},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b2", "label": ""},
        {"id": f"{p}_c2", "from_block_id": f"{p}_b2", "to_block_id": f"{p}_b3", "label": "TAK"},  # missing NIE
    ])
    r = client.post(f"/diagrams/{did}/validate")
    data = r.json()
    assert not data["is_valid"]
    assert any("WARUNEK" in e or "NIE" in e for e in data["errors"])

def test_validate_unreachable_block():
    did = make_simple_diagram("Unreachable")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "STOP", "content": "", "position_x": 100, "position_y": 0},
        {"id": f"{p}_b3", "type": "OPERATION", "content": "x := 1", "position_x": 200, "position_y": 0},
        {"id": f"{p}_b4", "type": "STOP", "content": "", "position_x": 300, "position_y": 0},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b2", "label": ""},
        {"id": f"{p}_c2", "from_block_id": f"{p}_b3", "to_block_id": f"{p}_b4", "label": ""},
    ])
    r = client.post(f"/diagrams/{did}/validate")
    data = r.json()
    assert not data["is_valid"]
    assert any("nieosiągalny" in e.lower() or "nieosia" in e.lower() for e in data["errors"])

def test_validate_valid_simple():
    did = make_simple_diagram("Valid simple")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "OPERATION", "content": "x := 5", "position_x": 100, "position_y": 0},
        {"id": f"{p}_b3", "type": "STOP", "content": "", "position_x": 200, "position_y": 0},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b2", "label": ""},
        {"id": f"{p}_c2", "from_block_id": f"{p}_b2", "to_block_id": f"{p}_b3", "label": ""},
    ])
    r = client.post(f"/diagrams/{did}/validate")
    data = r.json()
    assert data["is_valid"]
    assert data["errors"] == []

# -- PSEUDOCODE TESTS --

def test_generate_pseudocode_if():
    did = make_simple_diagram("If pseudocode")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "CONDITION", "content": "a > 0", "position_x": 100, "position_y": 0},
        {"id": f"{p}_b3", "type": "IO", "content": "wypisz Dodatnia", "position_x": 50, "position_y": 100},
        {"id": f"{p}_b4", "type": "IO", "content": "wypisz Ujemna", "position_x": 150, "position_y": 100},
        {"id": f"{p}_b5", "type": "STOP", "content": "", "position_x": 100, "position_y": 200},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b2", "label": ""},
        {"id": f"{p}_c2", "from_block_id": f"{p}_b2", "to_block_id": f"{p}_b3", "label": "TAK"},
        {"id": f"{p}_c3", "from_block_id": f"{p}_b2", "to_block_id": f"{p}_b4", "label": "NIE"},
        {"id": f"{p}_c4", "from_block_id": f"{p}_b3", "to_block_id": f"{p}_b5", "label": ""},
        {"id": f"{p}_c5", "from_block_id": f"{p}_b4", "to_block_id": f"{p}_b5", "label": ""},
    ])
    r = client.post(f"/diagrams/{did}/generate")
    assert r.status_code == 200
    pseudo = r.json()["pseudocode"]
    assert "a > 0" in pseudo

def test_generate_pseudocode_while():
    did = make_simple_diagram("While pseudocode")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "OPERATION", "content": "i := 1", "position_x": 0, "position_y": 80},
        {"id": f"{p}_b3", "type": "WHILE", "content": "i <= 10", "position_x": 0, "position_y": 160},
        {"id": f"{p}_b4", "type": "OPERATION", "content": "i := i + 1", "position_x": 0, "position_y": 240},
        {"id": f"{p}_b5", "type": "STOP", "content": "", "position_x": 0, "position_y": 340},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b2", "label": ""},
        {"id": f"{p}_c2", "from_block_id": f"{p}_b2", "to_block_id": f"{p}_b3", "label": ""},
        {"id": f"{p}_c3", "from_block_id": f"{p}_b3", "to_block_id": f"{p}_b4", "label": "TAK"},
        {"id": f"{p}_c4", "from_block_id": f"{p}_b4", "to_block_id": f"{p}_b3", "label": ""},
        {"id": f"{p}_c5", "from_block_id": f"{p}_b3", "to_block_id": f"{p}_b5", "label": "NIE"},
    ])
    r = client.post(f"/diagrams/{did}/generate")
    assert r.status_code == 200
    pseudo = r.json()["pseudocode"]
    assert "i <= 10" in pseudo

def test_generate_pseudocode_indentation():
    did = make_simple_diagram("Indentation test")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "CONDITION", "content": "x > 0", "position_x": 100, "position_y": 80},
        {"id": f"{p}_b3", "type": "OPERATION", "content": "y := x * 2", "position_x": 0, "position_y": 160},
        {"id": f"{p}_b4", "type": "OPERATION", "content": "y := 0", "position_x": 200, "position_y": 160},
        {"id": f"{p}_b5", "type": "STOP", "content": "", "position_x": 100, "position_y": 260},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b2", "label": ""},
        {"id": f"{p}_c2", "from_block_id": f"{p}_b2", "to_block_id": f"{p}_b3", "label": "TAK"},
        {"id": f"{p}_c3", "from_block_id": f"{p}_b2", "to_block_id": f"{p}_b4", "label": "NIE"},
        {"id": f"{p}_c4", "from_block_id": f"{p}_b3", "to_block_id": f"{p}_b5", "label": ""},
        {"id": f"{p}_c5", "from_block_id": f"{p}_b4", "to_block_id": f"{p}_b5", "label": ""},
    ])
    r = client.post(f"/diagrams/{did}/generate")
    assert r.status_code == 200
    pseudo = r.json()["pseudocode"]
    lines = pseudo.split("\n")
    indented = [l for l in lines if l.startswith("  ")]
    assert len(indented) > 0

def test_export_json():
    did = make_simple_diagram("Export test")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "START", "content": "", "position_x": 0, "position_y": 0},
        {"id": f"{p}_b2", "type": "STOP", "content": "", "position_x": 100, "position_y": 0},
    ], [
        {"id": f"{p}_c1", "from_block_id": f"{p}_b1", "to_block_id": f"{p}_b2", "label": ""},
    ])
    r = client.post(f"/diagrams/{did}/export?format=json")
    assert r.status_code == 200
    assert "application/json" in r.headers["content-type"]
    data = r.json()
    assert "blocks" in data
    assert "connections" in data

def test_generate_fails_on_invalid():
    did = make_simple_diagram("Invalid for generate")
    p = uid()
    save_blocks(did, [
        {"id": f"{p}_b1", "type": "OPERATION", "content": "x := 1", "position_x": 0, "position_y": 0},
    ], [])
    r = client.post(f"/diagrams/{did}/generate")
    assert r.status_code == 422

def test_health_endpoint():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_create_and_get_diagram():
    r = client.post("/diagrams", json={"name": "Test diagram", "description": "desc"})
    assert r.status_code == 201
    did = r.json()["id"]
    r2 = client.get(f"/diagrams/{did}")
    assert r2.status_code == 200
    assert r2.json()["name"] == "Test diagram"

def test_delete_diagram():
    r = client.post("/diagrams", json={"name": "To delete", "description": ""})
    did = r.json()["id"]
    r2 = client.delete(f"/diagrams/{did}")
    assert r2.status_code == 204
    r3 = client.get(f"/diagrams/{did}")
    assert r3.status_code == 404
