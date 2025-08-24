# app/crud.py
from sqlalchemy.orm import Session
from . import models

def create_job_and_image(db: Session, file_content: bytes, filename: str, content_type: str) -> models.Job:
    """Creates a new Job record and its associated ImageStore record in one transaction."""
    new_job = models.Job(status="pending")
    db.add(new_job)
    db.flush() # Flush to assign the ID to new_job before using it

    new_image = models.ImageStore(
        job_id=new_job.id,
        filename=filename,
        content_type=content_type,
        data=file_content
    )
    db.add(new_image)
    db.commit()
    db.refresh(new_job)
    return new_job

def get_job(db: Session, job_id: str):
    return db.query(models.Job).filter(models.Job.id == job_id).first()

def get_image_data_by_job_id(db: Session, job_id: str) -> bytes:
    image_record = db.query(models.ImageStore).filter(models.ImageStore.job_id == job_id).first()
    return image_record.data if image_record else None

def update_job_status(db: Session, job_id: str, status: str):
    job = get_job(db, job_id)
    if job:
        job.status = status
        db.commit()

def mark_job_as_complete(db: Session, job_id: str, result_data: dict):
    job = get_job(db, job_id)
    if job:
        job.status = "complete"
        job.result = result_data
        db.commit()

def mark_job_as_error(db: Session, job_id: str, error_msg: str):
    job = get_job(db, job_id)
    if job:
        job.status = "error"
        job.error_message = error_msg
        db.commit()

def get_all_jobs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Job).offset(skip).limit(limit).all()