from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# variabel global
active_token = ""
mock_user = {"username": "tester_mahasiswa", "password": "securepassword", "role": "user"}
mock_item = {"id": "A01", "name": "Mechanical Keyboard", "description": "Barang elektronik"}

def test_user_registration_flow():
    res = client.post("/auth/register", json=mock_user)
    assert res.status_code == 201
    assert res.json()["status"] == "Registrasi sukses"

def test_user_login_flow():
    global active_token
    res = client.post("/auth/login", json={"username": mock_user["username"], "password": mock_user["password"]})
    assert res.status_code == 200
    active_token = res.json()["access_token"]
    assert "sim-token" in active_token

def test_item_creation_with_auth():
    headers = {"Authorization": f"Bearer {active_token}"}
    res = client.post("/items/", json=mock_item, headers=headers)
    assert res.status_code == 201
    assert res.json()["name"] == "Mechanical Keyboard"

def test_rbac_restriction_for_normal_user():
    headers = {"Authorization": f"Bearer {active_token}"}
    # coba mengakses endpoint admin dengan token user biasa
    res = client.delete("/admin/clear-users", headers=headers)
    assert res.status_code == 403
    assert res.json()["detail"] == "Akses ditolak: Memerlukan otorisasi level Admin"