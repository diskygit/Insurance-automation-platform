import os
import sys
import asyncio
import base64
import csv
import hashlib
import uvicorn
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Dict, Any
import aiomysql
import httpx
from dotenv import load_dotenv

# --- Configuration & Setup ---

# Load environment variables from a .env file
load_dotenv()

# Simulate config.py
class CONFIG:
    debugMode = os.getenv('DEBUG_MODE', 'false').lower() == 'true'

# Database configuration, loaded from environment variables
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'user'),
    'password': os.getenv('DB_PASSWORD', 'password'),
    'db': os.getenv('DB_NAME', 'database'),
    'autocommit': True
}

pool = None

app = FastAPI()

# --- Middleware ---

# Equivalent to app.use(cors())
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        # "http://localhost:3000",
        # "http://localhost:8080",
        # "http://192.168.80.148:3000",
        "https://adpnewuat.avoninsure.com",
        "https://preacquisitively-unparenthetical-estell.ngrok-free.dev"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Lifespan Events for Database Pool ---

@app.on_event("startup")
async def startup_db_pool():
    """Create a database connection pool when the app starts with retries."""
    global pool
    max_retries = 10
    retry_delay = 5
    
    for attempt in range(1, max_retries + 1):
        try:
            print(f"Connecting to database (Attempt {attempt}/{max_retries})...")
            pool = await aiomysql.create_pool(**DB_CONFIG)
            print("Database connection pool created successfully.")
            return
        except Exception as e:
            print(f"Attempt {attempt} failed: {e}", file=sys.stderr)
            if attempt < max_retries:
                print(f"Waiting {retry_delay} seconds before retrying...")
                await asyncio.sleep(retry_delay)
            else:
                print("Max retries reached. Exiting.", file=sys.stderr)
                sys.exit(1)

@app.on_event("shutdown")
async def shutdown_db_pool():
    """Close the database connection pool when the app shuts down."""
    global pool
    if pool:
        pool.close()
        await pool.wait_closed()
        print("Database connection pool closed.")

# --- Pydantic Models for Request Bodies ---

class DocumentUpload(BaseModel):
    id: str
    doc_type: str
    file_b64: str
    file_ext: str
    mime: str | None = 'application/octet-stream'

# --- Static File Serving ---

from fastapi.responses import FileResponse

# Serve frontend files
app.mount("/assets", StaticFiles(directory="assets"), name="assets")

# Serve top-level files like config.js and questions.json
@app.get("/config.js")
async def get_config_js():
    return FileResponse('config.js')

@app.get("/questions.json")
async def get_questions_json():
    return FileResponse('questions.json')

@app.get("/")
async def read_index():
    return FileResponse('index.html')

# Equivalent to app.use('/artifacts', express.static(artifactsDir));
artifacts_dir = os.path.join(os.path.dirname(__file__), '..', 'insurance-automation', 'artifacts')
if not os.path.exists(artifacts_dir):
    os.makedirs(artifacts_dir)
app.mount("/artifacts", StaticFiles(directory=artifacts_dir), name="artifacts")

# --- API Endpoints ---

