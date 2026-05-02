from fastapi import FastAPI, Request, Form, Depends, HTTPException, status, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, Response
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
import qrcode
from PIL import Image
import os
import hashlib
import json
import csv
import secrets
from io import StringIO

from database import get_db, Student, engine, Base

# Indian Colors
INDIAN_COLORS = {
    "saffron": "#FF9933",
    "white": "#FFFFFF", 
    "green": "#138808",
    "blue": "#000080",
    "gold": "#FFD700"
}

# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("=" * 60)
    print("🇮🇳 BHARAT DIGITAL STUDENT CARD SYSTEM v5.0")
    print("=" * 60)
    
    # Initialize database
    try:
        Base.metadata.create_all(bind=engine)
        print("✓ Database initialized successfully")
    except Exception as e:
        print(f"✗ Database initialization error: {e}")
    
    # Create necessary directories
    os.makedirs("static/qrcodes", exist_ok=True)
    os.makedirs("static/cards", exist_ok=True)
    os.makedirs("static/uploads", exist_ok=True)
    os.makedirs("static/backups", exist_ok=True)
    print("✓ Static directories created")
    
    # Create initial backup
    try:
        backup_database()
        print("✓ Initial backup created")
    except Exception as e:
        print(f"⚠️ Backup warning: {e}")
    
    print("-" * 60)
    print("✨ Features Active:")
    print("  • Indian Tricolor Digital ID Cards")
    print("  • QR Code Verification System")
    print("  • Live Location Tracking")
    print("  • Teacher Feedback System")
    print("  • Course Interest Analytics")
    print("  • Principal Dashboard")
    print("  • Social Media Integration")
    print("-" * 60)
    print("🚀 Server is ready!")
    print("📍 Registration: http://localhost:8000/")
    print("📊 Principal Dashboard: http://localhost:8000/principal/dashboard")
    print("🔐 Admin: username='principal' | password='India@2025'")
    print("=" * 60)
    
    yield  # This is where the application runs
    
    # Shutdown
    print("\n📦 Creating final backup...")
    try:
        backup_database()
        print("✓ Final backup created")
    except Exception as e:
        print(f"⚠️ Backup warning: {e}")
    print("👋 System shutdown complete. Jai Hind!")
    print("=" * 60)

# Initialize FastAPI app with lifespan
app = FastAPI(
    title="🇮🇳 Bharat Digital Student Card System",
    description="Complete Digital ID Card System for Indian Schools",
    version="5.0.0",
    lifespan=lifespan
)

# Security
security = HTTPBasic()

# Configuration
ADMIN_USERNAME = "principal"
ADMIN_PASSWORD_HASH = hashlib.sha256("India@2025".encode()).hexdigest()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Helper Functions
def verify_admin(credentials: HTTPBasicCredentials = Depends(security)):
    """Verify admin credentials"""
    is_correct_username = secrets.compare_digest(credentials.username, ADMIN_USERNAME)
    is_correct_password = secrets.compare_digest(
        hashlib.sha256(credentials.password.encode()).hexdigest(),
        ADMIN_PASSWORD_HASH
    )
    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

