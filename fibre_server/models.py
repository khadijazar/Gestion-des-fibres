from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, relationship



Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    role = Column(String)

class Node(Base):
    __tablename__ = "nodes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    type = Column(String)  # autocommutateur, répartiteur, chambre, département

class Line(Base):
    __tablename__ = "lines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    from_node = Column(Integer, ForeignKey("nodes.id"))
    to_node = Column(Integer, ForeignKey("nodes.id"))

    stages = relationship("Stage", back_populates="line")

class Stage(Base):
    __tablename__ = "stages"

    id = Column(Integer, primary_key=True, index=True)
    line_id = Column(Integer, ForeignKey("lines.id"))
    node_id = Column(Integer, ForeignKey("nodes.id"))
    order = Column(Integer)  # position in the path

    line = relationship("Line", back_populates="stages")
    node = relationship("Node")
class Connection(Base):
    __tablename__ = "connections"

    id = Column(Integer, primary_key=True, index=True)
    from_node = Column(Integer, ForeignKey("nodes.id"))
    to_node = Column(Integer, ForeignKey("nodes.id"))

    from_node_relation = relationship("Node", foreign_keys=[from_node])
    to_node_relation = relationship("Node", foreign_keys=[to_node])