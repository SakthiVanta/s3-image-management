from fastapi import FastAPI, File, UploadFile, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
import boto3
import os
from uuid import uuid4
from typing import List
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="CloudSync",
    description="S3 file upload and management API by [Vantaverse](https://vantaverse.site)",
    version="1.0.0",
)
templates = Jinja2Templates(directory="templates")

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_STORAGE_BUCKET_NAME = os.getenv("AWS_STORAGE_BUCKET_NAME")
AWS_S3_REGION_NAME = os.getenv("AWS_S3_REGION_NAME", "us-east-1")

s3_client = boto3.client(
    "s3",
    region_name=AWS_S3_REGION_NAME,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)

class DeleteFilesRequest(BaseModel):
    file_keys: List[str]

@app.get("/", response_class=HTMLResponse)
def form_page(request: Request):
    try:
        response = s3_client.list_objects_v2(
            Bucket=AWS_STORAGE_BUCKET_NAME,
            Prefix="uploads/"
        )
        files = []
        if "Contents" in response:
            for obj in response["Contents"]:
                file_key = obj["Key"]
                file_name = os.path.basename(file_key)
                file_url = f"https://{AWS_STORAGE_BUCKET_NAME}.s3.{AWS_S3_REGION_NAME}.amazonaws.com/{file_key}"
                files.append({"key": file_key, "name": file_name, "url": file_url})
        return templates.TemplateResponse("index.html", {
            "request": request,
            "image_url": None,
            "files": files,
            "error": None
        })
    except Exception as e:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "image_url": None,
            "files": [],
            "error": str(e)
        })

@app.post("/")
async def upload_file(file: UploadFile = File(...)):
    file_key = f"uploads/{uuid4().hex}_{file.filename}"

    try:
        s3_client.upload_fileobj(
            file.file,
            AWS_STORAGE_BUCKET_NAME,
            file_key,
            ExtraArgs={
                "ACL": "public-read",
                "ContentType": file.content_type
            }
        )
        image_url = f"https://{AWS_STORAGE_BUCKET_NAME}.s3.{AWS_S3_REGION_NAME}.amazonaws.com/{file_key}"
        return JSONResponse(content={
            "image_url": image_url,
            "file_key": file_key
        })
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)

@app.get("/images")
async def get_images():
    try:
        response = s3_client.list_objects_v2(
            Bucket=AWS_STORAGE_BUCKET_NAME,
            Prefix="uploads/"
        )
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
        images = []
        if "Contents" in response:
            for obj in response["Contents"]:
                file_key = obj["Key"]
                file_name = os.path.basename(file_key)
                if os.path.splitext(file_name)[1].lower() in image_extensions:
                    file_url = f"https://{AWS_STORAGE_BUCKET_NAME}.s3.{AWS_S3_REGION_NAME}.amazonaws.com/{file_key}"
                    images.append({"key": file_key, "name": file_name, "url": file_url})
        return JSONResponse(content={"images": images})
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)

@app.delete("/files/{file_key:path}")
async def delete_file(file_key: str):
    try:
        s3_client.delete_object(Bucket=AWS_STORAGE_BUCKET_NAME, Key=file_key)
        return {"message": "File deleted successfully"}
    except Exception as e:
        return {"error": str(e)}

@app.post("/files/delete-multiple")
async def delete_multiple_files(delete_request: DeleteFilesRequest):
    try:
        objects = [{"Key": key} for key in delete_request.file_keys]
        s3_client.delete_objects(
            Bucket=AWS_STORAGE_BUCKET_NAME,
            Delete={"Objects": objects}
        )
        return {"message": f"{len(delete_request.file_keys)} files deleted successfully"}
    except Exception as e:
        return {"error": str(e)}