def generate_qr_code(student_id: int, roll_number: str, name: str, school: str):
    """Generate QR code for student"""
    base_url = os.getenv("BASE_URL", "http://localhost:8000")
    
    qr_data = json.dumps({
        "student_id": student_id,
        "roll_number": roll_number,
        "name": name,
        "school": school,
        "timestamp": datetime.now().isoformat(),
        "verify_url": f"{base_url}/verify/{student_id}",
        "issued_by": "Bharat Digital Education Mission"
    })
    
    qr = qrcode.QRCode(
        version=5,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    qr_image = qr.make_image(fill_color=INDIAN_COLORS["saffron"], back_color="white")
    filename = f"student_{student_id}_{roll_number}_{datetime.now().strftime('%Y%m%d')}.png"
    filepath = os.path.join("static/qrcodes", filename)
    qr_image.save(filepath)
    
    return f"/static/qrcodes/{filename}"

def backup_database():
    """Create database backup"""
    try:
        from database import SessionLocal
        db = SessionLocal()
        students = db.query(Student).all()
        
        backup_data = {
            "backup_date": datetime.now().isoformat(),
            "total_students": len(students),
            "system": "Bharat Digital Student Card System",
            "students": []
        }
        
        for s in students:
            backup_data["students"].append({
                "id": s.id,
                "name": s.name,
                "roll_number": s.roll_number,
                "class_name": s.class_name,
                "contact_number": s.contact_number,
                "school_name": s.school_name,
                "home_address": s.home_address,
                "email": s.email,
                "parent_name": getattr(s, 'parent_name', None),
                "parent_contact": getattr(s, 'parent_contact', None),
                "blood_group": getattr(s, 'blood_group', None),
                "programming_skill": s.programming_skill,
                "favorite_language": s.favorite_language,
                "career_goal": s.career_goal,
                "selected_courses": s.selected_courses,
                "created_at": s.created_at.isoformat() if s.created_at else None
            })
        
        filename = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join("static/backups", filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, indent=2, ensure_ascii=False)
        
        db.close()
        
        # Keep only last 10 backups
        backups = sorted([f for f in os.listdir("static/backups") if f.startswith("backup_")])
        for old_backup in backups[:-10]:
            os.remove(os.path.join("static/backups", old_backup))
        
        return filepath
    except Exception as e:
        print(f"Backup error: {e}")
        return None

def calculate_stats(students: List[Student]) -> Dict[str, Any]:
    """Calculate dashboard statistics"""
    total = len(students)
    with_location = sum(1 for s in students if s.latitude and s.longitude)
    with_reviews = sum(1 for s in students if getattr(s, 'self_review_completed', False))
    
    class_stats = {}
    school_stats = {}
    course_popularity = {}
    skill_dist = {1:0, 2:0, 3:0, 4:0, 5:0}
    skill_values = []
    favorite_langs = {}
    
    for s in students:
        # Class stats
        class_name = s.class_name or "Unassigned"
        class_stats[class_name] = class_stats.get(class_name, 0) + 1
        
        # School stats
        school_name = s.school_name or "Unknown"
        school_stats[school_name] = school_stats.get(school_name, 0) + 1
        
        # Course popularity
        if s.selected_courses:
            for course in s.selected_courses:
                course_popularity[course] = course_popularity.get(course, 0) + 1
        
        # Skill distribution
        if s.programming_skill:
            skill_values.append(s.programming_skill)
            skill_dist[s.programming_skill] = skill_dist.get(s.programming_skill, 0) + 1
        
        # Favorite languages
        if s.favorite_language:
            favorite_langs[s.favorite_language] = favorite_langs.get(s.favorite_language, 0) + 1
    
    avg_skill = round(sum(skill_values) / len(skill_values), 1) if skill_values else 0
    week_ago = datetime.now() - timedelta(days=7)
    recent_count = sum(1 for s in students if s.created_at and s.created_at > week_ago)
    top_courses = sorted(course_popularity.items(), key=lambda x: x[1], reverse=True)[:6]
    
    return {
        "total_students": total,
        "students_with_location": with_location,
        "students_with_reviews": with_reviews,
        "recent_count": recent_count,
        "avg_programming_skill": avg_skill,
        "class_stats": class_stats,
        "school_stats": school_stats,
        "course_popularity": course_popularity,
        "skill_distribution": skill_dist,
        "favorite_languages": favorite_langs,
        "top_courses": top_courses
    }

# Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page - Student Registration Form"""
    return templates.TemplateResponse("student_form.html", {"request": request})

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "5.0.0",
        "system": "Bharat Digital Student Card System"
    }

