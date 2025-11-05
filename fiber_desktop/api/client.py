# api/client.py
import requests

BASE_URL = "http://127.0.0.1:8000"

def login(username, password):
    response = requests.post(f"{BASE_URL}/login", json={"username": username, "password": password})
    response.raise_for_status()
    return response.json()

def get_users():
    response = requests.get(f"{BASE_URL}/users")
    response.raise_for_status()
    return response.json()

def add_user(username, password, role="technician"):
    response = requests.post(f"{BASE_URL}/add_user", json={"username": username, "password": password, "role": role})
    response.raise_for_status()
    return response.json()

def get_nodes():
    response = requests.get(f"{BASE_URL}/nodes")
    response.raise_for_status()
    return response.json()

def add_node(name, node_type):
    response = requests.post(f"{BASE_URL}/nodes", json={"name": name, "type": node_type})
    response.raise_for_status()
    return response.json()

def get_lines():
    response = requests.get(f"{BASE_URL}/full_lines")
    response.raise_for_status()
    return response.json()

def add_line(name, from_node, to_node, stages):
    response = requests.post(f"{BASE_URL}/lines", json={
        "name": name,
        "from_node": from_node,
        "to_node": to_node,
        "stages": stages
    })
    response.raise_for_status()
    return response.json()

def update_line(line_id, line_data):
    response = requests.put(f"{BASE_URL}/lines/{line_id}", json=line_data)
    response.raise_for_status()
    return response.json()

def delete_line(line_id):
    response = requests.delete(f"{BASE_URL}/lines/{line_id}")
    response.raise_for_status()
    return response.json()
def get_full_lines():
    response = requests.get(f"{BASE_URL}/full_lines")
    response.raise_for_status()
    return response.json()
def delete_node(node_id):
    response = requests.delete(f"{BASE_URL}/nodes/{node_id}")
    response.raise_for_status()
    return response.json()