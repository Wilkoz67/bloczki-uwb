from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List
import json
import io
from datetime import datetime, timezone

from ..database import get_db
from ..models import Diagram, Block, Connection, ValidationResult, ExportHistory
from ..schemas import (DiagramCreate, DiagramUpdate, DiagramOut, DiagramSummary,
                       ValidationOut, PseudocodeOut)
from ..services.validator import validate_diagram
from ..services.pseudocode import generate_pseudocode

router = APIRouter(prefix="/diagrams", tags=["diagrams"])

def diagram_to_dict(diagram: Diagram) -> dict:
    return {
        "id": diagram.id,
        "name": diagram.name,
        "description": diagram.description,
        "created_at": diagram.created_at.isoformat(),
        "updated_at": diagram.updated_at.isoformat(),
        "blocks": [
            {
                "id": b.id,
                "diagram_id": b.diagram_id,
                "type": b.type,
                "content": b.content,
                "position_x": b.position_x,
                "position_y": b.position_y
            } for b in diagram.blocks
        ],
        "connections": [
            {
                "id": c.id,
                "diagram_id": c.diagram_id,
                "from_block_id": c.from_block_id,
                "to_block_id": c.to_block_id,
                "label": c.label
            } for c in diagram.connections
        ]
    }

@router.post("", status_code=201)
def create_diagram(data: DiagramCreate, db: Session = Depends(get_db)):
    diagram = Diagram(name=data.name, description=data.description)
    db.add(diagram)
    db.commit()
    db.refresh(diagram)
    return diagram_to_dict(diagram)

@router.get("")
def list_diagrams(db: Session = Depends(get_db)):
    diagrams = db.query(Diagram).all()
    return [diagram_to_dict(d) for d in diagrams]

@router.get("/{diagram_id}")
def get_diagram(diagram_id: int, db: Session = Depends(get_db)):
    diagram = db.query(Diagram).filter(Diagram.id == diagram_id).first()
    if not diagram:
        raise HTTPException(status_code=404, detail="Diagram nie istnieje")
    return diagram_to_dict(diagram)

@router.put("/{diagram_id}")
def update_diagram(diagram_id: int, data: DiagramUpdate, db: Session = Depends(get_db)):
    diagram = db.query(Diagram).filter(Diagram.id == diagram_id).first()
    if not diagram:
        raise HTTPException(status_code=404, detail="Diagram nie istnieje")

    if data.name is not None:
        diagram.name = data.name
    if data.description is not None:
        diagram.description = data.description

    if data.blocks is not None:
        # Delete old blocks and connections
        db.query(Connection).filter(Connection.diagram_id == diagram_id).delete()
        db.query(Block).filter(Block.diagram_id == diagram_id).delete()

        for block_data in data.blocks:
            block = Block(
                id=block_data.id,
                diagram_id=diagram_id,
                type=block_data.type,
                content=block_data.content,
                position_x=block_data.position_x,
                position_y=block_data.position_y
            )
            db.add(block)

        if data.connections:
            block_ids = {b.id for b in data.blocks}
            for conn_data in data.connections:
                if conn_data.from_block_id not in block_ids or conn_data.to_block_id not in block_ids:
                    raise HTTPException(status_code=422, detail=f"Połączenie wskazuje na nieistniejący blok")
                conn = Connection(
                    id=conn_data.id,
                    diagram_id=diagram_id,
                    from_block_id=conn_data.from_block_id,
                    to_block_id=conn_data.to_block_id,
                    label=conn_data.label
                )
                db.add(conn)

    diagram.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(diagram)
    return diagram_to_dict(diagram)

@router.delete("/{diagram_id}", status_code=204)
def delete_diagram(diagram_id: int, db: Session = Depends(get_db)):
    diagram = db.query(Diagram).filter(Diagram.id == diagram_id).first()
    if not diagram:
        raise HTTPException(status_code=404, detail="Diagram nie istnieje")
    db.delete(diagram)
    db.commit()
    return Response(status_code=204)

@router.post("/{diagram_id}/validate")
def validate(diagram_id: int, db: Session = Depends(get_db)):
    diagram = db.query(Diagram).filter(Diagram.id == diagram_id).first()
    if not diagram:
        raise HTTPException(status_code=404, detail="Diagram nie istnieje")

    blocks = [{"id": b.id, "type": b.type, "content": b.content} for b in diagram.blocks]
    connections = [{"from_block_id": c.from_block_id, "to_block_id": c.to_block_id, "label": c.label} for c in diagram.connections]

    is_valid, errors = validate_diagram(blocks, connections)

    result = ValidationResult(
        diagram_id=diagram_id,
        is_valid=1 if is_valid else 0,
        errors=json.dumps(errors, ensure_ascii=False)
    )
    db.add(result)
    db.commit()

    return {"is_valid": is_valid, "errors": errors}

