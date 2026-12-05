from fastapi import APIRouter

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"]
)

@router.get("/")
def get_jobs():
    return {"message": "Get all jobs"}

@router.get("/{job_id}")
def get_job(job_id:int):
    return {"message": f"Get job {job_id}"}