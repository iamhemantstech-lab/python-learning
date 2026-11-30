# 🌿 Netra-Vision (AI-Powered Crop Disease Detection Engine)

> **"Netra" (नेत्र)** means *Eye* or *Vision* in Sanskrit and Hindi.  
> **Netra-Vision** is an intelligent agricultural pathology backend powered by **FastAPI**, **Google Gemini Multimodal Vision AI**, **Pillow (PIL)**, and **Dockerized MongoDB**. It empowers farmers, agronomists, and agricultural startups to upload plant photos, instantly diagnose foliar diseases, and receive actionable organic and chemical treatment plans.

---

## 🎯 1. Project Purpose, Aim & Goals

### 🌾 The Problem
Globally, **20% to 40% of agricultural crop yields are lost each year** to plant pests and pathogens (fungi, bacteria, viruses). In developing agricultural nations like India, smallholder farmers often lack immediate access to certified plant pathologists. By the time an extension officer visits a farm, the infection has often spread across the entire field, leading to catastrophic crop failure and financial ruin.

### 🎯 The Aim & Mission
To democratize plant pathology by placing a specialized AI agronomist into the pocket of every farmer. By simply uploading a photo of a sick leaf or crop stem from a smartphone camera, the system delivers expert-grade diagnostics within **3 to 5 seconds**.

### 🏆 Core Goals
1. **Accurate Crop & Host Identification:** Detect plant species (Apple, Tomato, Rice, Wheat, Cotton, Corn, Potato) from leaf geometry and texture.
2. **Pathogen Classification & Severity Scoring:** Identify diseases (e.g., *Apple Scab*, *Early Blight*, *Late Blight*, *Powdery Mildew*) with confidence scores and categorize damage into 5 standardized tiers: `healthy`, `mild`, `moderate`, `severe`, or `critical`.
3. **Dual Treatment Blueprints:** Provide clear, dual-action remedies:
   - **Organic / Biological remedies** for eco-friendly and export-grade farming.
   - **Chemical treatments** (fungicides/pesticides) with specific dosage, dilution instructions, and urgency schedules (`immediate`, `within_week`, `seasonal`).
4. **Batch Processing:** Allow commercial greenhouse managers and drone operators to upload batches of crop photos simultaneously.
5. **Auditable Persistence:** Automatically record every diagnosis in a containerized **MongoDB** database, enabling agricultural tracking, disease spread heatmaps, and longitudinal field monitoring.

---

## 🏛️ 2. Project Architecture

The following diagram illustrates the 6 decoupled architectural layers of Netra-Vision:

```mermaid
flowchart TD
    subgraph CLIENT["1. Client & API Consumers"]
        FARMER["Farmer Mobile App / Drone Ingestion / Swagger UI"]
    end

    subgraph GATEWAY["2. FastAPI Application Gateway (app/main.py)"]
        FASTAPI["FastAPI ASGI Engine (:8000)"]
        LIFECYCLE["Startup Lifecycle Event\n(init_db: Index on analysis_id)"]
        FASTAPI --> LIFECYCLE
    end

    subgraph ROUTERS["3. Routing Layer (app/routes/analyse.py)"]
        R_POST["POST /analyse/ (Single Image)"]
        R_BATCH["POST /analyse/batch (Batch Images)"]
        R_GET_ALL["GET /analyses (List History)"]
        R_GET_ONE["GET /analyses/{analysis_id} (Fetch by ID)"]
    end

    subgraph CV_PIPELINE["4. Computer Vision Pre-Processing (app/services/image.py)"]
        VALIDATOR["validate_image()\n• MIME Check (image/jpeg, png)\n• Size Limit (<= 15MB)\n• PIL Binary Integrity"]
        RESIZER["resize_image_if_needed()\n• Max Dimension: 2048px\n• Aspect-Ratio Preserving Downsample"]
        STAGING["save_image()\n• Cryptographic UUID Renaming\n• Local Staging in app/uploads/"]
    end

    subgraph AI_ENGINE["5. Multimodal Vision Intelligence (app/services/vision.py)"]
        BASE64_ENC["Base64 Byte Encoder"]
        PROMPT_TEMPL["CROP_ANALYSIS_PROMPT\n(Agricultural Scientist Persona)"]
        GEMINI_CLIENT["Google GenAI SDK (gemini-3.5-flash-lite)"]
        STRIPPER["Markdown Codeblock Stripper & JSON Parser"]
        
        BASE64_ENC --> GEMINI_CLIENT
        PROMPT_TEMPL --> GEMINI_CLIENT
        GEMINI_CLIENT --> STRIPPER
    end

    subgraph PERSISTENCE["6. Containerized Database Layer (Docker Compose)"]
        MONGO[("MongoDB Engine (:27017)\nDatabase: netravisiondb")]
        COLL[("analyses Collection\n(Unique B-Tree Index: analysis_id)")]
        VOL[("netra_mongodb_data Volume\n(Host Disk Persistence)")]
        
        MONGO <--> VOL
        MONGO --> COLL
    end

    %% Flow Connections
    FARMER -->|HTTP POST / GET| FASTAPI
    FASTAPI --> R_POST
    FASTAPI --> R_BATCH
    FASTAPI --> R_GET_ALL
    FASTAPI --> R_GET_ONE

    R_POST & R_BATCH --> VALIDATOR
    VALIDATOR --> RESIZER
    RESIZER --> STAGING
    STAGING --> BASE64_ENC

    STRIPPER -->|Structured Disease Diagnosis| R_POST
    R_POST -->|Auto-Persist Record| COLL
    R_GET_ALL & R_GET_ONE -->|Query Records| COLL
```

