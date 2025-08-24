# main.py
import asyncio
import tempfile
import os

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks, Depends
from sqlalchemy.orm import Session

# Import your application's components
from app import models, schemas, crud
from app.database import engine, SessionLocal, get_db
# This should be your agent code
from image_agent import agent as FoodVisionLoggerAgent 

# Create database tables on startup (for development)
# For production, you should use a migration tool like Alembic
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- Background Task ---

async def process_image(job_id: str):
    """Background task to retrieve image from DB and analyze it."""
    print(f"Starting analysis for job_id: {job_id}")
    
    db = SessionLocal()
    
    try:
        # 1. Update status to 'processing'
        crud.update_job_status(db, job_id=job_id, status="processing")
        
        # 2. Retrieve image data from the database
        image_bytes = crud.get_image_data_by_job_id(db, job_id=job_id)
        if not image_bytes:
            raise ValueError("Image data not found in DB for this job.")
            
        # 3. Write bytes to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
            tmp.write(image_bytes)
            image_path = tmp.name
            
        print(f"Image for job {job_id} saved to temporary path: {image_path}")
        
        # 4. FIXED: Call the function directly instead of through agent.tools
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, analyze_and_log_food_from_image, image_path)
        
        # 5. Process the result
        if result.get("success"):
            crud.mark_job_as_complete(db, job_id=job_id, result_data=result["logged_data"])
            print(f"Job {job_id} completed successfully.")
        else:
            error_message = result.get("error", "Unknown agent failure")
            crud.mark_job_as_error(db, job_id=job_id, error_msg=error_message)
            print(f"Job {job_id} failed: {error_message}")
            
    except Exception as e:
        print(f"Exception during processing for job {job_id}: {e}")
        crud.mark_job_as_error(db, job_id=job_id, error_msg=str(e))
        
    finally:
        # Cleanup
        if 'image_path' in locals() and os.path.exists(image_path):
            os.remove(image_path)
        db.close()

# --- API Endpoints ---

@app.post("/food", response_model=schemas.JobCreatedResponse)
async def log_food(
    background_tasks: BackgroundTasks, 
    file: UploadFile = File(...), 
    db: Session = Depends(get_db)
):
    """
    Receives a food photo, saves it to the database, creates a processing job,
    and immediately returns the job_id.
    """
    # 1. Read file content
    file_content = await file.read()
    
    # 2. Create the job and store the image in the DB in a single transaction
    new_job = crud.create_job_and_image(
        db=db,
        file_content=file_content,
        filename=file.filename,
        content_type=file.content_type
    )

    # 3. Add the processing task to the background
    background_tasks.add_task(process_image, new_job.id)
    
    print(f"Job created with ID: {new_job.id}. Handed off to background process.")
    
    # 4. Immediately return the job ID
    return {"job_id": new_job.id}


@app.get("/result/{job_id}", response_model=schemas.JobResultResponse)
async def get_result(job_id: str, db: Session = Depends(get_db)):
    """Poll this endpoint to get the status and result of a job."""
    job = crud.get_job(db, job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    return {
        "job_id": job.id,
        "status": job.status,
        "created_at": job.created_at,
        "result": job.result,
        "error": job.error_message
    }


@app.get("/jobs")
async def list_jobs(db: Session = Depends(get_db)):
    """List all jobs (for debugging/admin)."""
    jobs = crud.get_all_jobs(db)
    return jobs