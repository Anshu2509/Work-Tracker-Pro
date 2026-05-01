# 🚀 Work Tracker Pro

A modern **Task Management Web App** built with Flask that allows users to manage tasks and receive email reminders.

---

## ✨ Features

* 🔐 User Authentication (Signup/Login)
* 📝 Add & Delete Tasks
* ⏰ Due Date & Time
* 📧 Email Reminder System
* 🎯 Priority Levels
* 🎨 Beautiful UI

---

## 🧠 Tech Stack

* Python (Flask)
* SQLite
* HTML, CSS, JavaScript
* Flask-Login
* SQLAlchemy
* APScheduler

---

## 📂 Project Structure

```
project/
│── app.py
│── requirements.txt
│── test_mail.py
│
├── templates/
│   │── index.html
│   │── login.html
│   │── signup.html
│
├── static/
│   │── style.css
│   │── script.js
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone Repository

```
git clone https://github.com/your-username/work-tracker-pro.git
cd work-tracker-pro
```

---

### 2️⃣ Create Virtual Environment

```
python -m venv venv
```

Activate:

Windows:

```
venv\Scripts\activate
```

Mac/Linux:

```
source venv/bin/activate
```

---

### 3️⃣ Install Dependencies

```
pip install -r requirements.txt
```

---

### 4️⃣ Run the App

```
python app.py
```

Open in browser:

```
http://127.0.0.1:5000
```

---

## 📧 Email Setup (IMPORTANT)

### 🔐 Step 1: Enable 2-Step Verification

Go to your Google Account → Security → Enable 2-Step Verification

---

### 🔑 Step 2: Generate App Password

* Go to App Passwords
* Select:

  * App → Mail
  * Device → Other (Work Tracker)
* Click Generate

👉 You will get a **16-digit password**

Example:

```
abcd efgh ijkl mnop
```

---

### ⚙️ Step 3: Update `app.py`

```
SMTP_USER = "your_email@gmail.com"
SMTP_PASSWORD = "your_16_digit_app_password"
```

---

### 🧪 Step 4: Test Email

```
python test_mail.py
```

---

## ⚠️ Security Notes

* ❌ Do NOT upload passwords
* ❌ Do NOT upload database
* ✔ Use `.gitignore`

---

## 📌 .gitignore

Create file:

```
venv/
__pycache__/
*.pyc
*.db
.env
```

---

## 🚀 GitHub Commands

```
git init
git add .
git commit -m "Initial commit - Work Tracker Pro"
git branch -M main
git remote add origin https://github.com/your-username/work-tracker-pro.git
git push -u origin main
```

---

## 👨‍💻 Author

Anshu Raj

---

## ⭐ Support

Give a star ⭐ if you like this project