@app.post("/register")
async def register_student(
    request: Request,
    name: str = Form(...),
    roll_number: str = Form(...),
    class_name: str = Form(...),
    contact_number: str = Form(...),
    school_name: str = Form(...),
    home_address: str = Form(...),
    email: str = Form(...),
    parent_name: str = Form(None),
    parent_contact: str = Form(None),
    blood_group: str = Form(None),
    facebook_id: str = Form(None),
    instagram_id: str = Form(None),
    github_account: str = Form(None),
    latitude: float = Form(None),
    longitude: float = Form(None),
    courses: List[str] = Form([]),
    programming_skill: int = Form(None),
    favorite_language: str = Form(None),
    career_goal: str = Form(None),
    achievements: str = Form(None),
    db: Session = Depends(get_db)
):
    """Register a new student"""
    try:
        # Validate phone number
        if not contact_number.isdigit() or len(contact_number) != 10:
            return templates.TemplateResponse(
                "student_form.html",
                {"request": request, "error": "Invalid contact number! Must be 10 digits."}
            )
        
        # Check if student exists
        existing = db.query(Student).filter(
            (Student.roll_number == roll_number) | (Student.email == email)
        ).first()
        
        if existing:
            return templates.TemplateResponse(
                "student_form.html",
                {"request": request, "error": "Student with this roll number or email already exists!"}
            )
        
        # Create new student
        student = Student(
            name=name.title(),
            roll_number=roll_number.upper(),
            class_name=class_name,
            contact_number=contact_number,
            school_name=school_name.title(),
            home_address=home_address,
            email=email.lower(),
            parent_name=parent_name,
            parent_contact=parent_contact,
            blood_group=blood_group,
            facebook_id=facebook_id,
            instagram_id=instagram_id,
            github_account=github_account,
            latitude=latitude,
            longitude=longitude,
            selected_courses=courses,
            programming_skill=programming_skill,
            favorite_language=favorite_language,
            career_goal=career_goal,
            achievements=achievements,
            self_review_completed=bool(programming_skill),
            last_location_update=datetime.now() if (latitude and longitude) else None
        )
        
        db.add(student)
        db.commit()
        db.refresh(student)
        
        # Generate QR code
        student.qr_code_path = generate_qr_code(student.id, roll_number, name, school_name)
        db.commit()
        
        # Create backup
        backup_database()
        
        print(f"✅ Student registered: {student.name} (ID: {student.id}) | School: {school_name}")
        
        return RedirectResponse(url=f"/student-card/{student.id}", status_code=303)
    
    except Exception as e:
        print(f"Registration error: {e}")
        import traceback
        traceback.print_exc()
        return templates.TemplateResponse(
            "student_form.html",
            {"request": request, "error": f"Registration failed: {str(e)}"}
        )

@app.get("/student-card/{student_id}", response_class=HTMLResponse)
async def view_student_card(request: Request, student_id: int, db: Session = Depends(get_db)):
    """View student's digital ID card"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    print(f"📱 Card viewed: {student.name} ({student.roll_number}) at {datetime.now()}")
    
    return templates.TemplateResponse(
        "student_card.html",
        {
            "request": request,
            "student": student,
            "qr_code_path": student.qr_code_path,
            "current_year": datetime.now().year,
            "indian_colors": INDIAN_COLORS
        }
    )

@app.get("/api/student/{student_id}")
async def get_student_api(student_id: int, db: Session = Depends(get_db)):
    """API endpoint for student data"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student.to_dict() if hasattr(student, 'to_dict') else {
        "id": student.id,
        "name": student.name,
        "roll_number": student.roll_number,
        "class_name": student.class_name,
        "contact_number": student.contact_number,
        "school_name": student.school_name,
        "home_address": student.home_address,
        "email": student.email,
        "parent_name": getattr(student, 'parent_name', None),
        "parent_contact": getattr(student, 'parent_contact', None),
        "blood_group": getattr(student, 'blood_group', None),
        "programming_skill": student.programming_skill,
        "favorite_language": student.favorite_language,
        "career_goal": student.career_goal,
        "selected_courses": student.selected_courses,
        "latitude": student.latitude,
        "longitude": student.longitude
    }

@app.post("/api/track-view/{student_id}")
async def track_card_view(student_id: int):
    """Track card views"""
    print(f"👁️ Card view tracked for student {student_id} at {datetime.now()}")
    return {"status": "success"}

@app.post("/api/update-location/{student_id}")
async def update_location(
    student_id: int, 
    latitude: float, 
    longitude: float, 
    db: Session = Depends(get_db)
):
    """Update student's live location"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    student.latitude = latitude
    student.longitude = longitude
    student.last_location_update = datetime.now()
    db.commit()
    
    return {"status": "success", "message": "Location updated"}

@app.get("/verify/{student_id}")
async def verify_student(student_id: int, db: Session = Depends(get_db)):
    """Verify student via QR code"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        return JSONResponse(
            status_code=404,
            content={"verified": False, "message": "Student not found"}
        )
    
    return {
        "verified": True,
        "message": "✅ Valid Student ID Card",
        "student": {
            "name": student.name,
            "roll_number": student.roll_number,
            "class": student.class_name,
            "school": student.school_name,
            "verification_time": datetime.now().isoformat(),
            "issued_by": "Bharat Digital Education Mission"
        }
    }

@app.get("/principal/dashboard", response_class=HTMLResponse)
async def principal_dashboard(request: Request, db: Session = Depends(get_db)):
    """Principal dashboard with analytics"""
    students = db.query(Student).order_by(Student.created_at.desc()).all()
    stats = calculate_stats(students)
    
    return templates.TemplateResponse(
        "principal_dashboard.html",
        {
            "request": request,
            "students": students,
            "stats": stats,
            "current_year": datetime.now().year,
            "indian_colors": INDIAN_COLORS
        }
    )

