from fastapi import FastAPI,APIRouter,HTTPException,status,Depends,Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from configuartion import collection
from database.schemas import all_tasks
from database.model import Todo, Login
from bson.objectid import ObjectId
from datetime import datetime
from utility import create_jwt_token, verify_jwt_token

app = FastAPI()
router = APIRouter()
security = HTTPBearer()

# Dummy user database for demonstration
fake_users_db = {
    "johndoe": {"username": "johndoe", "password": "secretpassword"}
}


async def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)):
    token = credentials.credentials
    payload = verify_jwt_token(token)
    print("Payload:" , payload)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    return payload

@router.get("/")
async def get_all_todos():
    data = collection.find({"is_deleted": False})
    return all_tasks(data)

@router.post("/")
async def create_task(new_task : Todo):
    try:
        resp = collection.insert_one(dict(new_task))
        return {"status_code" : 200, "id": str(resp.inserted_id)}
    except Exception as e:
        return HTTPException(status_code=500,detail=f"Some error occured {e}")
    
@router.put("/{task_id}")

async def update_task(task_id: str, updated_task: Todo):
    try:
        id = ObjectId(task_id)
        existing_doc = collection.find_one({"_id":id,"is_deleted": False})
        if not existing_doc:
            return  HTTPException(status_code=404, detail="Task does not exist or already deleted")
        updated_task.updated_at = datetime.timestamp(datetime.now())
        resp = collection.update_one({"_id": id}, {"$set": dict(updated_task)})
        return {"status_code": 200, "message": "Task updated successfully"}
    except HTTPException as e:
        return HTTPException(status_code=500,detail=f"Some error occured {e}")
    
@router.delete("/{task_id}")   
async def delete_task(task_id: str):
    try:
        id = ObjectId(task_id)
        existing_doc = collection.find_one({"_id":id,"is_deleted": False})
        if not existing_doc:
            return HTTPException(status_code=404, detail="Task does not exist or already deleted")
        resp = collection.update_one({"_id": id}, {"$set": {"is_deleted": True}})
        return {"status_code": 200, "message": "Task deleted successfully"}
    except HTTPException as e:
        return HTTPException(status_code=500,detail=f"Some error occured {e}")

@router.post("/login")
async def login(user: Login):
    print(user)
    db_user = fake_users_db.get(user.username)
    if not db_user or db_user["password"] != user.password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
            )
        
    token_data = {"sub": user.username}
    token = create_jwt_token(data=token_data)

    return {"access_token": token, "token_type": "bearer"}

@app.get("/protected")
async def protected_route(current_user: dict = Depends(get_current_user)):
    return {"message": f"Hello, {current_user['sub']}! You are authenticated."}

app.include_router(router)