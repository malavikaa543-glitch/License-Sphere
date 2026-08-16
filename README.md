# 🔐 LicenseSphere

### Smart Software License & Audit Management Platform

> **Know what you own. Know what you use. Optimize what you spend.**

LicenseSphere is an **enterprise software license management platform** designed to help organizations track software licenses, monitor usage, manage contracts, identify unused licenses, and optimize software spending.

It provides a centralized way to understand **what software a company owns, who is using it, when contracts expire, and where unnecessary costs can be reduced**.

---

## 💡 Problem

Organizations often use dozens or hundreds of software products across different departments.

Without proper license management, companies can face:

* Unused or underutilized licenses
* Unnecessary software costs
* Expired contracts
* License compliance risks
* Difficulty tracking software ownership
* Manual auditing processes

LicenseSphere brings this information together into one platform.

---

## 🎯 Core Concept

```text
Software
   ↓
License
   ↓
Employee / Team Assignment
   ↓
Usage & Cost Tracking
   ↓
Audit
   ↓
Optimization
```

The goal is not just to **track licenses**, but to help companies make better decisions about their software investments.

---

## ⚡ Key Features

### 📦 Software Asset Management

Maintain software records including:

* Software name
* Vendor
* License type
* Total licenses
* Active assignments
* Cost
* Renewal date
* Status

### 👥 License Assignment

Track which employees or teams are using specific software licenses.

### 💰 Cost Optimization

Identify opportunities such as:

```text
100 Licenses Purchased
        ↓
72 Licenses Used
        ↓
28 Unused Licenses
        ↓
Potential Cost Saving
```

### 📄 Contract Management

Store and track software contracts with:

* Vendor
* Contract dates
* Renewal dates
* Contract value
* Status

### 🔍 Audit Management

Maintain a record of license-related activities and compliance checks.

### 💡 Recommendations

Generate optimization recommendations such as:

* Remove unused licenses
* Reallocate licenses
* Review upcoming renewals
* Identify underutilized software
* Consolidate software subscriptions

### 💵 Savings Tracking

Track estimated and realized savings resulting from license optimization.

---

## 🧪 Example

A company owns:

```text
Microsoft 365
Purchased Licenses : 500
Active Users       : 430
Unused Licenses    : 70
```

LicenseSphere identifies the unused licenses and calculates a potential cost-saving opportunity.

Instead of simply displaying the numbers, the system can generate an actionable recommendation:

> **70 Microsoft 365 licenses are currently unused. Consider reducing the license count during the next renewal.**

---

## 🏗️ System Architecture

```text
┌──────────────────────────┐
│       Web Interface      │
│      HTML / CSS / JS     │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│       Flask Backend      │
│       REST APIs          │
└────────────┬─────────────┘
             │
             ▼
┌──────────────────────────┐
│       SQLite Database    │
│                          │
│ Software                 │
│ Employees                │
│ Assignments              │
│ Contracts                │
│ Recommendations          │
│ Audits                   │
│ Savings                  │
└──────────────────────────┘
```

---

## 🛠️ Technology Stack

| Layer           | Technology            |
| --------------- | --------------------- |
| Frontend        | HTML, CSS, JavaScript |
| Backend         | Python, Flask         |
| Database        | SQLite                |
| API             | REST                  |
| Database Access | SQLite3               |
| Version Control | Git & GitHub          |

---

## 📂 Project Structure

```text
LicenseSphere/
│
├── app.py
├── database.db
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
└── README.md
```

The project intentionally uses a **simple architecture** to keep the prototype easy to understand, run, and extend.

---

## 📊 Core Data Model

LicenseSphere manages several connected entities:

```text
Software
   │
   ├── Licenses
   │
   ├── Assignments ─── Employees
   │
   ├── Contracts
   │
   ├── Audits
   │
   ├── Recommendations
   │
   └── Savings
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/your-username/LicenseSphere.git
cd LicenseSphere
```

### 2. Install dependencies

```bash
pip install flask
```

### 3. Run the application

```bash
python app.py
```

### 4. Open in browser

```text
http://127.0.0.1:5000
```

The application automatically initializes the SQLite database and loads sample enterprise data.

---

## 🔮 Future Scope

LicenseSphere can be extended with:

* Role-based access control
* SSO integration
* Automated license discovery
* Integration with cloud/software vendors
* Usage telemetry
* Automated renewal alerts
* Advanced compliance rules
* Multi-organization support
* Exportable audit reports
* Advanced license optimization algorithms

---

## 🎓 Project Highlights

LicenseSphere demonstrates practical concepts in:

* **Software Asset Management**
* **License Governance**
* **Cost Optimization**
* **Contract Management**
* **Audit Management**
* **REST API Development**
* **Database Design**
* **Business Logic**
* **Enterprise Application Development**

---

## 📌 Project Status

**Status:** Prototype / Development

LicenseSphere is an enterprise-oriented prototype focused on **software license visibility, governance, compliance, and cost optimization**.

---

## 👩‍💻 Author

**Malavikaa S**

B.Tech Computer Science & Engineering
2023–2027

---

### 🔐 LicenseSphere

**Manage software smarter. Control costs better.**
