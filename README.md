# 🚗 Vehicle Parking App — V1

A full-stack **Vehicle Parking Management System** built with **Flask** and **SQLite** that enables users to search, book, and manage parking spots in real time, while giving admins complete control over parking lots, spots, and reservations.

---

## 📌 Overview

The Vehicle Parking App simplifies urban parking by providing a centralized platform for:

- **Users** to find available parking lots, book spots by vehicle number, and release them when done
- **Admins** to create and manage parking lots, monitor spot occupancy, and view revenue analytics

---

## ✨ Features

### 🔐 Authentication & Authorization
- Secure user registration and login with hashed passwords (Werkzeug)
- Session-based authentication with `@auth_required` and `@admin_required` decorators
- Auto-created admin account on first run (`username: admin`, `password: admin`)
- Role-based routing: admins redirected to admin panel, users to the parking dashboard

### 🅿️ Parking Lot Management *(Admin)*
- Create parking lots with name, address, pin code, price per hour, and max spots
- Parking spots are **auto-generated** when a lot is created
- Edit lot details — spots are dynamically added or removed based on capacity changes
- Delete lots (blocked if any spots are currently occupied)
- View all lots with real-time occupancy status

### 🔲 Parking Spot Management *(Admin)*
- View detailed info for individual spots
- Delete available spots (occupied spots are protected from deletion)
- Lot capacity automatically adjusted on spot deletion

### 📋 Booking & Reservation *(User)*
- Browse all parking lots with search by name, address, or max price
- Book an available spot by providing vehicle number
- Real-time spot status updates (`available` / `occupied`)
- View active reservations and full booking history
- Release a spot when done — timestamp recorded automatically

### 📊 Summary & Analytics
- **Admin view:** Revenue per parking lot (aggregated), occupancy breakdown (available vs occupied) per lot — rendered as charts
- **User view:** Personal usage stats showing number of bookings per parking lot

### 👤 User Profile
- Update username, email, name, address, pin code
- Change password with current password verification

---

## 🖥️ UI Preview

The following screenshots showcase the main pages and user interface of the application.

<table>
  <tr>
    <td align="center" width="33%">
      <img src="./Demo%20images/landing%20page.png" alt="Landing page" width="100%"><br>
      <b>Landing Page</b>
    </td>
    <td align="center" width="33%">
      <img src="./Demo%20images/login.png" alt="Login page" width="100%"><br>
      <b>Login</b>
    </td>
    <td align="center" width="33%">
      <img src="./Demo%20images/register.png" alt="Registration page" width="100%"><br>
      <b>Registration</b>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <img src="./Demo%20images/parking%20lot.png" alt="Parking lots page" width="100%"><br>
      <b>Parking Lots</b>
    </td>
    <td align="center" width="33%">
      <img src="./Demo%20images/my%20bookings%20%26%20history.png" alt="My bookings and history" width="100%"><br>
      <b>My Bookings &amp; History</b>
    </td>
    <td align="center" width="33%">
      <img src="./Demo%20images/summary.png" alt="Summary dashboard" width="100%"><br>
      <b>Summary Dashboard</b>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <img src="./Demo%20images/summary2.png" alt="Additional summary dashboard view" width="100%"><br>
      <b>Analytics View</b>
    </td>
    <td width="33%"></td>
    <td width="33%"></td>
  </tr>
</table>

---

## 🗂️ Project Structure

```
Vehicle-Parking-App---V1/
│
├── app.py              # App factory, Flask config
├── config.py           # Configuration settings
├── models.py           # Database models + auto DB init
├── routes.py           # All application routes (~560 lines)
├── api.py              # API endpoints
│
├── templates/
│   ├── index.html          # User parking dashboard
│   ├── login.html          # Login page
│   ├── register.html       # Registration page
│   ├── profile.html        # User profile
│   ├── booking_spot.html   # Active bookings & history
│   ├── summary.html        # Analytics dashboard
│   ├── admin.html          # Admin panel
│   ├── users.html          # User management
│   ├── parking_lot/        # Lot add/edit/delete/show templates
│   └── parking_spot/       # Spot detail/delete templates
│
├── static/             # CSS, JS, static assets
├── .env.sample         # Environment variable template
├── requirements.txt    # Python dependencies
└── .gitignore
```

---

## 🗃️ Database Schema

| Model | Description |
|---|---|
| `User` | Stores user credentials, profile info, and `is_admin` flag |
| `Parking_lot` | Parking lot with name, address, pin code, price/hour, max spots |
| `Parking_spot` | Individual spot linked to a lot; tracks `status` (available/occupied) |
| `Reservation` | Records a user's parking session — entry timestamp, exit timestamp, cost, vehicle number |
| `Booking_spot` | Links a user to a parking spot at booking time |

> On first run, the database is auto-created and a default **admin** account is seeded automatically.

---

## ⚙️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask |
| Database | SQLite + SQLAlchemy ORM |
| Auth | Flask session, Werkzeug password hashing |
| Frontend | Jinja2 Templates, HTML5, CSS3 |
| Analytics | Server-side aggregation with SQLAlchemy `func` |
| Config | `.env` file support |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/21f3003095/Vehicle-Parking-App---V1.git
cd Vehicle-Parking-App---V1

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.sample .env
# Edit .env with your config (SECRET_KEY, etc.)

# 5. Run the application
python app.py
```

### Access the App

Open your browser and navigate to: **`http://127.0.0.1:5000`**

### Default Admin Credentials

| Field | Value |
|---|---|
| Username | `admin` |
| Password | `admin` |

> ⚠️ Change the admin password immediately after first login.

---

## 🔄 User Flow

```
Register / Login
      ↓
Browse Parking Lots  →  Search by name, address, or max price
      ↓
Select a Spot        →  Enter vehicle number → Confirm Booking
      ↓
Active Reservation   →  View in "My Bookings"
      ↓
Release Spot         →  Exit timestamp recorded, spot freed
      ↓
Booking History      →  Full record of past reservations
```

---

## 🛡️ Admin Flow

```
Login as Admin
      ↓
Admin Dashboard      →  View all parking lots + search
      ↓
Add Parking Lot      →  Spots auto-generated based on capacity
      ↓
Edit / Delete Lot    →  Protected if spots are occupied
      ↓
View Summary         →  Revenue & occupancy charts per lot
      ↓
Manage Users         →  View all registered users
```
