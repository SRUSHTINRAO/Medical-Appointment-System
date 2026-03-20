from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
app = FastAPI()
# Models
class AppointmentRequest(BaseModel):
    patient_name: str = Field(..., min_length=2)
    doctor_id: int = Field(..., gt=0)
    date: str = Field(..., min_length=8)
    reason: str = Field(..., min_length=5)
    appointment_type: str = "in-person"
    senior_citizen: bool = False

class NewDoctor(BaseModel):
    name: str = Field(..., min_length=2)
    specialization: str = Field(..., min_length=2)
    fee: int = Field(..., gt=0)
    experience_years: int = Field(..., gt=0)
    is_available: bool = True
# Data
doctors = [
    {"id": 1, "name": "Dr. Anand", "specialization": "Cardiologist", "fee": 800, "experience_years": 15, "is_available": True},
    {"id": 2, "name": "Dr. Brinda", "specialization": "Dermatologist", "fee": 500, "experience_years": 8, "is_available": True},
    {"id": 3, "name": "Dr. Chandana", "specialization": "Pediatrician", "fee": 600, "experience_years": 10, "is_available": False},
    {"id": 4, "name": "Dr. Deepak", "specialization": "General", "fee": 300, "experience_years": 5, "is_available": True},
    {"id": 5, "name": "Dr. Hanna", "specialization": "Cardiologist", "fee": 900, "experience_years": 18, "is_available": False},
    {"id": 6, "name": "Dr. Neha", "specialization": "Dermatologist", "fee": 550, "experience_years": 7, "is_available": True}
]
appointments = []
appt_counter = 1
# Helper Functions
def find_doctor(doctor_id: int):
    for doctor in doctors:
        if doctor["id"] == doctor_id:
            return doctor
    return None
def calculate_fee(base_fee: int, appointment_type: str, senior_citizen: bool):
    if appointment_type == "video":
        fee = base_fee * 0.8
    elif appointment_type == "emergency":
        fee = base_fee * 1.5
    else:
        fee = base_fee
    original_fee = int(fee)
    if senior_citizen:
        fee = fee * 0.85
    final_fee = int(fee)
    return original_fee, final_fee
def filter_doctors_logic(specialization=None, max_fee=None, min_experience=None, is_available=None):
    result = doctors
    if specialization is not None:
        result = [d for d in result if d["specialization"].lower() == specialization.lower()]
    if max_fee is not None:
        result = [d for d in result if d["fee"] <= max_fee]
    if min_experience is not None:
        result = [d for d in result if d["experience_years"] >= min_experience]
    if is_available is not None:
        result = [d for d in result if d["is_available"] == is_available]
    return result
# Routes
# Q1
@app.get("/")
def home():
    return {"message": "Welcome to MediCare Clinic"}
# Q2
@app.get("/doctors")
def get_doctors():
    total = len(doctors)
    available_count = sum(1 for doc in doctors if doc["is_available"])
    return {
        "total": total,
        "available_count": available_count,
        "doctors": doctors
    }
# Q5
@app.get("/doctors/summary")
def doctors_summary():
    total = len(doctors)
    available_count = sum(1 for doc in doctors if doc["is_available"])
    most_experienced = max(doctors, key=lambda x: x["experience_years"])["name"]
    cheapest_fee = min(doctors, key=lambda x: x["fee"])["fee"]
    specialization_count = {}
    for doc in doctors:
        spec = doc["specialization"]
        specialization_count[spec] = specialization_count.get(spec, 0) + 1
    return {
        "total_doctors": total,
        "available_doctors": available_count,
        "most_experienced_doctor": most_experienced,
        "cheapest_fee": cheapest_fee,
        "specialization_count": specialization_count
    }
# Q10
@app.get("/doctors/filter")
def filter_doctors(
    specialization: str = Query(None),
    max_fee: int = Query(None),
    min_experience: int = Query(None),
    is_available: bool = Query(None)
):
    filtered = filter_doctors_logic(specialization, max_fee, min_experience, is_available)
    return {
        "total_found": len(filtered),
        "doctors": filtered
    }
