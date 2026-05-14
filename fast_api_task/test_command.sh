#!/bin/bash

# Define the base URL of the API
BASE_URL="http://localhost:8000"

echo "======================================================================="
# 1. PUBLIC ENDPOINT (HEALTH CHECK)
echo "=== 1. TEST: Verify API Functionality (Health Check) ==="
curl -X GET -i "${BASE_URL}/health"
echo -e "\n-----------------------------------------------------------------------"


echo "======================================================================="
# 2. SUCCESSFUL MCQ GENERATION (Valid Users & Permitted Scopes)
echo "=== 2. TEST: Fetch MCQ (Alice - Positioning test, Databases, Size 5) ==="
curl -X GET -i \
  -H "Authorization: Basic alice:wonderland" \
  "${BASE_URL}/mcq?use=Positioning+test&subject=Databases&size=5"
echo -e "\n-----------------------------------------------------------------------"

echo "=== 3. TEST: Fetch MCQ (Bob - Validation test, Multiple Subjects, Size 10) ==="
curl -X GET -i \
  -H "Authorization: Basic bob:builder" \
  "${BASE_URL}/mcq?use=Validation+test&subject=Docker&subject=Classification&size=10"
echo -e "\n-----------------------------------------------------------------------"

echo "=== 4. TEST: Fetch MCQ (Clementine - Total Boot Camp, Automation, Size 20) ==="
curl -X GET -i \
  -H "Authorization: Basic clementine:mandarine" \
  "${BASE_URL}/mcq?use=Total+Boot+Camp&subject=Automation&size=20"
echo -e "\n-----------------------------------------------------------------------"


echo "======================================================================="
# 3. ERROR HANDLING & VALIDATION (User Requests)
echo "=== 5. TEST: HTTP 401 - Missing Authorization Header ==="
curl -X GET -i "${BASE_URL}/mcq?use=Positioning+test&subject=Databases&size=5"
echo -e "\n-----------------------------------------------------------------------"

echo "=== 6. TEST: HTTP 401 - Invalid Password (Wrong Credentials) ==="
curl -X GET -i \
  -H "Authorization: Basic alice:wrong_password" \
  "${BASE_URL}/mcq?use=Positioning+test&subject=Databases&size=5"
echo -e "\n-----------------------------------------------------------------------"

echo "=== 7. TEST: HTTP 400 - Invalid Size Scope (Size 7 Not Allowed) ==="
curl -X GET -i \
  -H "Authorization: Basic bob:builder" \
  "${BASE_URL}/mcq?use=Validation+test&subject=Docker&size=7"
echo -e "\n-----------------------------------------------------------------------"

echo "=== 8. TEST: HTTP 404 - No Matching Criteria (Non-existent Data) ==="
curl -X GET -i \
  -H "Authorization: Basic alice:wonderland" \
  "${BASE_URL}/mcq?use=NonExistentTest&subject=Databases&size=5"
echo -e "\n-----------------------------------------------------------------------"


echo "======================================================================="
# 4. ADMINISTRATIVE ENDPOINT (Write Operations & RBAC)
echo "=== 9. TEST: HTTP 403 - Blocked Question Creation (Alice Attempting Admin) ==="
curl -X POST -i \
  -H "Authorization: Basic alice:wonderland" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Intruder Alert?",
    "subject": "Automation",
    "correct": ["B"],
    "use": "Total Boot Camp",
    "answerA": "Yes",
    "answerB": "No",
    "answerC": "Maybe"
  }' \
  "${BASE_URL}/questions"
echo -e "\n-----------------------------------------------------------------------"

echo "=== 10. TEST: HTTP 201 - Successful Question Creation (Valid Admin) ==="
curl -X POST -i \
  -H "Authorization: Basic admin:4dm1N" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Which HTTP method is utilized by the question creation endpoint?",
    "subject": "Automation",
    "correct": ["B"],
    "use": "Validation test",
    "answerA": "GET",
    "answerB": "POST",
    "answerC": "PUT",
    "answerD": "DELETE"
  }' \
  "${BASE_URL}/questions"
echo -e "\n-----------------------------------------------------------------------"

echo "=== 11. TEST: HTTP 422 - Validation Error (Malformed JSON Payload) ==="
# Missing required fields like 'correct' and 'use' to force Pydantic failure
curl -X POST -i \
  -H "Authorization: Basic admin:4dm1N" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Incomplete Payload",
    "subject": "Docker",
    "answerA": "Missing Fields"
  }' \
  "${BASE_URL}/questions"
echo -e "\n======================================================================="
