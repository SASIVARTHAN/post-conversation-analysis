# Kipps.AI Internship Task - Post-Conversation Analysis

A Django REST Framework application for performing post-conversation analysis on chat messages between users and AI assistants.

## Features

- **REST API Endpoints** for uploading conversations, triggering analysis, and retrieving reports
- **Comprehensive Analysis** with 10+ parameters including sentiment, clarity, relevance, accuracy, and more
- **Automated Cron Job** that runs daily at 12 AM to analyze new conversations
- **MySQL Database** (port 3306) for data storage

## Project Structure

```
kipps_project/
├── kipps_project/          # Main project settings
│   ├── settings.py         # Django settings with REST framework and cron config
│   └── urls.py             # Main URL configuration
├── analysis/               # Main application
│   ├── models.py          # Conversation, Message, ConversationAnalysis models
│   ├── views.py           # API endpoint views
│   ├── serializers.py     # DRF serializers
│   ├── urls.py            # App URL routing
│   ├── analysis_service.py # Analysis logic implementation
│   └── cron.py            # Cron job for automatic analysis
├── manage.py
├── requirements.txt
└── README.md
```

## Setup Instructions

### 1. MySQL Database Setup

First, ensure MySQL server is running on port 3306. Create a database for the project:

```sql
CREATE DATABASE kipps_project_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. Configure Database Credentials

Set environment variables for database connection (or modify `settings.py` directly):

**Windows (PowerShell):**
```powershell
$env:DB_NAME="kipps_project_db"
$env:DB_USER="root"
$env:DB_PASSWORD="your_password"
$env:DB_HOST="localhost"
$env:DB_PORT="3306"
```

**Windows (Command Prompt):**
```cmd
set DB_NAME=kipps_project_db
set DB_USER=root
set DB_PASSWORD=your_password
set DB_HOST=localhost
set DB_PORT=3306
```

**Linux/macOS:**
```bash
export DB_NAME=kipps_project_db
export DB_USER=root
export DB_PASSWORD=your_password
export DB_HOST=localhost
export DB_PORT=3306
```

**Alternative:** You can also directly edit `kipps_project/settings.py` and replace the default values in the `DATABASES` configuration.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download TextBlob Corpora

TextBlob requires NLTK corpora for sentiment analysis:

```bash
python -m textblob.download_corpora
```

### 5. Run Migrations

Create the database tables:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser (Optional)

To access the Django admin panel:

```bash
python manage.py createsuperuser
```

### 7. Setup Cron Jobs

Add the cron job to your system:

```bash
python manage.py crontab add
```

**Note for Windows Users**: `django-crontab` requires a Unix-like system (Linux/macOS). On Windows, you can:
- Use WSL (Windows Subsystem for Linux)
- Use a task scheduler alternative
- Run the cron function manually for testing (see below)

### 8. Run Development Server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`

## API Endpoints

### 1. Upload Conversation

**POST** `/api/conversations/`

Upload a chat JSON to create a conversation with messages.

**Request Body:**
```json
{
    "title": "Customer Support Chat",
    "messages": [
        {
            "sender": "user",
            "text": "Hello, I need help with my account"
        },
        {
            "sender": "ai",
            "text": "Hi! I'd be happy to help you with your account. What seems to be the issue?"
        },
        {
            "sender": "user",
            "text": "I can't log in"
        },
        {
            "sender": "ai",
            "text": "I understand that's frustrating. Let me help you reset your password."
        }
    ]
}
```

**Response (201 Created):**
```json
{
    "id": 1,
    "title": "Customer Support Chat",
    "created_at": "2024-01-15T10:30:00Z",
    "messages": [
        {
            "id": 1,
            "sender": "user",
            "text": "Hello, I need help with my account",
            "created_at": "2024-01-15T10:30:00Z"
        },
        ...
    ]
}
```

### 2. Trigger Analysis

**POST** `/api/analyse/`

Trigger analysis for a specific conversation.

**Request Body:**
```json
{
    "conversation_id": 1
}
```

**Response (201 Created):**
```json
{
    "id": 1,
    "conversation": {
        "id": 1,
        "title": "Customer Support Chat",
        "created_at": "2024-01-15T10:30:00Z",
        "messages": [...]
    },
    "clarity_score": 0.85,
    "relevance_score": 0.92,
    "accuracy_score": 0.88,
    "completeness_score": 0.90,
    "sentiment": "positive",
    "empathy_score": 0.87,
    "resolution": true,
    "escalation_needed": false,
    "fallback_frequency": 0,
    "overall_score": 0.88,
    "created_at": "2024-01-15T10:35:00Z"
}
```

### 3. Get Reports

**GET** `/api/reports/`

Retrieve all analysis results.

**Query Parameters (Optional):**
- `conversation_id`: Filter by specific conversation ID
- `sentiment`: Filter by sentiment (`positive`, `neutral`, `negative`)
- `min_score`: Minimum overall score (0.0 to 1.0)

**Examples:**
```
GET /api/reports/
GET /api/reports/?conversation_id=1
GET /api/reports/?sentiment=positive
GET /api/reports/?min_score=0.8
GET /api/reports/?sentiment=positive&min_score=0.85
```

**Response (200 OK):**
```json
{
    "count": 2,
    "results": [
        {
            "id": 1,
            "conversation": {...},
            "clarity_score": 0.85,
            "relevance_score": 0.92,
            ...
        },
        ...
    ]
}
```

## Analysis Parameters

The system analyzes conversations using the following 10+ parameters:

