import os
import json
import boto3
from datetime import datetime, timedelta

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from sqlalchemy.orm import Session
from jose import JWTError, jwt
from passlib.context import CryptContext
from elasticsearch_dsl import Q
from elasticsearch_dsl.connections import connections

from . import models, schemas
from .database import engine, get_db
from .utils import strip_diacritics


models.Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Ibhath API",
    description="API for multi-user Arabic PDF Search",
    version="1.0.0"
)

# CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Security & Authentication ---
SECRET_KEY = os.environ.get("SECRET_KEY", "dev_only")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- AWS & Elasticsearch Clients ---
s3_client = boto3.client('s3')
sqs_client = botoe3.client('sqs')
connections.create_connection(hosts=[{'host': os.environ.get("ELASTICSEARCH_HOST", "es"), 'port': 9200}])

S3_BUCKET_NAME = os.environ.get("S3_BUCKET")
SQS_QUEUE_URL = os.environ.get("SQS_QUEUE_URL")


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = schemas.TokenData(email=email)
    except JWTError:
        raise credentials_exception
    
    user = db.query(models.User).filter(models.User.email == token_data.email).first()
    if user is None:
        raise credentials_exception
    return user

# ============================================ #
#                API Endpoints                 #
# ============================================ #

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Standard OAuth2 login endpoint to get a JWT token."""
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/users/", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Endpoint to create a new user."""
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = get_password_hash(user.password)
    new_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.get("/users/me", response_model=schemas.UserResponse)
async def read_users_me(current_user: schemas.UserResponse = Depends(get_current_user)):
    """Endpoint to verify token and get current user's data."""
    return current_user


@app.post("/upload", status_code=status.HTTP_202_ACCEPTED)
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Handles PDF uploads for the authenticated user.
    1. Uploads file to S3 under a user-specific path.
    2. Creates a document record in PostgreSQL.
    3. Sends a job message to SQS for the OCR processor.
    """
    if not all([S3_BUCKET_NAME, SQS_QUEUE_URL]):
        raise HTTPException(status_code=503, detail="Server is not configured for uploads.")
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    s3_key = f"uploads/{current_user.id}/{datetime.utcnow().timestamp()}-{file.filename}"


    try:
        s3_client.upload_fileobj(file.file, S3_BUCKET_NAME, s3_key)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload to S3: {str(e)}")


    new_document = models.Document(
        file_name=file.filename,
        s3_key=s3_key,
        owner_id=current_user.id
    )
    db.add(new_document)
    db.commit()
    db.refresh(new_document)


    message_body = {
        's3_bucket': S3_BUCKET_NAME,
        's3_key': s3_key,
        'owner_id': current_user.id,
        'document_id': new_document.id,
    }
    try:
        sqs_client.send_message(
            QueueUrl=SQS_QUEUE_URL,
            MessageBody=json.dumps(message_body)
        )
    except Exception as e:
        # Going to need to add error handling here to avoid orphaned DB records
        raise HTTPException(status_code=500, detail=f"Failed to queue file for processing: {str(e)}")

    return {"filename": file.filename, "message": "File is queued for processing."}


@app.get("/search")
async def search(
    query: str = Query(..., min_length=2),
    current_user: models.User = Depends(get_current_user)
):
    """
    Performs a diacritics-agnostic search on the Elasticsearch index,
    filtered to show results only for the currently authenticated user.
    """
    normalized_query = strip_diacritics(query)

    # Elasticsearch DSL query

    search_query = Q('bool',
        must=[
            Q('match', content_normalized=normalized_query)
        ],
        filter=[
            Q('term', owner_id=current_user.id)
        ]
    )
    
    # Defining search object
    from elasticsearch_dsl import Search
    s = Search(index='ibhath_documents').query(search_query)

    try:
        response = s.execute()
        results = [
            {"file_name": hit.file_name, "score": hit.meta.score, "snippet": "..."} 
            for hit in response
        ]
        return {"query": normalized_query, "user_id": current_user.id, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during search: {e}")
