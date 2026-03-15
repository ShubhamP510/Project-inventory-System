📦 Inventory Management System

A modern Inventory Management System built using Django, MySQL, Bootstrap, and Chart.js to manage products, stock levels, and inventory analytics with a clean admin dashboard.

🚀 Features

✅ User Authentication (Login / Register)
✅ Role-Based Access Control (Admin / Staff / Employee)
✅ Product Management (Add, Update, Delete)
✅ Image Upload for Products
✅ Search & Category Filter
✅ Pagination for Product List
✅ CSV Export for Inventory Data
✅ Inventory Dashboard with Charts
✅ Low Stock Alerts
✅ Responsive Modern UI
✅ REST API for Product Operations

🖥️ Dashboard Preview

The dashboard provides a quick overview of inventory data including:

Total Products

Total Categories

Total Stock Quantity

Total Inventory Value

Stock Quantity Charts

Category Distribution Charts

Recent Products Table

🛠️ Tech Stack
Technology	Usage
Python	Backend Language
Django	Web Framework
MySQL / SQLite	Database
HTML	Structure
CSS	Styling
Bootstrap	Responsive UI
JavaScript	Frontend Logic
Chart.js	Data Visualization
Django REST Framework	API Development
📂 Project Structure
inventory_project/
│
├── inventory/
│   ├── migrations/
│   ├── templates/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── product_list.html
│   │   ├── add_product.html
│   │   ├── update_product.html
│   │   ├── login.html
│   │   └── register.html
│   │
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── serializers.py
│   └── admin.py
│
├── inventory_project/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── manage.py
└── README.md
⚙️ Installation
1️⃣ Clone the Repository
git clone https://github.com/yourusername/inventory-management-system.git
2️⃣ Navigate to Project Folder
cd inventory-management-system
3️⃣ Create Virtual Environment
python -m venv venv
4️⃣ Activate Virtual Environment

Windows:

venv\Scripts\activate

Mac/Linux:

source venv/bin/activate
5️⃣ Install Requirements
pip install -r requirements.txt
6️⃣ Run Migrations
python manage.py makemigrations
python manage.py migrate
7️⃣ Create Superuser
python manage.py createsuperuser
8️⃣ Run Server
python manage.py runserver

Open in browser:

http://127.0.0.1:8000
📊 API Endpoints
Method	Endpoint	Description
GET	/api/products/	Get all products
POST	/api/add-product/	Add product
PUT	/api/update-product/<id>/	Update product
DELETE	/api/delete-product/<id>/	Delete product
📸 Screenshots

You can add screenshots here:

screenshots/
dashboard.png
product_list.png
add_product.png

Example:

![Dashboard](screenshots/dashboard.png)
🔐 User Roles
Role	Permissions
Admin	Full Access
Staff	Add / Update Products
Employee	View Products Only
📈 Future Improvements

Product Import via CSV

Email Low Stock Alerts

Dark Mode Dashboard

Product Sales Tracking

Activity Logs

Advanced Analytics

Mobile App Integration

👨‍💻 Author

Shubham Powar

Python Full Stack Developer

Skills:

Python

Django

JavaScript

Bootstrap

MySQL

REST APIs