1. **clarity_score** (0.0-1.0): How clear and understandable the conversation was
2. **relevance_score** (0.0-1.0): How relevant the AI responses were to user queries
3. **accuracy_score** (0.0-1.0): Accuracy of information provided
4. **completeness_score** (0.0-1.0): How complete the responses were
5. **sentiment**: Overall sentiment (`positive`, `neutral`, `negative`) using TextBlob
6. **empathy_score** (0.0-1.0): Level of empathy shown in responses
7. **resolution** (boolean): Whether the conversation was resolved
8. **escalation_needed** (boolean): Whether escalation to human agent is needed
9. **fallback_frequency** (integer): Count of fallback phrases detected (e.g., "I don't know")
10. **overall_score** (0.0-1.0): Weighted average of key metrics

## Testing the API

### Using cURL

#### 1. Upload a Conversation
```bash
curl -X POST http://127.0.0.1:8000/api/conversations/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Conversation",
    "messages": [
      {"sender": "user", "text": "Hello"},
      {"sender": "ai", "text": "Hi! How can I help you?"},
      {"sender": "user", "text": "I need assistance"},
      {"sender": "ai", "text": "I would be happy to help. What do you need?"}
    ]
  }'
```

#### 2. Trigger Analysis
```bash
curl -X POST http://127.0.0.1:8000/api/analyse/ \
  -H "Content-Type: application/json" \
  -d '{"conversation_id": 1}'
```

#### 3. Get Reports
```bash
curl http://127.0.0.1:8000/api/reports/
```

### Using Postman

1. **Upload Conversation:**
   - Method: POST
   - URL: `http://127.0.0.1:8000/api/conversations/`
   - Headers: `Content-Type: application/json`
   - Body (raw JSON): Use the example JSON from the API documentation above

2. **Trigger Analysis:**
   - Method: POST
   - URL: `http://127.0.0.1:8000/api/analyse/`
   - Headers: `Content-Type: application/json`
   - Body (raw JSON): `{"conversation_id": 1}`

3. **Get Reports:**
   - Method: GET
   - URL: `http://127.0.0.1:8000/api/reports/`
   - Optional: Add query parameters in the Params tab

## Cron Job Configuration

### Automatic Setup

The cron job is configured to run daily at 12 AM (midnight) to automatically analyze any new conversations that haven't been analyzed yet.

**Setup:**
```bash
python manage.py crontab add
```

**View active cron jobs:**
```bash
python manage.py crontab show
```

**Remove cron jobs:**
```bash
python manage.py crontab remove
```

### Manual Testing

To test the cron job manually without waiting for the scheduled time:

**Option 1: Using Django Shell**
```bash
python manage.py shell
```
Then in the shell:
```python
from analysis.cron import analyze_new_conversations
result = analyze_new_conversations()
print(result)
```

**Option 2: Using Django Management Command**

Create a custom management command (optional):
```bash
python manage.py shell -c "from analysis.cron import analyze_new_conversations; analyze_new_conversations()"
```

**Option 3: Direct Python Execution**
```python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kipps_project.settings')
django.setup()

from analysis.cron import analyze_new_conversations
analyze_new_conversations()
```

## Database Models

### Conversation
- `id`: Primary key
- `title`: Conversation title
- `created_at`: Timestamp

### Message
- `id`: Primary key
- `conversation`: Foreign key to Conversation
- `sender`: Either "user" or "ai"
- `text`: Message content
- `created_at`: Timestamp

### ConversationAnalysis
- `id`: Primary key
- `conversation`: One-to-one relationship with Conversation
- All analysis parameters (clarity_score, relevance_score, etc.)
- `created_at`: Timestamp

## Admin Interface

Access the Django admin at `http://127.0.0.1:8000/admin/` to:
- View and manage conversations
- View and manage messages
- View and manage analysis results
- Filter and search through data

## Notes

- **Sentiment Analysis**: Uses TextBlob library which analyzes text polarity
- **Score Generation**: Currently uses random values between 0.6-1.0 for demonstration. In production, you would implement more sophisticated analysis algorithms
- **Fallback Detection**: Detects phrases like "I don't know", "I'm not sure", etc.
- **Resolution Detection**: Checks for keywords like "thank", "thanks", "solved" in the last user message
- **Escalation Detection**: Looks for keywords like "manager", "complaint", "escalate"

## Troubleshooting

### TextBlob Issues
If you encounter issues with TextBlob, ensure corpora are downloaded:
```bash
python -m textblob.download_corpora
```

### Cron Job Not Running (Windows)
On Windows, use WSL or run the cron function manually. The cron job function can be called directly from Django shell.

### Migration Issues
If you encounter migration issues:
```bash
python manage.py makemigrations analysis
python manage.py migrate
```

### MySQL Connection Issues
If you encounter MySQL connection errors:

1. **Verify MySQL is running:**
   ```bash
   # Check if MySQL is running on port 3306
   netstat -an | findstr 3306  # Windows
   netstat -an | grep 3306     # Linux/macOS
   ```

2. **Check database credentials:** Ensure the database name, username, and password are correct in your environment variables or `settings.py`.

3. **Verify database exists:** Make sure you've created the database:
   ```sql
   CREATE DATABASE kipps_project_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

4. **Check user permissions:** Ensure the MySQL user has proper permissions:
   ```sql
   GRANT ALL PRIVILEGES ON kipps_project_db.* TO 'your_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

5. **PyMySQL installation:** If you get import errors, ensure PyMySQL is installed:
   ```bash
   pip install PyMySQL
   ```

## License

This project is created for the Kipps.AI Internship Task.

