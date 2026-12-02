


from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field
from typing import Optional


# Pydantic model
class JobCreate(BaseModel):
    title: str = Field(min_length=3, max_length=50)
    company: str = Field(min_length=2, max_length=50)
    location: str = Field(min_length=2)
    salary: int = Field(gt=0, le=1000000)
    description: Optional[str] = None


class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    location: str
    salary: int
    description: Optional[str] = None
    
    
# FastAPI application
app = FastAPI(
    title="HireHub API",
    description="Job Recruitment Platform API",
    version="1.0.0"
)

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
# 2. Temporary in-memory data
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


@app.get("/jobs")
def get_jobs():
    return {
        "jobs": jobs
    }


@app.get("/jobs/{job_id}")
def get_job_by_id(job_id: int):

    for job in jobs:

        if job["id"] == job_id:
            return job

    raise HTTPException(
        status_code=404,
        detail="Job not found"
    )


@app.post(
    "/jobs",
    status_code=201,
    response_model=JobResponse
)
def create_job(job: JobCreate):
    job_data = job.model_dump()
    new_id = max((j["id"] for j in jobs), default=0) + 1
    job_data["id"] = new_id
    jobs.append(job_data)
    return job_data

def create_job(job:JobCreate):
    job_data = job.model_dump()

    new_id = max((j["id"] for j in jobs),default = 0) + 1 
    job_data["id"] = new_id
    jobs.append(job_data)
    return job_data


#  PUT 
@app.put("/jobs/{job_id}")
def update_job(job_id: int, updated_job: dict):

    for index, job in enumerate(jobs):

        if job["id"] == job_id:

            updated_job["id"] = job_id

            jobs[index] = updated_job

            return {
                "message": "Job updated successfully",
                "job": updated_job
            }

    raise HTTPException(
        status_code=404,
        detail="Job not found"
    )


# 8. PATCH 
@app.patch("/jobs/{job_id}")
def patch_job(job_id: int, job_data: dict):

    for job in jobs:

        if job["id"] == job_id:

            # Prevent the client from changing the job ID
            job_data.pop("id", None)

            # Update only the supplied fields
            job.update(job_data)

            return {
                "message": "Job partially updated successfully",
                "job": job
            }

    raise HTTPException(
        status_code=404,
        detail="Job not found"
    )


@app.delete("/jobs/{job_id}")
def delete_job(job_id: int):

    for index, job in enumerate(jobs):

        if job["id"] == job_id:

            deleted_job = jobs.pop(index)

            return {
                "message": "Job deleted successfully",
                "job": deleted_job
            }

    raise HTTPException(
        status_code=404,
        detail="Job not found"
    )