@router.post("/{diagram_id}/generate")
def generate(diagram_id: int, db: Session = Depends(get_db)):
    diagram = db.query(Diagram).filter(Diagram.id == diagram_id).first()
    if not diagram:
        raise HTTPException(status_code=404, detail="Diagram nie istnieje")

    blocks = [{"id": b.id, "type": b.type, "content": b.content} for b in diagram.blocks]
    connections = [{"from_block_id": c.from_block_id, "to_block_id": c.to_block_id, "label": c.label} for c in diagram.connections]

    # Validate first
    is_valid, errors = validate_diagram(blocks, connections)
    if not is_valid:
        raise HTTPException(status_code=422, detail={"errors": errors})

    try:
        pseudocode = generate_pseudocode(blocks, connections)
        return {"pseudocode": pseudocode}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{diagram_id}/export")
def export_diagram(diagram_id: int, format: str = "json", db: Session = Depends(get_db)):
    diagram = db.query(Diagram).filter(Diagram.id == diagram_id).first()
    if not diagram:
        raise HTTPException(status_code=404, detail="Diagram nie istnieje")

    export_record = ExportHistory(diagram_id=diagram_id, export_format=format)
    db.add(export_record)
    db.commit()

    data = diagram_to_dict(diagram)

    if format == "json":
        content = json.dumps(data, ensure_ascii=False, indent=2, default=str)
        return Response(
            content=content,
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=diagram_{diagram_id}.json"}
        )
    elif format == "png":
        try:
            from PIL import Image, ImageDraw, ImageFont
            img = _render_diagram_to_image(diagram)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            buf.seek(0)
            return Response(
                content=buf.read(),
                media_type="image/png",
                headers={"Content-Disposition": f"attachment; filename=diagram_{diagram_id}.png"}
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Błąd eksportu PNG: {e}")
    elif format == "pdf":
        try:
            from reportlab.pdfgen import canvas as pdf_canvas
            from reportlab.lib.pagesizes import A4
            buf = io.BytesIO()
            c = pdf_canvas.Canvas(buf, pagesize=A4)
            w, h = A4
            c.setFont("Helvetica-Bold", 16)
            c.drawString(50, h - 50, f"Diagram: {diagram.name}")
            c.setFont("Helvetica", 10)
            y = h - 80
            c.drawString(50, y, f"Opis: {diagram.description}")
            y -= 20
            c.drawString(50, y, f"Bloki: {len(diagram.blocks)}, Połączenia: {len(diagram.connections)}")
            y -= 30
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y, "Bloki:")
            y -= 15
            c.setFont("Helvetica", 10)
            for b in diagram.blocks:
                if y < 50:
                    c.showPage()
                    y = h - 50
                c.drawString(60, y, f"[{b.type}] {b.content} @ ({b.position_x:.0f}, {b.position_y:.0f})")
                y -= 15
            y -= 10
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y, "Pseudokod:")
            y -= 15
            try:
                blocks_d = [{"id": b.id, "type": b.type, "content": b.content} for b in diagram.blocks]
                conns_d = [{"from_block_id": c.from_block_id, "to_block_id": c.to_block_id, "label": c.label} for c in diagram.connections]
                is_valid, _ = validate_diagram(blocks_d, conns_d)
                if is_valid:
                    pseudo = generate_pseudocode(blocks_d, conns_d)
                    c.setFont("Courier", 9)
                    for line in pseudo.split("\n"):
                        if y < 50:
                            c.showPage()
                            y = h - 50
                        c.drawString(60, y, line)
                        y -= 12
            except:
                pass
            c.save()
            buf.seek(0)
            return Response(
                content=buf.read(),
                media_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename=diagram_{diagram_id}.pdf"}
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Błąd eksportu PDF: {e}")
    else:
        raise HTTPException(status_code=400, detail="Nieobsługiwany format. Użyj: json, png, pdf")


def _render_diagram_to_image(diagram):
    from PIL import Image, ImageDraw
    width, height = 1200, 900
    img = Image.new("RGB", (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    block_map = {}
    for b in diagram.blocks:
        x, y = int(b.position_x) + 100, int(b.position_y) + 100
        block_map[b.id] = (x, y)

        if b.type == "START" or b.type == "STOP":
            draw.ellipse([x-50, y-25, x+50, y+25], outline=(0,0,0), fill=(200,255,200))
        elif b.type == "CONDITION":
            # Diamond
            draw.polygon([(x, y-30), (x+60, y), (x, y+30), (x-60, y)], outline=(0,0,0), fill=(255,255,200))
        elif b.type == "IO":
            draw.polygon([(x-50, y-20), (x+60, y-20), (x+50, y+20), (x-60, y+20)], outline=(0,0,0), fill=(200,200,255))
        else:
            draw.rectangle([x-60, y-25, x+60, y+25], outline=(0,0,0), fill=(220,220,255))

        draw.text((x-40, y-10), f"{b.type}: {b.content[:12]}", fill=(0,0,0))

    for conn in diagram.connections:
        if conn.from_block_id in block_map and conn.to_block_id in block_map:
            x1, y1 = block_map[conn.from_block_id]
            x2, y2 = block_map[conn.to_block_id]
            draw.line([(x1, y1+25), (x2, y2-25)], fill=(0,0,0), width=2)
            if conn.label:
                mx, my = (x1+x2)//2, (y1+y2)//2
                draw.text((mx, my), conn.label, fill=(255,0,0))

    return img
