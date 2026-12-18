# Placement Recommendation System

A full-stack placement portal built with **React, FastAPI and MySQL**. Admins manage students, companies, job roles and applications. Students sign in to see their own eligible jobs, applications and a placement prediction.

## Screenshots

**Login** (student and admin roles)

![Login](screenshots/login.png)

**Dashboard**

![Dashboard](screenshots/dashboard.png)

**Recommendations** (eligible-jobs finder and recommendation log)

![Recommendations](screenshots/recommendations.png)

**ML Predictions** (Random Forest placement probability and advice)

![ML Predictions](screenshots/ml-predictions.png)

## Features

- Student records with academics (CGPA, 10th %, 12th %, backlogs)
- Companies and job roles with eligibility criteria
- Applications with an automatic eligibility check (a database trigger and the API both enforce it)
- Eligible-jobs finder and recommendation log per student
- Job matching ranked by cosine similarity
- Placement predictor (Random Forest) with advice based on the student's own marks
- Login with admin and student roles: students see only their own data and cannot edit or delete

**Note:** the predictor is trained on a small made-up dataset, so treat it as a demo, not a real forecast.

## Tech stack

React (Create React App) | FastAPI (Python) | MySQL | scikit-learn | bcrypt

## Folder structure

```
backend/
  main.py            app setup and login check
  security.py        sign-in tokens and student access rules
  database.py        MySQL connection
  ml_model.py        placement predictor
  training_data.py   sample training data
  schema.sql         tables, views and triggers
  seed.py            optional sample data
  create_admin.py    creates an admin login
  routes/            students, companies, jobs, applications,
                     recommendations, auth, ml
frontend/src/        React pages, components and api.js
start.bat            starts everything on Windows
```

## Setup

You need Python 3, Node.js and MySQL.

### 1. Database

`schema.sql` is for a **new, empty database only**. It drops and recreates its tables.

```
mysql -u root -p -e "CREATE DATABASE placement_recommendation_system"
mysql -u root -p placement_recommendation_system < backend/schema.sql
```

### 2. Backend

Create `backend/.env`:

```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=yourpassword
DB_NAME=placement_recommendation_system
SECRET_KEY=any-long-random-text
```

Then, from the `backend` folder:

```
pip install -r requirements.txt
python seed.py            # optional: made-up sample data
python create_admin.py    # creates your admin login
uvicorn main:app --reload
```

API docs: http://localhost:8000/docs

### 3. Frontend

In a second terminal:

```
cd frontend
npm install
npm start
```

Open http://localhost:3000. On Windows you can instead double-click `start.bat`, which starts both servers and uses http://localhost:3001.

## Using it

- Sign in on the **Admin** tab with the account from `create_admin.py`.
- Add a student with their marks. The student can then register using **the same email** and sign in on the **Student** tab.
- With sample data loaded, the students are asha@example.com, ravi@example.com and meena@example.com.

## Limitations

- Registration links an account to the student's email but does not verify that the person owns it.
- Built for local use. Deploying it needs HTTPS, a fixed `SECRET_KEY` and proper hosting.
