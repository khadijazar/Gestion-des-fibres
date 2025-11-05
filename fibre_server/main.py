from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from database import SessionLocal, engine
from models import Base, Node, User, Line, Stage
from pydantic import BaseModel
from typing import List

# Create tables only when needed
def create_tables():
    engine = create_engine("sqlite:///./fiber.db", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)

create_tables()

app = FastAPI()

# Dependency for DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ----------------------------
# Auth Models
# ----------------------------
class LoginRequest(BaseModel):
    username: str
    password: str

class CreateUserRequest(BaseModel):
    username: str
    password: str
    role: str  # 'admin' or 'technician'

# ----------------------------
# User Endpoints
# ----------------------------
@app.post("/login")
def login(user: LoginRequest, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if not db_user or db_user.password != user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"username": db_user.username, "role": db_user.role}

@app.post("/add_user")
def add_user(new_user: CreateUserRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == new_user.username).first():
        raise HTTPException(status_code=400, detail="User already exists")
    user = User(**new_user.dict())
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": f"User '{user.username}' created successfully", "role": user.role}

@app.get("/")
def root():
    return {"message": "Fiber Path Server is running."}

# ----------------------------
# Node Endpoints
# ----------------------------
@app.get("/nodes")
def read_nodes(db: Session = Depends(get_db)):
    return db.query(Node).all()

@app.post("/nodes")
def create_node(node: dict, db: Session = Depends(get_db)):
    new_node = Node(**node)
    db.add(new_node)
    db.commit()
    db.refresh(new_node)
    return new_node

@app.put("/nodes/{node_id}")
def update_node(node_id: int, node_data: dict, db: Session = Depends(get_db)):
    node = db.query(Node).filter(Node.id == node_id).first()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    for key, value in node_data.items():
        setattr(node, key, value)
    db.commit()
    return node

@app.delete("/nodes/{node_id}")
def delete_node(node_id: int, db: Session = Depends(get_db)):
    node = db.query(Node).filter(Node.id == node_id).first()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    db.delete(node)
    db.commit()
    return {"message": f"Node {node_id} deleted successfully"}

# ----------------------------
# Line Endpoints
# ----------------------------
class CreateLineRequest(BaseModel):
    name: str
    from_node: int
    to_node: int
    stages: List[int] = []

@app.get("/lines")
def read_lines(db: Session = Depends(get_db)):
    return db.query(Line).all()

@app.post("/lines")
def create_line(line: CreateLineRequest, db: Session = Depends(get_db)):
    new_line = Line(
        name=line.name,
        from_node=line.from_node,
        to_node=line.to_node
    )
    db.add(new_line)
    db.commit()
    db.refresh(new_line)

    for order, node_id in enumerate(line.stages):
        stage = Stage(
            line_id=new_line.id,
            node_id=node_id,
            order=order
        )
        db.add(stage)

    db.commit()

    return {
        "id": new_line.id,
        "name": new_line.name,
        "from_node": new_line.from_node,
        "to_node": new_line.to_node,
        "stages": line.stages
    }

@app.put("/lines/{line_id}")
def update_line(line_id: int, line_data: dict, db: Session = Depends(get_db)):
    line = db.query(Line).filter(Line.id == line_id).first()
    if not line:
        raise HTTPException(status_code=404, detail="Line not found")
    for key, value in line_data.items():
        if hasattr(line, key):
            setattr(line, key, value)
    db.commit()
    return line

@app.delete("/lines/{line_id}")
def delete_line(line_id: int, db: Session = Depends(get_db)):
    line = db.query(Line).filter(Line.id == line_id).first()
    if not line:
        raise HTTPException(status_code=404, detail="Line not found")

    db.query(Stage).filter(Stage.line_id == line.id).delete()
    db.delete(line)
    db.commit()
    return {"message": f"Line {line_id} and its stages deleted successfully"}

@app.get("/full_lines")
def get_full_lines(db: Session = Depends(get_db)):
    lines_data = []
    lines = db.query(Line).all()
    nodes_dict = {node.id: node.name for node in db.query(Node).all()}

    for line in lines:
        stages = db.query(Stage).filter(Stage.line_id == line.id).order_by(Stage.order).all()
        stage_names = [nodes_dict.get(stage.node_id, f"Node {stage.node_id}") for stage in stages]
        lines_data.append({
            "line_id": line.id,
            "from": nodes_dict.get(line.from_node, f"Node {line.from_node}"),
            "to": nodes_dict.get(line.to_node, f"Node {line.to_node}"),
            "stages": stage_names
        })

    return lines_data
# FastAPI route to get all technicians (Admin only)
@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [{"username": u.username, "role": u.role} for u in users]

@app.get("/lines/{line_id}")
def get_line(line_id: int, db: Session = Depends(get_db)):
    line = db.query(Line).filter(Line.id == line_id).first()
    if not line:
        raise HTTPException(status_code=404, detail="Line not found")
    return line
