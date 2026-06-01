# CloudSync — S3 File Upload API
### A [Vantaverse](https://vantaverse.site) Product

A FastAPI web app to upload, view, and delete files from AWS S3 with a drag-and-drop UI.

## Features

- Upload multiple images via drag-and-drop or file picker
- View all uploaded images from S3
- Delete single or multiple files
- Public S3 URL returned after each upload

## Requirements

- Python 3.8+
- AWS S3 bucket with public-read ACL enabled

## Setup

**1. Clone the repo**

```bash
git clone <repo-url>
cd S3fast_api
```

**2. Create and activate virtual environment**

```bash
# Create venv
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

Copy `.env.example` to `.env` and fill in your AWS credentials:

```bash
cp .env.example .env   # Mac/Linux
copy .env.example .env  # Windows
```

```env
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
AWS_STORAGE_BUCKET_NAME=your_bucket_name
AWS_S3_REGION_NAME=us-east-1
```

**5. Run the server**

```bash
uvicorn main:app --reload
```

App will be available at `http://127.0.0.1:8000`

> To deactivate the venv when done: run `deactivate`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Upload UI (HTML) |
| POST | `/` | Upload a file |
| GET | `/images` | List all images (JSON) |
| DELETE | `/files/{file_key}` | Delete a single file |
| POST | `/files/delete-multiple` | Delete multiple files |

Interactive API docs: `http://127.0.0.1:8000/docs`

## Project Structure

```
S3fast_api/
├── main.py           # FastAPI app
├── templates/
│   └── index.html    # Upload UI
├── requirements.txt
├── .env              # AWS credentials (not committed)
├── .env.example      # Credentials template
├── .gitignore
└── README.md
```

---

&copy; 2026 **[Vantaverse](https://vantaverse.site)**. All rights reserved.
