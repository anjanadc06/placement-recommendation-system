from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from security import PUBLIC, read_token, student_allowed
from fastapi.middleware.cors import CORSMiddleware
from routes import students, companies, jobs, applications, recommendations, auth, ml
from ml_model import get_model

app = FastAPI(
    title="Placement Recommendation System API",
    description="Backend API with ML-powered placement prediction",
    version="2.0.0"
)

@app.middleware("http")
async def check_login(request: Request, call_next):
    path = request.url.path
    if request.method != "OPTIONS" and path not in PUBLIC:
        user = read_token(request.headers.get("Authorization", ""))
        if not user:
            return JSONResponse({"detail": "Please sign in"}, status_code=401)
        if user["role"] != "admin" and not student_allowed(request.method, path, user["student_id"]):
            return JSONResponse({"detail": "Only an admin can do this"}, status_code=403)
        request.state.user = user
    return await call_next(request)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pre-train model on startup
@app.on_event("startup")
def startup_event():
    get_model()
    print("🚀 ML model ready!")

app.include_router(auth.router)
app.include_router(students.router)
app.include_router(companies.router)
app.include_router(jobs.router)
app.include_router(applications.router)
app.include_router(recommendations.router)
app.include_router(ml.router)

@app.get("/")
def root():
    return {"message": "Placement Recommendation System API v2.0 with ML"}

@app.get("/dashboard/stats")
def get_stats():
    from database import get_connection
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) as total FROM Student")
    students_count = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM Company")
    companies_count = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM Job_Role")
    jobs_count = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM Application")
    apps_count = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM Application WHERE status='Selected'")
    placed_count = cursor.fetchone()['total']

    cursor.execute("""
        SELECT c.company_name, COUNT(ap.application_id) as applicants
        FROM Company c
        JOIN Job_Role j ON c.company_id = j.company_id
        JOIN Application ap ON j.job_id = ap.job_id
        GROUP BY c.company_id
        ORDER BY applicants DESC
        LIMIT 5
    """)
    top_companies = cursor.fetchall()
    conn.close()

    return {
        "students": students_count,
        "companies": companies_count,
        "jobs": jobs_count,
        "applications": apps_count,
        "placed": placed_count,
        "top_companies": top_companies
    }