#Q11
@app.post("/doctors", status_code=201)
def add_doctor(data: NewDoctor):
    # Check duplicate name
    for doc in doctors:
        if doc["name"].lower() == data.name.lower():
            raise HTTPException(status_code=400, detail="Doctor with this name already exists")
    # Generate new ID
    new_id = max(doc["id"] for doc in doctors) + 1
    new_doctor = {
        "id": new_id,
        "name": data.name,
        "specialization": data.specialization,
        "fee": data.fee,
        "experience_years": data.experience_years,
        "is_available": data.is_available
    }
    doctors.append(new_doctor)
    return new_doctor
#Q12
@app.put("/doctors/{doctor_id}")
def update_doctor(
    doctor_id: int,
    fee: int = Query(None),
    is_available: bool = Query(None)
):
    doctor = find_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    # Update only if provided
    if fee is not None:
        doctor["fee"] = fee
    if is_available is not None:
        doctor["is_available"] = is_available
    return {
        "message": "Doctor updated successfully",
        "doctor": doctor
    }
#Q13
@app.delete("/doctors/{doctor_id}")
def delete_doctor(doctor_id: int):
    doctor = find_doctor(doctor_id)
    # Step 1: Check if doctor exists
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    # Step 2: Check active appointments
    for appt in appointments:
        if appt["doctor_id"] == doctor_id and appt["status"] == "scheduled":
            raise HTTPException(
                status_code=400,
                detail="Cannot delete doctor with active appointments"
            )
    # Step 3: Delete doctor
    doctors.remove(doctor)
    return {
        "message": "Doctor deleted successfully"
    }
#Q16
@app.get("/doctors/search")
def search_doctors(keyword: str):
    keyword_lower = keyword.lower()
    results = [
        doc for doc in doctors
        if keyword_lower in doc["name"].lower()
        or keyword_lower in doc["specialization"].lower()
    ]
    if not results:
        return {
            "message": "No doctors found matching your search",
            "total_found": 0,
            "doctors": []
        }
    return {
        "total_found": len(results),
        "doctors": results
    }
#Q17
@app.get("/doctors/sort")
def sort_doctors(
    sort_by: str = "fee",
    order: str = "asc"
):
    # Validate sort_by
    if sort_by not in ["fee", "name", "experience_years"]:
        raise HTTPException(status_code=400, detail="Invalid sort_by field")
    # Validate order
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order")
    reverse = True if order == "desc" else False
    sorted_list = sorted(doctors, key=lambda x: x[sort_by], reverse=reverse)
    return {
        "sort_by": sort_by,
        "order": order,
        "total": len(sorted_list),
        "doctors": sorted_list
    }
#Q18
@app.get("/doctors/page")
def paginate_doctors(page: int = 1, limit: int = 3):
    total = len(doctors)
    # Calculate total pages (ceiling division)
    total_pages = (total + limit - 1) // limit
    # Calculate start and end index
    start = (page - 1) * limit
    end = start + limit
    paginated = doctors[start:end]
    return {
        "page": page,
        "limit": limit,
        "total_doctors": total,
        "total_pages": total_pages,
        "doctors": paginated
    }
#Q20
@app.get("/doctors/browse")
def browse_doctors(
    keyword: str = None,
    sort_by: str = "fee",
    order: str = "asc",
    page: int = 1,
    limit: int = 4
):
    # Step 1: Start with all doctors
    result = doctors
    # Step 2: Search
    if keyword:
        keyword_lower = keyword.lower()
        result = [
            d for d in result
            if keyword_lower in d["name"].lower()
            or keyword_lower in d["specialization"].lower()
        ]
    # Step 3: Sort validation
    if sort_by not in ["fee", "name", "experience_years"]:
        raise HTTPException(status_code=400, detail="Invalid sort field")
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order")
    reverse = True if order == "desc" else False
    result = sorted(result, key=lambda x: x[sort_by], reverse=reverse)
    # Step 4: Pagination
    total = len(result)
    total_pages = (total + limit - 1) // limit
    start = (page - 1) * limit
    end = start + limit
    paginated = result[start:end]
    return {
        "total_results": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "sort_by": sort_by,
        "order": order,
        "doctors": paginated
    }
