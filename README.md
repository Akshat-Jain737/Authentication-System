# FastAPI Authentication & Session Management API

A robust authentication system built with FastAPI, featuring OTP-based email verification, JWT session management, secure refresh tokens, and device tracking.

## Features

- **User Registration:** Secure user sign-up with password hashing.
- **Email Verification (OTP):** Generates and sends a 6-digit OTP via email for account verification. OTPs are temporarily stored in Redis.
- **Login & Session Management:** Authenticates users and issues access tokens and secure `Lax` refresh tokens (via cookies). Tracks active sessions and device information (Browser & OS).
- **Token Refresh:** Issues new access and refresh tokens seamlessly using active sessions to keep users logged in securely.
- **Logout Options:** Allows logging out from the current device or revoking access securely across all devices.
- **Database Migrations:** Managed database schema evolution using Alembic and SQLModel.

## Tech Stack

- **Framework:** FastAPI
- **ORM:** SQLModel & SQLAlchemy
- **Database:** MySQL (using `pymysql` driver)
- **Cache/Key-Value Store:** Redis (for OTP caching)
- **Migrations:** Alembic
- **Email Handling:** FastAPI-Mail
- **Security/Auth:** Passlib, PyJWT, uuid

## Prerequisites

- Python 3.9+
- MySQL Server (running and accessible)
- Redis Server (running on default port or configured)

## Environment Variables

Create a `.env` file in the root directory of the project and configure the following variables:

```ini
# Database Settings
server=localhost
port=3306
db_user=root
password=your_database_password
Schema=your_database_name

# Email Configuration (FastAPI-Mail)
MAIL_USERNAME=your_email@example.com
MAIL_PASS=your_email_password_or_app_password
MAIL_FROM=your_email@example.com
MAIL_PORT=465
MAIL_SERVER=smtp.example.com
MAIL_FROM_NAME="Auth Service"
```

## Installation & Setup

1. **Clone the repository and navigate into the directory:**
   ```bash
   git clone git@github.com:Akshat-Jain737/Authentication-System.git
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run Database Migrations:**
   Initialize your MySQL database tables using Alembic.
   ```bash
   alembic upgrade head
   ```

5. **Start the Application:**
   ```bash
   uvicorn main:app --reload
   ```

## API Endpoints (`/auth`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/auth/register` | Registers a new user, hashes the password, and sends an OTP. |
| `POST` | `/auth/verify_email` | Verifies the OTP sent to the user's email. |
| `POST` | `/auth/resend_otp` | Resends a new OTP to the specified email. |
| `POST` | `/auth/login` | Authenticates a user and sets a secure `refresh-token` cookie. Returns an Access Token. |
| `GET`  | `/auth/refresh` | Refreshes the session using the refresh token cookie and issues a new access token. |
| `GET`  | `/auth/sessions` | Lists all active sessions with device/browser info. |
| `POST` | `/auth/logout` | Revokes the current session and deletes the refresh token cookie. |
| `POST` | `/auth/logout_from_all`| Revokes all active sessions for the user across all devices. |