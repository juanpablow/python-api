import uuid
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="API Python com FastAPI", description="API simples com operações CRUD"
)


class User(BaseModel):
    id: Optional[str] = None
    name: str
    email: str
    age: int


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None


users_db: List[dict] = []


@app.get("/users", response_model=List[User])
async def get_users():
    return users_db


@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: str):
    for user in users_db:
        if user["id"] == user_id:
            return user
    raise HTTPException(status_code=404, detail="Usuário não encontrado")


@app.post("/users", response_model=User)
async def create_user(user: User):
    user_id = str(uuid.uuid4())
    user_dict = user.dict()
    user_dict["id"] = user_id

    for existing_user in users_db:
        if existing_user["email"] == user.email:
            raise HTTPException(status_code=400, detail="Email já está em uso")

    users_db.append(user_dict)
    return user_dict


@app.put("/users/{user_id}", response_model=User)
async def update_user(user_id: str, user_update: UserUpdate):
    for i, user in enumerate(users_db):
        if user["id"] == user_id:
            update_data = user_update.dict(exclude_unset=True)

            if "email" in update_data:
                for other_user in users_db:
                    if (
                        other_user["id"] != user_id
                        and other_user["email"] == update_data["email"]
                    ):
                        raise HTTPException(
                            status_code=400, detail="Email já está em uso"
                        )

            users_db[i].update(update_data)
            return users_db[i]

    raise HTTPException(status_code=404, detail="Usuário não encontrado")


# Endpoint DELETE - Remover usuário
@app.delete("/users/{user_id}")
async def delete_user(user_id: str):
    for i, user in enumerate(users_db):
        if user["id"] == user_id:
            deleted_user = users_db.pop(i)
            return {"message": f"Usuário {deleted_user['name']} removido com sucesso"}

    raise HTTPException(status_code=404, detail="Usuário não encontrado")


@app.get("/")
async def root():
    return {"message": "API Working"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