@app.get("/api/dashboard/stats")
async def dashboard_stats(db: Session = Depends(get_db)):
    """API endpoint for dashboard statistics"""
    students = db.query(Student).all()
    stats = calculate_stats(students)
    return {**stats, "timestamp": datetime.now().isoformat()}

@app.get("/api/students")
async def get_all_students(
    search: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all students with search"""
    query = db.query(Student)
    
    if search:
        query = query.filter(
            (Student.name.contains(search)) |
            (Student.roll_number.contains(search)) |
            (Student.email.contains(search)) |
            (Student.class_name.contains(search)) |
            (Student.school_name.contains(search))
        )
    
    students = query.limit(limit).all()
    
    return {
        "total": len(students),
        "students": [
            {
                "id": s.id,
                "name": s.name,
                "roll_number": s.roll_number,
                "class": s.class_name,
                "school": s.school_name,
                "contact": s.contact_number,
                "email": s.email,
                "programming_skill": s.programming_skill,
                "selected_courses": s.selected_courses
            }
            for s in students
        ]
    }

@app.delete("/api/student/{student_id}")
async def delete_student(student_id: int, db: Session = Depends(get_db)):
    """Delete a student"""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Delete QR code file
    if student.qr_code_path:
        qr_path = student.qr_code_path.lstrip('/')
        full_path = os.path.join(os.getcwd(), qr_path)
        if os.path.exists(full_path):
            os.remove(full_path)
    
    db.delete(student)
    db.commit()
    backup_database()
    
    print(f"🗑️ Student deleted: {student.name} (ID: {student_id})")
    
    return {"message": "Student deleted successfully"}

@app.get("/export/students")
async def export_students(format: str = "json", db: Session = Depends(get_db)):
    """Export student data"""
    students = db.query(Student).all()
    
    if format == "csv":
        output = StringIO()
        writer = csv.writer(output)
        
        headers = ["ID", "Name", "Roll Number", "Class", "Contact", "School", "Email", 
                  "Parent Name", "Blood Group", "Programming Skill", "Favorite Language", 
                  "Career Goal", "Registered Date"]
        writer.writerow(headers)
        
        for s in students:
            writer.writerow([
                s.id, s.name, s.roll_number, s.class_name, s.contact_number,
                s.school_name, s.email, getattr(s, 'parent_name', ''),
                getattr(s, 'blood_group', ''), s.programming_skill or "",
                s.favorite_language or "", s.career_goal or "",
                s.created_at.strftime("%Y-%m-%d") if s.created_at else ""
            ])
        
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=students_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"}
        )
    else:
        export_data = [
            {
                "ID": s.id,
                "Name": s.name,
                "Roll Number": s.roll_number,
                "Class": s.class_name,
                "Contact": s.contact_number,
                "School": s.school_name,
                "Email": s.email,
                "Parent Name": getattr(s, 'parent_name', None),
                "Parent Contact": getattr(s, 'parent_contact', None),
                "Blood Group": getattr(s, 'blood_group', None),
                "Programming Skill": s.programming_skill,
                "Favorite Language": s.favorite_language,
                "Career Goal": s.career_goal,
                "Selected Courses": s.selected_courses,
                "Registered Date": s.created_at.strftime("%Y-%m-%d %H:%M:%S") if s.created_at else ""
            }
            for s in students
        ]
        
        return export_data

@app.get("/admin/login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    """Admin login page"""
    return templates.TemplateResponse("admin_login.html", {"request": request})

@app.post("/admin/login")
async def admin_login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    """Process admin login"""
    if username == ADMIN_USERNAME and hashlib.sha256(password.encode()).hexdigest() == ADMIN_PASSWORD_HASH:
        # In production, use proper session management
        response = RedirectResponse(url="/principal/dashboard", status_code=303)
        response.set_cookie(key="admin_auth", value="true", max_age=3600)
        return response
    else:
        return templates.TemplateResponse(
            "admin_login.html",
            {"request": request, "error": "Invalid username or password"}
        )

@app.get("/admin/logout")
async def admin_logout():
    """Admin logout"""
    response = RedirectResponse(url="/admin/login", status_code=303)
    response.delete_cookie("admin_auth")
    return response

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )