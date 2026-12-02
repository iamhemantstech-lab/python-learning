from fastapi import FastAPI # core framework to build API
from pydantic import BaseModel # defines request, response data structure and validation
from typing import List # defines a list of values

# Note: how to run 
# 1. uvicorn main:app
# 2. uvicorn main:app --reload

app = FastAPI() # instance of fastapi

# pydantic model
class User(BaseModel):
    id: int
    name: str
    city: str
    mobile_no: int

# temporary data to store in this variable due to not connected with mysql
users: List[User] = []


@app.get("/") # this is decorator
def read_root():
    return {"message": "Welcome to API development using FASTAPI."}

@app.get("/users")
def users_list():
    return users

@app.post("/add-users")
def add_user(user: User):
    users.append(user)
    return user

@app.put("/user/{user_id}")
def update_user(user_id: int, updated_user: User):
    for index, user in enumerate(users):
        if (user.id == user_id):
            users[index] = updated_user
            return updated_user
    return {"error", "User not found"}

@app.delete("/user/{user_id}")
def delete_user(user_id: int):
    for index, user in enumerate(users):
        if user.id == user_id:
            deleted_user = users.pop(index)
            return deleted_user
    return {"error", "User not found"}



# using sqlite
# import sqlite3
# from fastapi import FastAPI, HTTPException # core framework to build API
# from pydantic import BaseModel # defines request, response data structure and validation
# from typing import List # defines a list of values

# DB_NAME = "usercrud.db"

# def get_db():
#     conn = sqlite3.connect(DB_NAME)
#     conn.row_factory = sqlite3.Row  # 👈 Lets us convert rows cleanly with dict(row)!
#     return conn

# def init_db():
#     with get_db() as con:
#         con.execute('''
#             CREATE TABLE IF NOT EXISTS users (
#                 id INTEGER PRIMARY KEY,
#                 name TEXT NOT NUll,
#                 city Text NOT NULL,
#                 mobile_no VARCHAR NOT NULL
#             )
#         ''')
#         con.commit()

# # Note: how to run 
# # 1. uvicorn main:app
# # 2. uvicorn main:app --reload

# app = FastAPI() # instance of fastapi

# @app.on_event("startup")
# def startup():
#     init_db()

# # pydantic model
# class User(BaseModel):
#     id: int
#     name: str
#     city: str
#     mobile_no: str




# @app.get("/") # this is decorator
# def read_root():
#     return {"message": "Welcome to API development using FASTAPI."}

# @app.get("/users")
# def users_list():
#     with get_db() as conn:
#         rows = conn.execute("SELECT * FROM users").fetchall()
        
#         return [dict(row) for row in rows]
    

# @app.post("/add-users")
# def add_user(user: User):
#     try:
#         with get_db() as conn:
#             conn.execute(
#                 "INSERT INTO users (id, name, city, mobile_no) VALUES (?, ?, ?, ?)",
#                 (user.id, user.name, user.city, str(user.mobile_no))
#             )
#             conn.commit()
#         return {"message": "User created", "user": user}

#     except sqlite3.IntegrityError:
#         raise HTTPException(status_code=400, detail=f"User with id {user.id} already exists")
    

# @app.put("/user/{user_id}")
# def update_user(user_id: int, updated_user: User):
#     with get_db() as conn:
#         cusrsor = conn.execute(
#             "UPDATE users SET name = ?, city = ?, mobile_no = ? WHERE id = ?",
#             (updated_user.name, updated_user.city, updated_user.mobile_no, user_id)
#         )
#         conn.commit()
#         if cusrsor.rowcount == 0:
#             raise HTTPException(status_code=404, detail="User not found")
#     return {"message": "User updated", "user": updated_user}
    

# @app.delete("/user/{user_id}")
# def delete_user(user_id: int):
#     with get_db() as conn:
#         cursor = conn.execute(
#             "DELETE FROM users WHERE id = ?",
#             (user_id,)
#         )
#         conn.commit()
#         if cursor.rowcount == 0:
#             raise HTTPException(status_code=404, detail="User not found")
#     return {"message": f"User {user_id} deleted successfully"}
    

