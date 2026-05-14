# MCQ Generator API - Architecture Documentation

## 1. Framework Choice: FastAPI
FastAPI was selected for this project due to its high execution performance, native support for asynchronous Python concurrency, and its automatic generation of interactive, compliant documentation using Swagger UI (accessible at `/docs`). And it was the task for this topic.

## 2. Data Storage and State Management
* **In-Memory Cache:** At application startup, the entire contents of `questions_en.xlsx` are read and loaded into an in-memory Python list. This enables rapid routing, filtration, and random shuffling operations.
* **Excel Synchronization:** Whenever an administrative user posts a new question, the in-memory array is instantly appended. To guarantee durability, the updated structure is immediately mapped back and exported to disk via pandas, overwriting the Excel spreadsheet file in real time.
* **NumPy Compatibility Pipeline:** Pandas implicitly casts spreadsheet variables into type-specific NumPy elements (like `int64` or `float64`), which are incompatible with default JSON serialization. To resolve this, data structures are cast into standard JSON strings via `.to_json()` and structural dicts are regenerated via `json.loads()`.

## 3. Security Framework (Basic Authentication)
* **Native Dependency Injection:** The authentication layers are isolated using FastAPI's `Depends` system to secure endpoints individually.
* **Header Interception:** An `APIKeyHeader` schema extracts the incoming HTTP `Authorization` field. It parses unencoded strings strictly in the format `Basic username:password` as specified by the assignment requirements, bypassing the typical Base64 decryption step for simplicity.
* **Access Control Levels:**
  * **User Access (`/mcq`):** Verifies the extracted credentials against the defined customer database mapping (Alice, Bob, Clementine).
  * **Admin Access (`/questions`):** Validates that the submitted authorization text contains the required password string `4dm1N` before allowing file write transactions.

## 4. Error Management and Input Validation
* **Strict Type Safety:** Incoming payloads are vetted against a Pydantic object blueprint (`NewQuestion`). Any parsing errors immediately yield a structured `422 Unprocessable Entity` response.
* **Conditional HTTP Contexts:** Meaningful error codes are triggered for edge cases: `401 Unauthorized` for bad logins, `403 Forbidden` for unprivileged admin access attempts, and `400 Bad Request` if invalid question scopes (like a count of 7) are passed.
