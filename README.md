# Community Announcements API

A simple REST API for creating and managing community announcements. The project is built with Flask, uses SQLite for storage, and secures protected routes with JWT authentication.

This API supports:

- User registration
- User login with JWT token generation
- Creating announcements
- Viewing all announcements
- Viewing a single announcement
- Updating your own announcement
- Deleting your own announcement
- Filtering announcements by neighborhood

## Tech Stack

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Marshmallow
- Flask-JWT-Extended
- SQLite

## Project Structure

```text
communityAnnouncementAPI/
|-- app.py
|-- README.md
`-- instance/
    `-- announcements.db
```

## Features

### Authentication

- `POST /register` creates a new user
- `POST /login` verifies credentials and returns a JWT access token
- Protected endpoints require the token in the `Authorization` header

### Announcements

- `POST /announcements` creates a new announcement
- `GET /announcements` returns all announcements
- `GET /announcements/<id>` returns a single announcement
- `PUT /announcements/<id>` updates an existing announcement
- `DELETE /announcements/<id>` deletes an announcement

### Utility Endpoints

- `GET /` returns a welcome message and a list of main endpoints
- `GET /health` returns a basic health response

## How It Works

1. A user registers with a username and password.
2. The user logs in and receives a JWT access token.
3. That token is used to access protected routes.
4. When an announcement is created, it is linked to the logged-in user.
5. Only the owner of an announcement can update or delete it.

## Requirements

Install these Python packages before running the project:

```bash
pip install flask flask-sqlalchemy flask-marshmallow marshmallow-sqlalchemy flask-jwt-extended
```

If you prefer, you can place them in a `requirements.txt` file later.

## Setup and Run

### 1. Clone or open the project

```bash
git clone <your-repository-url>
cd communityAnnouncementAPI
```

### 2. Install dependencies

```bash
pip install flask flask-sqlalchemy flask-marshmallow marshmallow-sqlalchemy flask-jwt-extended
```

### 3. Run the app

```bash
python app.py
```

The API will usually run at:

```text
http://127.0.0.1:5000
```

## Database

The project uses SQLite with this configuration in `app.py`:

```python
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///announcements.db"
```

Flask creates the database automatically on startup with:

```python
with app.app_context():
    db.create_all()
```

The database file is typically stored inside the `instance/` folder.

## Authentication in Postman

For protected routes, send the JWT token in the request headers:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

If the token is missing or invalid, the API returns a `401 Unauthorized` response.

## API Endpoints

Base URL:

```text
http://127.0.0.1:5000
```

### 1. Home

**Endpoint**

```http
GET /
```

**Description**

Returns a simple welcome response and lists the main API endpoints.

### 2. Health Check

**Endpoint**

```http
GET /health
```

**Description**

Confirms that the API is running.

**Example Response**

```json
{
  "status": "ok"
}
```

### 3. Register User

**Endpoint**

```http
POST /register
```

**Request Body**

```json
{
  "username": "john",
  "password": "1234"
}
```

**Example Response**

```json
{
  "id": 1,
  "password": "1234",
  "username": "john"
}
```

### 4. Login User

**Endpoint**

```http
POST /login
```

**Request Body**

```json
{
  "username": "john",
  "password": "1234"
}
```

**Example Response**

```json
{
  "access_token": "your-jwt-token"
}
```

### 5. Create Announcement

**Endpoint**

```http
POST /announcements
```

**Authentication**

Required

**Headers**

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json
```

**Request Body**

```json
{
  "title": "Water Supply Notice",
  "message": "Water service will be unavailable from 8 AM to 2 PM.",
  "neighborhood": "Green Town"
}
```

**Example Response**

```json
{
  "created_at": "2026-03-18T05:15:00",
  "id": 1,
  "message": "Water service will be unavailable from 8 AM to 2 PM.",
  "neighborhood": "Green Town",
  "title": "Water Supply Notice",
  "user_id": 1
}
```

### 6. Get All Announcements

**Endpoint**

```http
GET /announcements
```

**Optional Query Parameter**

```text
?neighborhood=Green Town
```

**Examples**

```http
GET /announcements
GET /announcements?neighborhood=Green Town
```

### 7. Get Single Announcement

**Endpoint**

```http
GET /announcements/<id>
```

**Example**

```http
GET /announcements/1
```

### 8. Update Announcement

**Endpoint**

```http
PUT /announcements/<id>
```

**Authentication**

Required

**Rule**

Only the user who created the announcement can update it.

**Headers**

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json
```

**Request Body**

```json
{
  "title": "Updated Notice",
  "message": "The maintenance schedule has changed.",
  "neighborhood": "Green Town"
}
```

### 9. Delete Announcement

**Endpoint**

```http
DELETE /announcements/<id>
```

**Authentication**

Required

**Rule**

Only the user who created the announcement can delete it.

## Example Postman Workflow

### Step 1: Register

Send:

```http
POST http://127.0.0.1:5000/register
```

Body:

```json
{
  "username": "alice",
  "password": "1234"
}
```

### Step 2: Login

Send:

```http
POST http://127.0.0.1:5000/login
```

Body:

```json
{
  "username": "alice",
  "password": "1234"
}
```

Copy the returned `access_token`.

### Step 3: Create an Announcement

Send:

```http
POST http://127.0.0.1:5000/announcements
```

Headers:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Body:

```json
{
  "title": "Meeting Reminder",
  "message": "Community meeting at 6 PM in the main hall.",
  "neighborhood": "North Park"
}
```

### Step 4: View Announcements

Send:

```http
GET http://127.0.0.1:5000/announcements
```

### Step 5: Update Your Announcement

Send:

```http
PUT http://127.0.0.1:5000/announcements/1
```

Include the same Bearer token.

### Step 6: Delete Your Announcement

Send:

```http
DELETE http://127.0.0.1:5000/announcements/1
```

Include the same Bearer token.

## Common Errors

### 404 Not Found

This happens when the request URL is incorrect. Check the path and make sure the server is running.

Valid example routes:

- `GET /`
- `GET /health`
- `POST /register`
- `POST /login`
- `GET /announcements`
- `POST /announcements`

### 401 Unauthorized

This usually means:

- the request is missing the `Authorization` header
- the JWT token is invalid
- the token format is incorrect

Correct header format:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### 403 Unauthorized Owner Access

If a user tries to update or delete an announcement they did not create, the API returns:

```json
{
  "message": "Unauthorized"
}
```

### 401 Invalid Credentials

If the username or password is wrong during login:

```json
{
  "message": "Invalid credentials"
}
```

## Current Limitations

- Passwords are stored as plain text, which is not secure for production
- There is no input validation for missing or malformed JSON fields
- There is no pagination for announcement lists
- There is no `requirements.txt` file yet
- There are no automated tests yet
- The secret key is hardcoded in the source code

## Recommended Improvements

- Hash passwords with `werkzeug.security`
- Move secret settings into environment variables
- Add request validation
- Add unit and integration tests
- Add a `requirements.txt` file
- Add Docker support
- Add pagination and search improvements

## License

This project currently does not include a license file. If you plan to share or publish it, consider adding one such as MIT.

## Author

Prepared for the Community Announcements API project.
