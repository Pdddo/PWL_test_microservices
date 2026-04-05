from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel

app = FastAPI()

users_memory_db = {}
items_memory_db = {}

class UserSchema(BaseModel):
    username: str
    password: str
    role: str = "user"

class ItemSchema(BaseModel):
    id: str
    name: str
    description: str

def verify_token(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Header Authorization tidak ditemukan")
    return authorization.replace("Bearer ", "")

@app.post("/auth/register", status_code=201)
def register_user(user: UserSchema):
    if user.username in users_memory_db:
        raise HTTPException(status_code=400, detail="Username sudah terdaftar")
    users_memory_db[user.username] = user
    return {"user": user.username, "status": "Registrasi sukses"}

@app.post("/auth/login")
def login_user(credentials: dict):
    uname = credentials.get("username")
    pwd = credentials.get("password")
    
    if uname in users_memory_db and users_memory_db[uname].password == pwd:
        user_role = users_memory_db[uname].role

        return {"access_token": f"sim-token|{uname}|{user_role}"}
    
    raise HTTPException(status_code=401, detail="Kredensial tidak valid")

@app.post("/items/", status_code=201)
def add_item(item: ItemSchema, token: str = Depends(verify_token)):
    items_memory_db[item.id] = item
    return item

@app.get("/items/{item_id}")
def get_item(item_id: str, token: str = Depends(verify_token)):
    if item_id in items_memory_db:
        return items_memory_db[item_id]
    raise HTTPException(status_code=404, detail="Data tidak ditemukan dalam sistem")

@app.delete("/admin/clear-users")
def purge_all_users(token: str = Depends(verify_token)):
    # Validasi RBAC dengan logika split string
    if not token.endswith("|admin"):
        raise HTTPException(status_code=403, detail="Akses ditolak: Memerlukan otorisasi level Admin")
    
    users_memory_db.clear()
    return {"status": "Seluruh data pengguna telah dihapus"}