---

## 🔄 3. End-to-End Execution Flow

Here is the exact lifecycle of how an uploaded plant leaf photo travels from raw bytes into an AI diagnosis and database record:

```mermaid
sequenceDiagram
    autonumber
    actor Farmer as Farmer / Client
    participant API as FastAPI Gateway (main.py)
    participant Route as routes/analyse.py
    participant ImageService as services/image.py
    participant VisionService as services/vision.py
    participant Gemini as Google Gemini AI (Cloud)
    participant DB as MongoDB Container (:27017)

    Farmer->>API: POST /analyse/ (Upload Images.jpeg)
    API->>Route: analyse_image(file)
    
    %% Phase 1: CV Pre-processing
    Note over Route,ImageService: PHASE 1: IMAGE VALIDATION & PRE-PROCESSING
    Route->>ImageService: validate_image(content, content_type)
    ImageService-->>Route: {is_valid: True, width: 940, height: 362}
    Route->>ImageService: resize_image_if_needed(content)
    Note over ImageService: Fits within 2048x2048 preserving aspect ratio
    ImageService-->>Route: processed_bytes
    Route->>ImageService: save_image(bytes, 'uploads', '{uuid}.jpeg')
    ImageService-->>Route: saved_file_path

    %% Phase 2: Multimodal AI
    Note over Route,Gemini: PHASE 2: MULTIMODAL INFERENCE & DIAGNOSIS
    Route->>VisionService: analyse_image(processed_bytes, content_type)
    Note over VisionService: Base64 encodes image + injects CROP_ANALYSIS_PROMPT
    VisionService->>Gemini: client.interactions.create(model='gemini-3.5-flash-lite', input=[prompt, image])
    Gemini-->>VisionService: Raw text response (wrapped in ```json)
    Note over VisionService: Strips ```json and ``` fences & deserializes JSON
    VisionService-->>Route: Parsed diagnosis dictionary

    %% Phase 3: Persistence
    Note over Route,DB: PHASE 3: DATABASE AUDITING & PERSISTENCE
    Route->>DB: analyses_collection.insert_one(record)
    DB-->>Route: Document saved (analysis_id indexed)

    %% Response
    Route-->>Farmer: HTTP 200 OK {analysis_id, filename, result, message}
