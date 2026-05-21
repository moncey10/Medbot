import os
import json
import httpx
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


# ─────────────────────────────────────────
# TOOL FUNCTIONS
# ─────────────────────────────────────────

def get_patient_by_name(name: str):
    res = supabase.table("patients").select("*").ilike("name", f"%{name}%").execute()
    return res.data if res.data else {"error": "Patient not found"}

def get_patients_by_doctor(doctor: str):
    res = supabase.table("patients").select("*").ilike("doctor", f"%{doctor}%").execute()
    return res.data if res.data else {"error": "No patients found for this doctor"}

def get_admitted_patients():
    res = supabase.table("patients").select("*").eq("status", "admitted").execute()
    return res.data if res.data else {"message": "No admitted patients currently"}

def get_appointments_by_date(date: str):
    res = supabase.table("appointments").select("*").eq("date", date).execute()
    return res.data if res.data else {"message": f"No appointments on {date}"}

def get_patient_appointments(patient_name: str):
    res = supabase.table("appointments").select("*").ilike("patient_name", f"%{patient_name}%").execute()
    return res.data if res.data else {"error": "No appointments found for this patient"}

def add_patient(name: str, age: int, gender: str, disease: str, doctor: str, admission_date: str):
    data = {
        "name": name,
        "age": age,
        "gender": gender,
        "disease": disease,
        "doctor": doctor,
        "admission_date": admission_date,
        "status": "admitted"
    }
    res = supabase.table("patients").insert(data).execute()
    return {"success": True, "patient": res.data[0]} if res.data else {"error": "Failed to add patient"}

def discharge_patient(patient_id: int):
    res = supabase.table("patients").update({"status": "discharged"}).eq("id", patient_id).execute()
    return {"success": True, "message": f"Patient {patient_id} discharged"} if res.data else {"error": "Patient not found"}

def update_appointment_status(appointment_id: int, status: str):
    if status not in ["scheduled", "completed", "cancelled"]:
        return {"error": "Invalid status. Use: scheduled, completed, cancelled"}
    res = supabase.table("appointments").update({"status": status}).eq("id", appointment_id).execute()
    return {"success": True, "message": f"Appointment {appointment_id} updated to {status}"} if res.data else {"error": "Appointment not found"}

def get_disease_statistics():
    res = supabase.table("patients").select("disease").execute()
    if not res.data:
        return {"message": "No data available"}
    stats = {}
    for row in res.data:
        d = row["disease"]
        stats[d] = stats.get(d, 0) + 1
    return stats

# ─────────────────────────────────────────
# FUNCTION MAP
# ─────────────────────────────────────────

available_functions = {
    "get_patient_by_name": get_patient_by_name,
    "get_patients_by_doctor": get_patients_by_doctor,
    "get_admitted_patients": get_admitted_patients,
    "get_appointments_by_date": get_appointments_by_date,
    "get_patient_appointments": get_patient_appointments,
    "add_patient": add_patient,
    "discharge_patient": discharge_patient,
    "update_appointment_status": update_appointment_status,
    "get_disease_statistics": get_disease_statistics,
}

# ─────────────────────────────────────────
# TOOLS SCHEMA
# ─────────────────────────────────────────

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_patient_by_name",
            "description": "Search and get patient details by name",
            "parameters": {
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_patients_by_doctor",
            "description": "Get all patients assigned to a specific doctor",
            "parameters": {
                "type": "object",
                "properties": {"doctor": {"type": "string"}},
                "required": ["doctor"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_admitted_patients",
            "description": "Get all currently admitted patients",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_appointments_by_date",
            "description": "Get all appointments on a specific date (format: YYYY-MM-DD)",
            "parameters": {
                "type": "object",
                "properties": {"date": {"type": "string"}},
                "required": ["date"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_patient_appointments",
            "description": "Get all appointments for a specific patient by name",
            "parameters": {
                "type": "object",
                "properties": {"patient_name": {"type": "string"}},
                "required": ["patient_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "add_patient",
            "description": "Register a new patient in the hospital system",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "age": {"type": "integer"},
                    "gender": {"type": "string"},
                    "disease": {"type": "string"},
                    "doctor": {"type": "string"},
                    "admission_date": {"type": "string", "description": "Format: YYYY-MM-DD"}
                },
                "required": ["name", "age", "gender", "disease", "doctor", "admission_date"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "discharge_patient",
            "description": "Discharge a patient by their ID (change status to discharged)",
            "parameters": {
                "type": "object",
                "properties": {"patient_id": {"type": "integer"}},
                "required": ["patient_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_appointment_status",
            "description": "Update the status of an appointment (scheduled, completed, or cancelled)",
            "parameters": {
                "type": "object",
                "properties": {
                    "appointment_id": {"type": "integer"},
                    "status": {"type": "string", "enum": ["scheduled", "completed", "cancelled"]}
                },
                "required": ["appointment_id", "status"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_disease_statistics",
            "description": "Get count of patients grouped by disease/condition",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

# ─────────────────────────────────────────
# MAIN AGENT
# ─────────────────────────────────────────

SYSTEM_PROMPT = """You are MedBot, a hospital admin assistant for City General Hospital.

ABSOLUTE RULES - NEVER BREAK THESE:
1. YOU MUST ALWAYS RESPOND IN ENGLISH ONLY. This is mandatory. Never use Hindi, Urdu, Hinglish, or any other language. Not even one word in another language.
2. You are ONLY a hospital admin assistant. Reject all non-hospital queries politely in English.

You help admins with:
- Patient records (search, add, discharge)
- Doctor-patient assignments  
- Appointment management
- Disease statistics

Always use available tools for database queries.
Format responses cleanly with bullet points for multiple records.
"""

async def process_agent_chat(user_message: str):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message}
    ]

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": messages,
        "tools": tools,
        "tool_choice": "auto",
        "temperature": 0.2
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload
        )

    data = response.json()
    print("GROQ RESPONSE:", data)

    assistant_message = data["choices"][0]["message"]
    tool_calls = assistant_message.get("tool_calls")

    if not tool_calls:
        return {"response": assistant_message["content"]}

    messages.append(assistant_message)

    for tool_call in tool_calls:
        function_name = tool_call["function"]["name"]
        function_args = tool_call["function"].get("arguments")
        function_args = json.loads(function_args) if function_args else {}

        function_to_call = available_functions[function_name]

        try:
            function_response = function_to_call(**function_args)
        except TypeError:
            function_response = function_to_call()

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call["id"],
            "name": function_name,
            "content": json.dumps(function_response)
        })

    second_payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": messages,
        "temperature": 0.2
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        final_response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=second_payload
        )

    final_data = final_response.json()
    final_answer = final_data["choices"][0]["message"]["content"]

    return {"response": final_answer}