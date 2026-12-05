
from fastapi import FastAPI, HTTPException, Depends
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import select


from app.database import get_db
from app.db_models import JobModel

from app.routers import job


# Pydantic model
class JobCreate(BaseModel):
    title: str = Field(min_length=3, max_length=50)
    company: str = Field(min_length=2, max_length=50)
    location: str = Field(min_length=2)
    salary: int = Field(gt=0, le=1000000)
    description: Optional[str] = None

class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    company: str
    location: str
    salary: int
    description: Optional[str] = None

class JobUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=50)
    company: Optional[str] = Field(default=None, min_length=2, max_length=50)
    location: Optional[str] = Field(default=None, min_length=2)
    salary: Optional[int] = Field(default=None, gt=0, le=1000000)
    description: Optional[str] = None


    
app = FastAPI(
    title="HireHub API",
    description="Job Recruitment Platform API",
    version="1.0.0"
)

app.include_router(job.router)

@app.exception_handler(RequestValidationError)

async def validation_exception_handler(request,exc):
    errors = []
    for error in exc.errors():
        errors.append({
            "field": str(error["loc"][-1]),
            "message": error["msg"]
        })
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Validation failed",
            "errors": errors
        }
    )


jobs = [
    {
        "id": 1,
        "title": "Python Developer",
        "company": "Tech Solutions",
        "location": "Dubai",
        "salary": 8000
    },
    {
        "id": 2,
        "title": "Java Developer",
        "company": "Tech Solutions",
        "location": "Abu Dhabi",
        "salary": 9000
    },
    {
        "id": 3,
        "title": "JavaScript Developer",
        "company": "Tech Solutions",
        "location": "New York",
        "salary": 9000
    }
]


@app.get("/")
def home():
    return {
        "message": "Welcome to HireHub API"
    }


@app.get("/jobs", response_model=list[JobResponse])
def get_jobs(db: Session = Depends(get_db)):

    jobs = db.scalars(select(JobModel)).all()

    return jobs


@app.get("/jobs/{job_id}")
def get_job_by_id(job_id: int, db: Session = Depends(get_db)):
    job = db.get(JobModel, job_id)

    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return job


@app.post("/jobs",status_code=201,response_model=JobResponse)

def create_job(job: JobCreate, db: Session = Depends(get_db)):
    new_job = JobModel(**job.model_dump())
    db.add(new_job)
    db.commit()

    db.refresh(new_job)

    return new_job

#  PUT 
@app.put("/jobs/{job_id}", response_model=JobResponse)
def update_job(job_id: int, updated_job: JobCreate, db: Session = Depends(get_db)):

        job = db.get(JobModel, job_id)

        if job is None:
            raise HTTPException(status_code=404,detail="Job not found")

        job_data = updated_job.model_dump()

        for k,v in job_data.items():
            setattr(job,k,v)

        db.commit()
        db.refresh(job)

        return job



# 8. PATCH 
@app.patch("/jobs/{job_id}", response_model=JobResponse)
def patch_job(job_id: int, job_data: JobUpdate, db: Session = Depends(get_db)):
        job = db.get(JobModel, job_id)

        if job is None:
            raise HTTPException(status_code=404, detail="Job not found")

        update_data = job_data.model_dump(exclude_unset= True, exclude_none= True)

        for k,v in update_data.items():
            setattr(job,k,v)

        db.commit()
        db.refresh(job)

        return job

    

@app.delete("/jobs/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db)):

    job = db.get(JobModel, job_id)

    if job is None:
        raise HTTPException(status_code=404,detail="JOb not found")

    db.delete(job)
    db.commit()

    return {
        "message": "Job deleted successfully",
        "job_id": job_id
    }



import asyncio

@app.get("/greet")
async def greet():

    print("geeting ")

    await asyncio.sleep(10)

    print("completed")
    return{
        "message": " Hello"
    }





