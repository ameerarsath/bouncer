#!/usr/bin/env python3
"""
Simple FastAPI app for login testing
"""
from fastapi import FastAPI, HTTPException, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import sqlite3
import bcrypt
import jwt
import re
from datetime import datetime, timedelta, timezone
from typing import Optional
import uuid

# Create FastAPI app
app = FastAPI(title="Simple Login API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3004", "http://localhost:3006", "http://127.0.0.1:3000", "http://127.0.0.1:3004", "http://127.0.0.1:3006"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# In-memory storage for booking requests (for testing)
booking_requests = []

# Pydantic models for booking
class BookingRequest(BaseModel):
    eventName: str
    location: str
    date: str
    time: str
    price: float
    description: Optional[str] = ""

# Password hashing using bcrypt directly

# JWT settings
SECRET_KEY = "test-secret-key-for-development-only"
ALGORITHM = "HS256"

def get_user_from_db(email: str):
    """Get user from database"""
    conn = sqlite3.connect("test_bouncer.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT users.id, users.email, users.password_hash, users.first_name,
               users.last_name, users.is_active, roles.name as role_name
        FROM users
        JOIN roles ON users.role_id = roles.id
        WHERE users.email = ?
    """, (email,))

    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "id": result[0],
            "email": result[1],
            "password_hash": result[2],
            "first_name": result[3],
            "last_name": result[4],
            "is_active": result[5],
            "role": result[6]
        }
    return None

def create_access_token(data: dict):
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user from JWT token"""
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        email: str = payload.get("email")
        role: str = payload.get("role")

        if user_id is None or email is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")

        return {"id": user_id, "email": email, "role": role}
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

@app.get("/")
async def root():
    return {"message": "Simple Login API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/api/auth/login")
async def login(username: str = Form(), password: str = Form()):
    """Simple login endpoint"""
    try:
        # Get user from database
        user = get_user_from_db(username)

        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")

        # Verify password using bcrypt directly
        password_bytes = password.encode('utf-8')
        hash_bytes = user["password_hash"].encode('utf-8')

        if not bcrypt.checkpw(password_bytes, hash_bytes):
            raise HTTPException(status_code=401, detail="Invalid email or password")

        # Check if user is active
        if not user["is_active"]:
            raise HTTPException(status_code=401, detail="Account is deactivated")

        # Create JWT token
        token_data = {
            "sub": user["id"],
            "email": user["email"],
            "role": user["role"]
        }

        access_token = create_access_token(token_data)
        refresh_token = create_access_token({"sub": user["id"]})  # Simple refresh token

        # Return successful response
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": 1800,
            "user": {
                "id": user["id"],
                "email": user["email"],
                "first_name": user["first_name"],
                "last_name": user["last_name"],
                "role": user["role"],
                "is_active": user["is_active"],
                "is_verified": True,
                "created_at": "2024-01-01T00:00:00"
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"Login error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/auth/register")
async def register(
    email: str = Form(),
    password: str = Form(),
    first_name: str = Form(),
    last_name: str = Form(),
    phone: str = Form("")
):
    """Simple registration endpoint"""
    try:
        # Validate input
        if not email or not password or not first_name or not last_name:
            raise HTTPException(status_code=400, detail="Missing required fields")

        if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
            raise HTTPException(status_code=400, detail="Invalid email address")

        if len(password) < 8:
            raise HTTPException(status_code=400, detail="Password must be at least 8 characters long")

        # Check if user already exists
        conn = sqlite3.connect("test_bouncer.db")
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            conn.close()
            raise HTTPException(status_code=400, detail="User with this email already exists")

        # Hash password
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password_bytes, salt)

        # Get default user role
        cursor.execute("SELECT id FROM roles WHERE name = 'user'")
        user_role = cursor.fetchone()

        if not user_role:
            # Create user role if it doesn't exist
            cursor.execute("INSERT INTO roles (name) VALUES ('user')")
            user_role = cursor.fetchone()

        # Insert new user
        cursor.execute("""
            INSERT INTO users (email, password_hash, first_name, last_name, phone, role_id, is_active, is_verified)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            email,
            password_hash.decode('utf-8'),
            first_name,
            last_name,
            phone,
            user_role[0],
            True,  # is_active
            True   # is_verified
        ))

        user_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return {"message": "User registered successfully", "user_id": user_id}

    except HTTPException:
        raise
    except Exception as e:
        print(f"Registration error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Booking endpoints for broker workflow testing
@app.post("/api/bookings")
async def create_booking_request(
    booking_data: BookingRequest,
    current_user: dict = Depends(get_current_user)
):
    """Create a new booking request (USER only)"""
    try:
        # Check if user has user role
        if current_user["role"].lower() != "user":
            raise HTTPException(status_code=403, detail="Only users can create booking requests")

        # Validate required fields
        if not booking_data.eventName.strip():
            raise HTTPException(status_code=400, detail="Event name is required")
        if not booking_data.location.strip():
            raise HTTPException(status_code=400, detail="Location is required")
        if not booking_data.date:
            raise HTTPException(status_code=400, detail="Date is required")
        if not booking_data.time:
            raise HTTPException(status_code=400, detail="Time is required")
        if booking_data.price <= 0:
            raise HTTPException(status_code=400, detail="Price must be greater than 0")

        # Create new booking request
        new_request = {
            "id": str(uuid.uuid4()),
            "eventName": booking_data.eventName.strip(),
            "location": booking_data.location.strip(),
            "date": booking_data.date,
            "time": booking_data.time,
            "price": booking_data.price,
            "description": booking_data.description or "",
            "userId": current_user["id"],
            "userEmail": current_user["email"],
            "status": "pending",
            "createdAt": datetime.now().isoformat()
        }

        # Store the request
        booking_requests.append(new_request)

        return {"message": "Booking request created successfully", "booking": new_request}

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error creating booking request: {e}")
        raise HTTPException(status_code=500, detail="Failed to create booking request")

@app.get("/api/bookings/my")
async def get_my_bookings(current_user: dict = Depends(get_current_user)):
    """Get current user's booking requests"""
    try:
        user_requests = [req for req in booking_requests if req["userId"] == current_user["id"]]
        return {"bookings": user_requests}
    except Exception as e:
        print(f"Error getting bookings: {e}")
        raise HTTPException(status_code=500, detail="Failed to get bookings")

@app.get("/api/bookings/all")
async def get_all_booking_requests(current_user: dict = Depends(get_current_user)):
    """Get all booking requests for bouncer dashboard (BOUNCER only)"""
    try:
        # Check if user has bouncer role
        if current_user["role"].lower() != "bouncer":
            raise HTTPException(status_code=403, detail="Only bouncers can view all booking requests")

        return {"requests": booking_requests}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting all booking requests: {e}")
        raise HTTPException(status_code=500, detail="Failed to get booking requests")

@app.post("/api/bookings/{booking_id}/accept")
async def accept_booking_request(
    booking_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Accept a booking request (BOUNCER only)"""
    try:
        # Check if user has bouncer role
        if current_user["role"].lower() != "bouncer":
            raise HTTPException(status_code=403, detail="Only bouncers can accept booking requests")

        # Find the booking request
        for request in booking_requests:
            if request["id"] == booking_id:
                if request["status"] != "pending":
                    raise HTTPException(status_code=400, detail="Booking request is not pending")

                # Update status to confirmed
                request["status"] = "confirmed"
                request["acceptedAt"] = datetime.now().isoformat()
                request["acceptedBy"] = current_user["id"]
                request["acceptedByBouncerEmail"] = current_user["email"]

                return {"message": "Booking request accepted successfully", "booking": request}

        raise HTTPException(status_code=404, detail="Booking request not found")

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error accepting booking request: {e}")
        raise HTTPException(status_code=500, detail="Failed to accept booking request")

@app.post("/api/bookings/{booking_id}/reject")
async def reject_booking_request(
    booking_id: str,
    reason: Optional[str] = "",
    current_user: dict = Depends(get_current_user)
):
    """Reject a booking request (BOUNCER only)"""
    try:
        # Check if user has bouncer role
        if current_user["role"].lower() != "bouncer":
            raise HTTPException(status_code=403, detail="Only bouncers can reject booking requests")

        # Find the booking request
        for request in booking_requests:
            if request["id"] == booking_id:
                if request["status"] != "pending":
                    raise HTTPException(status_code=400, detail="Booking request is not pending")

                # Update status to rejected
                request["status"] = "rejected"
                request["rejectedAt"] = datetime.now().isoformat()
                request["rejectedBy"] = current_user["id"]
                request["rejectedByBouncerEmail"] = current_user["email"]
                request["rejectionReason"] = reason or "No reason provided"

                return {"message": "Booking request rejected successfully", "booking": request}

        raise HTTPException(status_code=404, detail="Booking request not found")

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error rejecting booking request: {e}")
        raise HTTPException(status_code=500, detail="Failed to reject booking request")

# Bouncer endpoints
@app.get("/api/bouncers")
async def get_bouncers(current_user: dict = Depends(get_current_user)):
    """Get all available bouncers"""
    try:
        conn = sqlite3.connect("test_bouncer.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT u.id, u.first_name, u.last_name, u.email, u.created_at,
                   b.employee_id, b.department, b.position, b.hire_date,
                   b.skills, b.certifications, b.work_schedule, b.performance_rating,
                   b.is_on_duty
            FROM users u
            JOIN bouncers b ON u.id = b.user_id
            WHERE u.role_id = (SELECT id FROM roles WHERE name = 'bouncer')
            AND u.is_active = true
            ORDER BY b.performance_rating DESC, u.last_name, u.first_name
        """)

        bouncers = []
        for row in cursor.fetchall():
            bouncer = {
                "id": row[0],
                "firstName": row[1],
                "lastName": row[2],
                "email": row[3],
                "createdAt": row[4],
                "employeeId": row[5],
                "department": row[6],
                "position": row[7],
                "hireDate": row[8],
                "skills": row[9].split(',') if row[9] else [],
                "certifications": eval(row[10]) if row[10] else {},
                "workSchedule": eval(row[11]) if row[11] else {},
                "performanceRating": float(row[12]) if row[12] else None,
                "isOnDuty": bool(row[13])
            }
            bouncers.append(bouncer)

        conn.close()
        return {"bouncers": bouncers}

    except Exception as e:
        print(f"Error getting bouncers: {e}")
        raise HTTPException(status_code=500, detail="Failed to get bouncers")

@app.get("/api/bouncers/{bouncer_id}")
async def get_bouncer_profile(
    bouncer_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get detailed profile for a specific bouncer"""
    try:
        conn = sqlite3.connect("test_bouncer.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT u.id, u.first_name, u.last_name, u.email, u.phone, u.created_at,
                   b.employee_id, b.department, b.position, b.hire_date,
                   b.skills, b.certifications, b.work_schedule, b.performance_rating,
                   b.is_on_duty
            FROM users u
            JOIN bouncers b ON u.id = b.user_id
            WHERE u.id = ? AND u.role_id = (SELECT id FROM roles WHERE name = 'bouncer')
        """, (bouncer_id,))

        result = cursor.fetchone()
        if not result:
            conn.close()
            raise HTTPException(status_code=404, detail="Bouncer not found")

        # Get booking stats for this bouncer
        cursor.execute("""
            SELECT COUNT(*) as total_bookings,
                   SUM(CASE WHEN status = 'CONFIRMED' THEN 1 ELSE 0 END) as confirmed_bookings,
                   SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END) as completed_bookings,
                   AVG(CASE WHEN status = 'COMPLETED' THEN
                       CASE WHEN total_amount > 0 THEN total_amount ELSE 0 END
                   END) as avg_booking_value
            FROM bookings
            WHERE bouncer_id = ?
        """, (bouncer_id,))

        booking_stats = cursor.fetchone()

        bouncer = {
            "id": result[0],
            "firstName": result[1],
            "lastName": result[2],
            "email": result[3],
            "phone": result[4],
            "createdAt": result[5],
            "employeeId": result[6],
            "department": result[7],
            "position": result[8],
            "hireDate": result[9],
            "skills": result[10].split(',') if result[10] else [],
            "certifications": eval(result[11]) if result[11] else {},
            "workSchedule": eval(result[12]) if result[12] else {},
            "performanceRating": float(result[13]) if result[13] else None,
            "isOnDuty": bool(result[14]),
            "stats": {
                "totalBookings": booking_stats[0] or 0,
                "confirmedBookings": booking_stats[1] or 0,
                "completedBookings": booking_stats[2] or 0,
                "averageBookingValue": float(booking_stats[3]) if booking_stats[3] else 0
            }
        }

        conn.close()
        return {"bouncer": bouncer}

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error getting bouncer profile: {e}")
        raise HTTPException(status_code=500, detail="Failed to get bouncer profile")

if __name__ == "__main__":
    import uvicorn
    print("Starting simple login server...")
    print("Available at: http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)