import random
import json
from typing import List, Optional
import pandas as pd
from fastapi import FastAPI, HTTPException, Query, status, Depends
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

api = FastAPI(
    title="MCQ Generator API",
    description="API for generating random Multiple-Choice Questions from formatted Excel data with user authentication.",
    version="1.0.0"
)

# ---------------------------------------------------------
# 1. USER DATABASE & CONFIGURATION
# ---------------------------------------------------------
USER_DB = {
    "alice": "wonderland",
    "bob": "builder",
    "clementine": "mandarine"
}

ADMIN_PASSWORD = "4dm1N"
EXCEL_FILE = "questions_en.xlsx"

# Enables the global "Authorize" lock button at the top right of the /docs UI
header_scheme = APIKeyHeader(name="Authorization", auto_error=False)

# ---------------------------------------------------------
# 2. DYNAMIC DATABASE LOAD (Excel Parser)
# ---------------------------------------------------------
def load_questions_from_excel() -> List[dict]:
    try:
        df = pd.read_excel(EXCEL_FILE)
        
        df = df.rename(columns={
            'responseA': 'answerA', 
            'responseB': 'answerB', 
            'responseC': 'answerC', 
            'responseD': 'answerD'
        })
        
        # Auto-convert NumPy types (int64, float64, NaN) into native Python types
        json_str = df.to_json(orient="records")
        raw_records = json.loads(json_str)
        
        cleaned_records = []
        for record in raw_records:
            if isinstance(record.get("correct"), str):
                record["correct"] = [c.strip() for c in record["correct"].split(",")]
            elif record.get("correct") is None:
                record["correct"] = []
            else:
                record["correct"] = [str(record["correct"])]
                
            cleaned_records.append(record)
            
        print(f"--- SUCCESS: Loaded {len(cleaned_records)} questions from {EXCEL_FILE} ---")
        return cleaned_records
    except Exception as e:
        print(f"--- ERROR: Could not load data file: {e} ---")
        return []

# Initialize database in memory
questions_db = load_questions_from_excel()

# ---------------------------------------------------------
# 3. PYDANTIC MODELS
# ---------------------------------------------------------
class NewQuestion(BaseModel):
    question: str = Field(..., description="The title of the question")
    subject: str = Field(..., description="The category of the question")
    correct: List[str] = Field(..., description="List of correct answers")
    use: str = Field(..., description="The type of MCQ for which this question is used")
    answerA: str = Field(..., description="Answer A")
    answerB: str = Field(..., description="Answer B")
    answerC: str = Field(..., description="Answer C")
    answerD: Optional[str] = Field(None, description="The answer D (if it exists)")

# ---------------------------------------------------------
# 4. AUTHENTICATION DEPENDENCIES
# ---------------------------------------------------------
def verify_user_credentials(authorization: Optional[str] = Depends(header_scheme)) -> str:
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Authorization header is missing."
        )
        
    try:
        auth_type, credentials = authorization.split(" ", 1)
        if auth_type.lower() != "basic":
            raise ValueError()
            
        username, password = credentials.split(":", 1)
        
        if username in USER_DB and USER_DB[username] == password:
            return username
            
        raise KeyError()
        
    except (ValueError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user credentials."
        )

def verify_admin_credentials(authorization: Optional[str] = Depends(header_scheme)) -> str:
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Authorization header is missing."
        )
        
    try:
        auth_type, credentials = authorization.split(" ", 1)
        if auth_type.lower() != "basic":
            raise ValueError()
            
        username, password = credentials.split(":", 1)
        
        if password == ADMIN_PASSWORD:
            return username
            
        raise PermissionError()
        
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Action restricted to admin users only."
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Authorization header format."
        )

# ---------------------------------------------------------
# 5. API ENDPOINTS
# ---------------------------------------------------------
@api.get('/health', summary="Verify API functionality")
def health_check():
    return {"status": "functional", "message": f"API running. {len(questions_db)} questions available."}

@api.get('/mcq', summary="Generate random Multiple-Choice Questions")
def get_mcq(
    use: str = Query(..., description="The type of MCQ test (allowed: Positioning test, Validation test, Total Boot Camp)",        ),
    subject: List[str] = Query(..., description="One or more categories (Allowed: Databases, Distributed systems, Data Streaming, Docker, Classification, data science, machine-learning, Automation)",      ),
    size: int = Query(5, description="Number of questions requested (Allowed: 5, 10, 20)"),
    username: str = Depends(verify_user_credentials)
):
    if size not in [5, 10, 20]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Invalid size parameters. Only 5, 10, or 20 are allowed."
        )
        
    filtered_questions = []
    
    for q in questions_db:
        if q.get("use") == use and q.get("subject") in subject:
            filtered_questions.append(q)
    
    if not filtered_questions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="No questions found matching the given criteria."
        )
        
    random.shuffle(filtered_questions)
    result_size = min(size, len(filtered_questions))
    return filtered_questions[:result_size]

@api.post('/questions', status_code=status.HTTP_201_CREATED, summary="Create a new question (Admin only)")
def create_question(
    question_data: NewQuestion,
    admin_username: str = Depends(verify_admin_credentials)
):
    new_dict = question_data.model_dump()
    questions_db.append(new_dict)
    
    export_df = pd.DataFrame(questions_db).rename(columns={
        'answerA': 'responseA', 
        'answerB': 'responseB', 
        'answerC': 'responseC', 
        'answerD': 'responseD'
    })
    
    export_df['correct'] = export_df['correct'].apply(
        lambda x: ",".join(x) if isinstance(x, list) else x
    )
    
    try:
        export_df.to_excel(EXCEL_FILE, index=False)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Question added to memory, but failed to save to Excel file: {e}"
        )
    
    return {"status": "success", "message": "Question added and saved successfully.", "data": question_data}