```

---

## 📂 4. Project Directory Structure

```text
Netra-vision/
├── docker-compose.yml          # Containerized MongoDB service & persistent volume definition
├── requirements.txt            # Python dependencies (FastAPI, google-genai, pymongo, pillow)
├── Images.jpeg                 # Sample test plant image (Apple Scab infected leaf)
├── .gitignore                  # Git privacy & security guard (ignores .env, venv, uploads)
└── app/
    ├── .env                    # Local secrets & connection strings (NEVER commit to Git)
    ├── .env.example            # Public template for environment variables
    ├── config.py               # Central environment loader (MONGODB_URI, GEMINI_API_KEY)
    ├── database.py             # PyMongo client, netravisiondb selection & unique indexing
    ├── main.py                 # Central ASGI entry point, startup hooks & router assembly
    ├── routes/
    │   └── analyse.py          # HTTP controllers (POST /analyse, POST /batch, GET /analyses)
    ├── services/
    │   ├── image.py            # Pillow pre-processing (validation, aspect-ratio resizer, disk saving)
    │   └── vision.py           # Google GenAI Vision orchestration, prompts & Markdown-to-JSON parser
    └── uploads/
        └── .gitkeep            # Staged plant photos stored with sanitized UUID filenames
```

---

## 🛠️ 5. Technology Stack & Component Justification

| Layer | Technology | Version | Engineering Justification |
| :--- | :--- | :---: | :--- |
| **Web Framework** | **FastAPI** | `^0.162.0` | High-performance ASGI framework with native asynchronous support, automatic OpenAPI Swagger UI docs, and type safety. |
| **Multimodal Vision AI** | **Google GenAI SDK** | `^3.6.1` | Direct integration with `gemini-3.5-flash-lite`, offering sub-5s multimodal image reasoning, low latency, and high cost-efficiency. |
| **Image Pre-Processing** | **Pillow (PIL)** | `^10.0+` | Industrial-grade pixel manipulation: verifies file headers, prevents corrupted file attacks, and downsamples 4K drone photos to 2048px. |
| **Database Engine** | **MongoDB** | `latest` | NoSQL document database storing BSON/JSON natively, perfectly accommodating dynamic, nested AI diagnostic reports without rigid SQL migrations. |
| **Database Driver** | **PyMongo** | `^4.20.1` | The official synchronous Python driver for MongoDB featuring thread-safe internal connection pooling (up to 100 sockets). |
| **Infrastructure** | **Docker & Compose** | `Compose v2` | Containerized database provisioning ensuring 100% reproducible development and zero OS clutter. |

---

## 📡 6. Complete API Reference

Interactive Swagger documentation is available at **`http://127.0.0.1:8000/docs`**.

### 1. Single Image Crop Disease Diagnosis
* **Endpoint:** `POST /analyse/`
* **Content-Type:** `multipart/form-data`
* **Request:** `file`: Binary image file (`.jpg`, `.jpeg`, `.png`)
* **Response (HTTP 200 OK):**
```json
{
  "analysis_id": "4eba15d52ba140b0aef4c4ad90a56dd0",
  "filename": "Images.jpeg",
  "result": {
    "crop_detected": "Apple or Crabapple tree",
    "severity": "severe",
    "diseases": [
      {
        "name": "Apple Scab (Venturia inaequalis)",
        "confidence": 0.89,
        "description": "Fungal disease causing large, dark brown to black lesions with irregular borders on the leaves, leading to severe leaf necrosis and premature defoliation."
      }
    ],
    "treatments": [
      {
        "treatment_name": "Fungicide Application",
        "treatment_type": "chemical",
        "instructions": "Apply a broad-spectrum systemic or contact fungicide (such as myclobutanil or captan) according to product labels, repeating at 7-14 day intervals during wet spring weather.",
        "urgency": "immediate"
      },
      {
        "treatment_name": "Sanitation and Orchard Hygiene",
        "treatment_type": "preventive",
        "instructions": "Rake up and destroy all fallen infected leaves in autumn to reduce the overwintering fungal spore population.",
        "urgency": "within_week"
      }
    ],
    "overall_health": "The tree exhibits severe foliar damage with extensive necrotic lesions characteristic of advanced fungal infection.",
    "additional_notes": "Prune branches to improve air circulation within the canopy and ensure proper sunlight penetration to keep foliage dry."
  },
  "content_type": "image/jpeg",
  "message": "Image received, diagnosed, and saved to database."
}
```

---

