# 🥗 Healthify - Diet Planner

A Python-based CLI diet planning application that generates **personalized meal plans** using the **Spoonacular API**, with calorie & macro tracking, weekly diet management, and visual nutritional insights.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 **User Authentication** | Secure signup & login with bcrypt password hashing |
| 📊 **BMI Calculator** | Auto-calculates BMI and suggests a health goal |
| 🔥 **Calorie Calculator** | Uses Mifflin-St Jeor formula + activity multiplier (TDEE) |
| 💪 **Macro Calculator** | Calculates protein, carbs & fat based on your goal |
| 🍽️ **AI Diet Plans** | Generates single-day or weekly meal plans via Spoonacular API |
| 🔬 **Micronutrient Filtering** | Filter meals based on Iron, Calcium, Vitamin C/D, Zinc, Magnesium |
| 📋 **Manage Diet Plans** | View, delete, and recalculate existing diet plans |
| 📆 **Daily Meal Tracker** | Log actual meals and compare with your planned diet |
| 📈 **Nutritional Insights** | Visual charts (Matplotlib) for calorie & macro breakdowns |
| 📤 **Export Plans** | Export your complete profile & diet plans to a `.txt` file |

---

## 🛠️ Tech Stack

- **Language**: Python 3
- **Database**: SQLite (`users.db`)
- **API**: [Spoonacular Food API](https://spoonacular.com/food-api)
- **Libraries**:
  - `sqlite3` — Local database
  - `bcrypt` — Password hashing
  - `requests` — API calls
  - `matplotlib` — Charts & graphs
  - `python-dotenv` — Secure API key management
  - `datetime` — Timestamps

---

## 📁 Project Structure

```
Healthify - Diet Planner/
│
├── Healthify.py          # Main application file
├── .env                  # API key (NOT pushed to GitHub)
├── .gitignore            # Git ignore rules
├── -- SQLite.sql         # SQL schema reference
├── users.db              # Auto-generated SQLite database
└── README.md             # Project documentation
```

---

## 🗃️ Database Schema

| Table | Purpose |
|---|---|
| `user_details` | Stores user login credentials |
| `user_information` | Stores health profile and preferences |
| `single_day_diet` | Stores single-day meal plans |
| `weekly_diet` | Stores full weekly meal plans |

---

## ⚙️ Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR-USERNAME/Healthify-Diet-Planner.git
cd Healthify-Diet-Planner
```

### 2. Install dependencies
```bash
pip install bcrypt requests matplotlib python-dotenv
```

### 3. Set up your API key

Get a free API key from [Spoonacular](https://spoonacular.com/food-api), then create a `.env` file:

```
SPOONACULAR_API_KEY=your_api_key_here
```

> ⚠️ **Never share your API key or push `.env` to GitHub!**

### 4. Run the application
```bash
python Healthify.py
```

---

## 🚀 How to Use

```
1. Signup      → Create a new account
2. Login       → Access your dashboard
```

### Dashboard Options:
```
1. Create Diet Plan       → Enter health profile → Get AI-powered meal plan
2. Manage Existing Diet   → View / Delete / Recalculate / Export plans
3. Track Single Day Meals → Log meals & compare with your plan (with charts)
4. Nutritional Insights   → View macro & micronutrient pie charts
5. Logout
```

---

## 📊 Sample Workflow

1. **Sign up** with email & password
2. Enter your **age, weight, height, gender, activity level**
3. App auto-calculates your **BMI**, **daily calories**, and **macros**
4. Choose **diet type** (Vegan, Keto, etc.), allergies, cuisine preferences
5. Generate a **single-day or weekly meal plan** via Spoonacular API
6. **Track your daily meals** and view charts comparing planned vs. actual intake
7. **Export** your full profile and diet plans as a `.txt` file

---

## 📄 License

This project is for educational purposes as part of a college semester project.

---