@app.post("/save")
async def save_to_csv(data: Dict[str, Any] = Body(...)):
    """(kept) Saves submission data to a CSV file."""
    print(f'Received data: {data}')
    csv_file_path = 'submissions.csv'
    try:
        file_exists = os.path.exists(csv_file_path)
        headers = list(data.keys())

        with open(csv_file_path, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            if not file_exists or os.path.getsize(csv_file_path) == 0:
                writer.writeheader()
            writer.writerow(data)

        print('...Data was written to CSV successfully')
        return JSONResponse(status_code=200, content={'message': 'Submission saved successfully!'})
    except Exception as error:
        print(f'Error writing to CSV: {error}', file=sys.stderr)
        raise HTTPException(status_code=500, detail='Failed to save submission.')

@app.post("/documents/upload")
async def document_upload(payload: DocumentUpload):
    """(NEW) Handles base64 document uploads, saves them to disk, and updates the database."""
    print('\n[+] Received document upload request...')
    try:
        # Sanitize inputs
        safe_id = str(payload.id).strip()
        safe_type = ''.join(c for c in str(payload.doc_type).strip().upper() if c.isalnum() or c == '_')
        safe_ext = ''.join(c for c in str(payload.file_ext).strip().lower() if c.isalnum())

        # Decode base64
        try:
            buffer = base64.b64decode(payload.file_b64)
        except (base64.binascii.Error, TypeError) as e:
             raise HTTPException(status_code=400, detail=f"Invalid base64 string: {e}")

        checksum = hashlib.sha256(buffer).hexdigest()

        base_dir = os.getenv('DOCS_DIR', 'docs')
        dir_path = os.path.join(os.getcwd(), base_dir, safe_id)
        os.makedirs(dir_path, exist_ok=True)
        
        file_name = f"{safe_type}.{safe_ext or 'bin'}"
        full_path = os.path.join(dir_path, file_name)
        with open(full_path, 'wb') as f:
            f.write(buffer)

        rel_path = os.path.relpath(full_path, os.getcwd()).replace('\\', '/')

        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                try:
                    await cur.execute('INSERT IGNORE INTO leads (id, insurer, status) VALUES (%s, %s, %s)', (safe_id, 'UNKNOWN', 'GATHERING_DATA'))
                    await cur.execute('UPDATE lead_documents SET path=%s, mime=%s, checksum=%s WHERE id=%s AND doc_type=%s', (rel_path, payload.mime, checksum, safe_id, safe_type))
                    
                    if cur.rowcount == 0:
                        await cur.execute('INSERT INTO lead_documents (id, doc_type, path, mime, checksum) VALUES (%s,%s,%s,%s,%s)', (safe_id, safe_type, rel_path, payload.mime, checksum))
                    
                    await cur.execute('SELECT COUNT(*) as doc_count FROM lead_documents WHERE id = %s', (safe_id,))
                    result = await cur.fetchone()
                    doc_count = result[0] if result else 0

                    if doc_count == 6:
                        await cur.execute('UPDATE leads SET status = %s WHERE id = %s', ('READY', safe_id))
                except Exception as e:
                    print(f"Database operation failed: {e}", file=sys.stderr)
                    raise HTTPException(status_code=500, detail="Database operation failed.")

        return JSONResponse(status_code=200, content={'ok': True, 'path': rel_path, 'checksum': checksum})
    except Exception as err:
        print(f'Upload error: {err}', file=sys.stderr)
        raise HTTPException(status_code=500, detail=str(err))

@app.get("/quotes/status/{id}")
async def get_quote_status(id: str):
    """Checks the artifacts directory for a generated quote PDF across all matching folders."""
    if not id:
        raise HTTPException(status_code=400, detail={'status': 'error', 'message': 'Missing ID'})
    
    # Debug print to terminal
    print(f"\n[?] Checking quote status for ID: {id}")
    
    try:
        # Get all subfolders that start with the ID
        subfolders = [d for d in os.listdir(artifacts_dir) 
                      if os.path.isdir(os.path.join(artifacts_dir, d)) and d.lower().startswith(id.lower())]
        
        if not subfolders:
            print(f"[-] No folders found starting with {id}")
            return JSONResponse(content={'status': 'pending'})

        print(f"[+] Found {len(subfolders)} matching folders: {subfolders}")

        # Check each matching folder for the quote PDF
        for folder in subfolders:
            folder_path = os.path.join(artifacts_dir, folder)
            files = os.listdir(folder_path)
            quote_file = next((f for f in files if f.lower().startswith(id.lower()) and '_quote.pdf' in f.lower()), None)
            
            if quote_file:
                relative_path = os.path.join(folder, quote_file).replace('\\', '/')
                print(f"[!] QUOTE READY: {relative_path}")
                return JSONResponse(content={'status': 'ready', 'path': relative_path})

        print(f"[-] Folders found but no PDF yet for {id}")
        return JSONResponse(content={'status': 'pending'})
            
    except Exception as error:
        print(f'[X] Error checking for quote: {error}', file=sys.stderr)
        return JSONResponse(content={'status': 'error', 'message': str(error)}, status_code=500)

@app.post("/leads/update")
async def update_lead_from_ocr(data: Dict[str, Any] = Body(...)):
    """(NEW) Receives OCR data and performs a dynamic UPSERT on the 'leads' table."""
    print('\n[+] Received lead update request with OCR data...')
    print(f'Received OCR Data: {data}')

    # --- FIX: Prevent Mulkiya from overwriting License Expiry ---
    if data.get('document_type') == 'MULKIYA_FRONT' and 'license_expiry_date' in data:
        print("INFO: Detected MULKIYA_FRONT, removing 'license_expiry_date' to prevent overwrite.")
        # Optionally, you could move it to another field if the DB schema supports it
        # For now, we'll just remove it as requested by the user implicitly.
        del data['license_expiry_date']
    # --- END FIX ---

    # Check for document mismatch error from n8n
    if 'error' in data and isinstance(data.get('error'), dict):
        n8n_error_message = data['error'].get('error', 'Unknown document processing error.')
        # Raise a 400 Bad Request, which the frontend will catch
        raise HTTPException(status_code=400, detail={'ok': False, 'error': n8n_error_message})

    lead_id = data.get('id')
    if not lead_id:
        raise HTTPException(status_code=400, detail={'ok': False, 'error': 'Missing "id" in the response.'})

    allowed_columns = [
        'insurer', 'status', 'note', 'full_name', 'email', 'mobile', 'dob', 'gender', 'nationality', 'nationality_code',
        'address', 'city', 'po_box', 'emirates_id', 'emirates_id_expiry', 'license_number', 'license_issue_date',
        'license_expiry_date', 'license_issue_place', 'tcf_number', 'policy_type', 'insurance_type', 'claim_free_years',
        'ncb', 'current_insurer', 'policy_start_date', 'dni_scheme', 'source', 'marital_status', 'remark',
        'vehicle_make', 'vehicle_model', 'vehicle_year', 'chassis_no', 'engine_number', 'vehicle_color', 'vehicle_mileage',
        'vehicle_usage', 'passenger_count', 'weight_empty', 'weight_full', 'registration_place', 'registration_issue_place',
        'transaction_type', 'registered_type', 'plate_source', 'plate_code', 'plate_number', 'first_reg_date',
        'previous_policy_type', 'previous_policy_expiry', 'previous_policy_number', 'region', 'emirates_city', 'profession_type','resident_status','po_box_location', 'driver_occupation'
    ]

    filtered_data = {key: value for key, value in data.items() if key in allowed_columns}
    
    data_for_upsert = {'id': lead_id}
    data_for_upsert.update(filtered_data)
    
    if 'insurer' not in data_for_upsert:
        data_for_upsert['insurer'] = 'ADAMJEE'
    
    insert_columns = ', '.join([f'`{col}`' for col in data_for_upsert.keys()])
    insert_placeholders = ', '.join(['%s'] * len(data_for_upsert))
    insert_values = tuple(v.strip() if isinstance(v, str) else v for v in data_for_upsert.values())

    on_duplicate_updates = [f'`{key}` = VALUES(`{key}`)' for key in filtered_data.keys() if key != 'id']

    if not on_duplicate_updates:
        on_duplicate_update_clause = "`id` = VALUES(`id`)"
    else:
        on_duplicate_update_clause = ", ".join(on_duplicate_updates)

    upsert_sql = f"INSERT INTO leads ({insert_columns}) VALUES ({insert_placeholders}) ON DUPLICATE KEY UPDATE {on_duplicate_update_clause}"

    if CONFIG.debugMode:
        print('DEBUG: upsert_sql:', upsert_sql)
        print('DEBUG: insert_values:', insert_values)

    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            try:
                await cur.execute(upsert_sql, insert_values)
                return JSONResponse(status_code=200, content={'ok': True, 'message': f'Lead {lead_id} UPSERTED.'})
            except Exception as err:
                print(f'Database UPSERT error: {err}', file=sys.stderr)
                raise HTTPException(status_code=500, detail={'ok': False, 'error': 'Failed to UPSERT lead in database.'})

@app.post("/proxy/n8n/motor")
async def proxy_n8n(data: Dict[str, Any] = Body(...)):
    """Proxies the request to the HTTP n8n webhook to avoid Mixed Content errors."""
    target_url = "http://44.192.78.150:5678/webhook/motor23"
    print(f"Proxying request to {target_url}...")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(target_url, json=data, timeout=60.0)
            if response.status_code >= 400:
                print(f"n8n returned error: {response.text}")
                raise HTTPException(status_code=response.status_code, detail=f"n8n error: {response.text}")
            
            try:
                return response.json()
            except:
                # If response is not JSON, wrap it or return as is (but JSONResponse expects dict)
                # n8n typically returns JSON. If unrelated, we can just return a success wrapper.
                return JSONResponse(content={"ok": True, "message": "Forwarded successfully", "response": response.text})
        except httpx.RequestError as e:
            print(f"Proxy connection error: {e}")
            raise HTTPException(status_code=500, detail=f"Proxy connection failed: {str(e)}")

# --- Main entry point to run the server ---
if __name__ == "__main__":
    port = int(os.getenv("PORT", 3000))
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=True)