### 2. Batch Image Diagnosis
* **Endpoint:** `POST /analyse/batch`
* **Content-Type:** `multipart/form-data`
* **Request:** `files`: Array of binary images
* **Response (HTTP 200 OK):**
```json
{
  "message": "Batch image processing completed and saved to database.",
  "total": 2,
  "results": [
    {
      "analysis_id": "a28fd8dc41b84b9c9bd7006df9cf76dc",
      "filename": "leaf_1.jpg",
      "result": { "crop_detected": "Tomato", "severity": "mild", ... },
      "content_type": "image/jpeg"
    },
    {
      "analysis_id": "6e19fe631a0f42cabfd5540db440172d",
      "filename": "leaf_2.jpg",
      "result": { "crop_detected": "Corn", "severity": "healthy", ... },
      "content_type": "image/jpeg"
    }
  ]
}
```

---

### 3. List All Diagnostic Audits
* **Endpoint:** `GET /analyses/` (or `GET /analyses`)
* **Response (HTTP 200 OK):**
```json
{
  "total": 1,
  "analyses": [
    {
      "analysis_id": "4eba15d52ba140b0aef4c4ad90a56dd0",
      "filename": "Images.jpeg",
      "stored_filename": "4eba15d52ba140b0aef4c4ad90a56dd0.jpeg",
      "image_path": "uploads\\4eba15d52ba140b0aef4c4ad90a56dd0.jpeg",
      "content_type": "image/jpeg",
      "created_at": "2026-11-30T15:05:08.298618",
      "result": { ... }
    }
  ]
}
```

---

### 4. Fetch Analysis by Unique ID
* **Endpoint:** `GET /analyses/{analysis_id}`
* **Response:**
  - **HTTP 200:** Returns the specific diagnosis record.
  - **HTTP 404:** Returns `{"detail": "Analysis with ID '...' not found."}` if the record does not exist.

---

### 5. Health Check
* **Endpoint:** `GET /health`
* **Response (HTTP 200 OK):**
```json
{
  "message": "Netra Vision App is running"
}
```

---

## 🚀 7. How to Run the Entire Project (From Scratch)

### Step 1: Start the MongoDB Container
Open PowerShell in the `Netra-vision` root directory:
```powershell
cd C:\Users\ADMIN\Documents\hemant-python\Netra-vision
docker compose up -d
```
* **Verify:** Run `docker ps` to verify `netra_vision_mongodb` is running on `0.0.0.0:27017->27017`.

---

### Step 2: Configure Environment Variables
Ensure [`app/.env`](app/.env) exists with your credentials:
```env
MONGODB_URI=mongodb://root:mypassword@localhost:27017
GEMINI_API_KEY=your_gemini_api_key_here
```

---

### Step 3: Start the FastAPI Backend
Navigate into the `app` folder and launch Uvicorn:
```powershell
cd C:\Users\ADMIN\Documents\hemant-python\Netra-vision\app
uvicorn main:app --reload
```
* **Server runs at:** `http://127.0.0.1:8000`
* **Interactive Swagger UI:** **`http://127.0.0.1:8000/docs`**

---

### Step 4: Test via Swagger UI
1. Open **`http://127.0.0.1:8000/docs`** in your browser.
2. Go to **`POST /analyse/`** &rarr; Click **Try it out** &rarr; Upload [`Images.jpeg`](Images.jpeg) &rarr; Click **Execute**.
3. View the live agricultural diagnosis returned by Gemini Vision and copy the returned `analysis_id`.
4. Go to **`GET /analyses/{analysis_id}`** &rarr; Paste your ID &rarr; Verify the record retrieved from MongoDB!

---

## 🔮 8. Future Roadmap: Upgrading to RAG & Drone Fleet Integration

1. **RAG Integration (Retrieval-Augmented Generation):**
   - Ingest official PDF plant disease handbooks from the **Indian Council of Agricultural Research (ICAR)** and **FAO** into a vector database (e.g., **Qdrant**).
   - After Gemini identifies the disease (*"Apple Scab"*), query Qdrant for state-approved pesticide formulations, weather conditions, and seasonal spraying bans to ground the treatment recommendations in statutory local agricultural laws.
2. **Offline Mobile Edge Inference:**
   - Deploy lightweight quantized vision models (e.g., MobileNetV4 / YOLOv11) directly onto Android devices for instant offline preliminary triage in remote rural farms without cellular reception, syncing with Netra-Vision when internet connectivity is restored.
3. **Geo-Spatial Disease Heatmaps:**
   - Add GPS latitude and longitude metadata to uploads to render interactive maps displaying regional disease outbreaks across farming districts.
