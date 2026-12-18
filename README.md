# CampusLink-KE Backend API

![Backend CI](https://github.com)

**CampusLink-KE** is a campus-exclusive social networking platform built for Kenyan university students. Students create verified profiles (with automatic verification for `.ac.ke` institutional emails), share project and startup ideas, find teammates, join campus communities, and discover verified internships, industrial attachments, hackathons, and scholarships.

---

## Live Links & Project Resources
- **Live Public Backend API:** [https://campuslink-ke-backend.onrender.com](https://campuslink-ke-backend.onrender.com)
- **Live Interactive API Docs (Swagger UI):** [https://onrender.com](https://onrender.com)
- **Live ReDoc API Reference:** [https://onrender.com](https://onrender.com)
- **Frontend Repository:** https://github.com/Skysparl/CampusLink-KE-Frontend
- **Database Schema Diagram:** [`docs/Database-schema.png`](docs/Database-schema.png)
- 
  **Pitch Slides:** [CampusLink KE Pitch Slides](https://docs.google.com/presentation/d/1-4CV6i66oW28nhXLYLIOdXUimhLm8ZEvpx8hgbBXzSg/edit?usp=sharing)

> **Note:** Hosted on Render's free tier—if the service has been idle for 15+ minutes, the first request may take ~30–50 seconds to wake up.

---

## Technologies Used
- **Backend Framework:** FastAPI & Uvicorn
- **Database & ORM:** SQLAlchemy 2.0 (SQLite for local development / PostgreSQL-ready)
- **Data Validation & Settings:** Pydantic v2 & `pydantic-settings`
- **Authentication & Security:** OAuth2 Password Flow with JWT (`PyJWT` & `bcrypt`) + `.ac.ke` email verification
- **Opportunity Scraper:** `httpx` & `BeautifulSoup4`
- **Testing & CI:** Pytest, FastAPI `TestClient` (in-memory SQLite + `dependency_overrides`), GitHub Actions

---

## Database Entity Relationship Diagram (ERD)
Designed using [dbdiagram.io](https://dbdiagram.io) covering `users`, `posts`, `connections`, `communities`, `community_members`, and `opportunities`:

![CampusLink-KE Database ERD](docs/Database-schema.png)

---

## API Endpoints Overview

| Module | Prefix | Key Endpoints | Description |
| :--- | :--- | :--- | :--- |
| **Authentication** | `/auth` | `POST /register`, `POST /token` | Student onboarding, `.ac.ke` auto-verification, and JWT login |
| **Student Profiles** | `/users` | `GET /me`, `PATCH /me`, `GET /{id}` | View/update student profile (`school`, `course`, `skills`, `looking_for`) |
| **Posts & Ideas** | `/posts` | `GET /`, `POST /`, `GET /{id}`, `PATCH /{id}`, `DELETE /{id}` | Share ideas or teammate requests with type/status filtering |
| **Connections** | `/connections` | `POST /`, `GET /`, `PATCH /{id}` | Send, list, accept, or reject teammate collaboration requests |
| **Communities** | `/communities` | `GET /`, `POST /`, `POST /{id}/join` | Create and join campus or national student communities |
| **Opportunities** | `/opportunities` | `GET /`, `POST /`, `PATCH /{id}/verify`, `POST /scrape` | Browse/post verified opportunities and scrape new listings |

---

## Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Skysparl/CampusLink-KE-Backend.git
   cd CampusLink-KE-Backend
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   Create a `.env` file in the root directory (see `.env.example`):
   ```env
   DATABASE_URL=sqlite:///./campuslink.db
   SECRET_KEY=your-secret-key-here
   USE_MOCK_DATA=false
   ```

5. **Run the development server:**
   ```bash
   uvicorn app.main:app --reload
   ```
   Open **`http://127.0.0`** in your browser to explore and test every endpoint locally.

---

## Mock Mode (For Frontend Development & Testing)
All core endpoints support mock responses so frontend developers and tests can run without live database records. Start the server with `USE_MOCK_DATA=true`:

```bash
USE_MOCK_DATA=true uvicorn app.main:app --reload
```

---

## Running Automated Tests
Run the full `pytest` suite (40 unit and integration tests covering auth, profiles, posts, connections, communities, opportunities, and the HTML scraper):

```bash
pytest -v
```

---

## Collaboration & Git Workflow
- **Branching:** All features and fixes are developed on dedicated branches (`feat/*`, `fix/*`, `docs/*`, `ci/*`) and merged into `main` via Pull Requests.
- **Automated CI:** Every push and Pull Request to `main` runs `pytest -v` via `.github/workflows/backend-ci.yml`.
- **Issue Tracking:** Managed via our linked GitHub Project Kanban board.

