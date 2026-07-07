# Movie Review API

A robust RESTful API built with **Django** and **Django REST Framework (DRF)** for cataloging movies and managing user reviews and comments.

## Key Features
- **Custom User Management**: Utilizes a custom user model `CustomUser` where `username` is the primary key.
- **Expiring Token Authentication**: Built-in DRF token authentication extended with `ExpiringTokenAuthentication` where tokens automatically expire and are deleted from the database after **20 minutes** of inactivity.
- **Role-Based Access Control (RBAC)**:
  - **Admins (Staff Users)**: Full access to manage movies (create, update, delete) and moderate user comments (view all, delete inappropriate reviews). Admins are explicitly restricted from modifying the text of users' comments.
  - **Authenticated Users**: Can view all movies, list non-staff users, view their own comments, write new comments, and modify/delete their own comments.
- **Interactive Comment Counter**: When listing movies or retrieving movie details, the API dynamically includes a `Number of Comments` field representing the total comment count.

---

## Database Models & Schema

The project defines three main models inside the `api` app:

1. **`CustomUser`** (defined in [models.py](file:///d:/Code/Python/django/Movie%20Review%20API/api/models.py)):
   - Extends Django's `AbstractUser`.
   - `username` (CharField, max length 255): Primary Key, unique.
   - `email` (EmailField): Unique.
   - `is_active` (BooleanField): Defaults to `True`.
   - `is_staff` (BooleanField): Defaults to `False`.
   - Managed by [CustomUserManager](file:///d:/Code/Python/django/Movie%20Review%20API/api/managers.py) for safe creation of users and superusers.

2. **`Movie`** (defined in [models.py](file:///d:/Code/Python/django/Movie%20Review%20API/api/models.py)):
   - `title` (CharField, max length 255): The title of the movie.
   - `description` (TextField): Description or plot summary.
   - `genre` (CharField, max length 100): The movie genre.

3. **`Comments`** (defined in [models.py](file:///d:/Code/Python/django/Movie%20Review%20API/api/models.py)):
   - `movie` (ForeignKey): Links to the `Movie` model. Deletion cascades.
   - `user` (ForeignKey): Links to the `CustomUser` model. Uses `models.DO_NOTHING` deletion policy.
   - `text` (TextField): The comment/review text.

---

## API Endpoints

All endpoints are prefixed with `/api/`.

### Authentication & User Management
| Endpoint | HTTP Method | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `POST /api/register/` | `POST` | None | Register a new user (`username`, `email`, `password`). Returns the registered user and a session token. |
| `POST /api/login/` | `POST` | None | Authenticate with username and password. Returns a session token. |
| `POST /api/logout/` | `POST` | Yes | Invalidate (delete) the active authentication token from the database. |
| `GET /api/users/` | `GET` | Yes | List all non-staff users in the system (returns `username` and `email`). |

### Movie Management
| Endpoint | HTTP Method | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `GET /api/movies/` | `GET` | Yes | List all movies, including their associated comments and the total comment count. |
| `POST /api/movies/` | `POST` | Yes (Admin Only) | Add a new movie. |
| `GET /api/movie/<int:pk>` | `GET` | Yes | Retrieve details of a specific movie. |
| `PUT /api/movie/<int:pk>` | `PUT` | Yes (Admin Only) | Update a movie details. |
| `DELETE /api/movie/<int:pk>` | `DELETE` | Yes (Admin Only) | Delete a movie. |

### Comments & Reviews
| Endpoint | HTTP Method | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `GET /api/comments/` | `GET` | Yes | List comments. Regular users see only their own comments. Staff/admins see all comments. |
| `POST /api/comments/` | `POST` | Yes | Add a new comment to a movie. (Requires JSON: `{"movie": <movie_id>, "text": "<text>"}`) |
| `PUT /api/comment/<int:id>/` | `PUT` | Yes | Update a comment's text. Allowed only for the comment owner. Admins are blocked from editing comments. |
| `DELETE /api/comment/<int:id>/` | `DELETE` | Yes | Delete a comment. Allowed for the comment owner or any admin/staff member. |

---

## Installation & Local Setup

### Prerequisites
- Python 3.10+
- `pip` package manager

### 1. Set Up Virtual Environment (Optional but Recommended)
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### 2. Install Dependencies
Make sure you have Django and Django REST Framework installed:
```bash
pip install django djangorestframework
```

### 3. Run Migrations
Generate and apply database migrations to setup the SQLite database:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create a Superuser (Admin)
To manage movies and oversee comments, create an administrator account:
```bash
python manage.py createsuperuser
```

### 5. Run the Development Server
```bash
python manage.py runserver
```
The application will be running locally at `http://127.0.0.1:8000/`.

---

## Running Tests

To verify endpoint functionality, permissions, and token expiration logic, run the test suite:
```bash
python manage.py test
```