# Q3
@app.get("/doctors/{doctor_id}")
def get_doctor_by_id(doctor_id: int):
    for doctor in doctors:
        if doctor["id"] == doctor_id:
            return doctor
    raise HTTPException(status_code=404, detail="Doctor not found")
# Q4
@app.get("/appointments")
def get_appointments():
    return {
        "total": len(appointments),
        "appointments": appointments
    }
# Q6
@app.post("/test-appointment")
def test_appointment(data: AppointmentRequest):
    return {"message": "Valid data received", "data": data.dict()}
# Q8 + Q9
@app.post("/appointments")
def create_appointment(data: AppointmentRequest):
    global appt_counter
    doctor = find_doctor(data.doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    if not doctor["is_available"]:
        raise HTTPException(status_code=400, detail="Doctor not available")
    original_fee, final_fee = calculate_fee(
        doctor["fee"],
        data.appointment_type,
        data.senior_citizen
    )
    appointment = {
        "appointment_id": appt_counter,
        "patient_name": data.patient_name,
        "doctor_name": doctor["name"],
        "doctor_id": doctor["id"],
        "date": data.date,
        "appointment_type": data.appointment_type,
        "original_fee": original_fee,
        "final_fee": final_fee,
        "status": "scheduled"
    }
    appointments.append(appointment)
    appt_counter += 1
    return appointment
@app.get("/appointments/active")
def get_active_appointments():
    active = [
        appt for appt in appointments
        if appt["status"] in ["scheduled", "confirmed"]
    ]
    return {
        "total_active": len(active),
        "appointments": active
    }
@app.get("/appointments/by-doctor/{doctor_id}")
def get_appointments_by_doctor(doctor_id: int):

    result = [appt for appt in appointments if appt["doctor_id"] == doctor_id]

    return {
        "doctor_id": doctor_id,
        "total_appointments": len(result),
        "appointments": result
    }

#Q14
@app.post("/appointments/{appointment_id}/confirm")
def confirm_appointment(appointment_id: int):

    for appt in appointments:
        if appt["appointment_id"] == appointment_id:
            appt["status"] = "confirmed"
            return {
                "message": "Appointment confirmed",
                "appointment": appt
            }

    raise HTTPException(status_code=404, detail="Appointment not found")
@app.post("/appointments/{appointment_id}/cancel")
def cancel_appointment(appointment_id: int):

    for appt in appointments:
        if appt["appointment_id"] == appointment_id:

            appt["status"] = "cancelled"

            # Make doctor available again
            doctor = find_doctor(appt["doctor_id"])
            if doctor:
                doctor["is_available"] = True

            return {
                "message": "Appointment cancelled",
                "appointment": appt
            }

    raise HTTPException(status_code=404, detail="Appointment not found")
#Q15
@app.post("/appointments/{appointment_id}/complete")
def complete_appointment(appointment_id: int):

    for appt in appointments:
        if appt["appointment_id"] == appointment_id:
            appt["status"] = "completed"
            return {
                "message": "Appointment completed",
                "appointment": appt
            }

    raise HTTPException(status_code=404, detail="Appointment not found")

#Q19
@app.get("/appointments/search")
def search_appointments(patient_name: str):

    name_lower = patient_name.lower()

    results = [
        appt for appt in appointments
        if name_lower in appt["patient_name"].lower()
    ]

    return {
        "total_found": len(results),
        "appointments": results
    }
@app.get("/appointments/sort")
def sort_appointments(sort_by: str = "original_fee"):

    if sort_by not in ["original_fee", "date"]:
        raise HTTPException(status_code=400, detail="Invalid sort field")

    sorted_list = sorted(appointments, key=lambda x: x[sort_by])

    return {
        "sort_by": sort_by,
        "total": len(sorted_list),
        "appointments": sorted_list
    }
@app.get("/appointments/page")
def paginate_appointments(page: int = 1, limit: int = 3):

    total = len(appointments)
    total_pages = (total + limit - 1) // limit

    start = (page - 1) * limit
    end = start + limit

    paginated = appointments[start:end]

    return {
        "page": page,
        "limit": limit,
        "total_appointments": total,
        "total_pages": total_pages,
        "appointments": paginated
    }