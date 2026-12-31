# THREAD-X

THREAD-X is a Flask-based sustainable fashion e-commerce web application that combines an online clothing storefront with a circular-economy donation and token reward system, role-based operational dashboards, and an interactive sustainability chatbot.

---

## Overview

THREAD-X enables customers to browse and purchase apparel while participating in sustainable clothing recycling. During checkout, customers can opt in to donate used clothing, which is collected, received by the warehouse, and graded to award sustainability tokens (`user_tokens`) and track real-world environmental savings (water and CO2).

---

## Features

### Storefront & E-Commerce
- **Home & Story Pages**: Landing page (`/`) and brand sustainability story page (`/about`).
- **Shop & Filtering**: Product catalog (`/shop`) with keyword search and minimum/maximum price filters.
- **Product Details**: Dedicated product view (`/product/<product_id>`) displaying pricing, descriptions, and stock availability.
- **Shopping Cart**: Session-based cart management (`/add-to-cart/<product_id>`, `/cart`).
- **Checkout & Donations**: Direct purchase (`/buy-now/<product_id>`) and checkout (`/checkout/<product_id>`) with an optional clothing donation checkbox.
- **Newsletter Subscription**: Email signup endpoint (`/subscribe`) stored in MySQL.

### Sustainability & Circular Economy
- **Token Reward System**: Verified clothing donations are graded by weight and quality, awarding tokens to the customer's `user_tokens` balance.
- **Environmental Impact Tracking**: Automatically calculates water saved (`2,700 L/kg`) and CO2 saved (`3.6 kg/kg`) in `sustainability_stats`.
- **Global Sustainability Dashboard**: Public impact overview (`/sustainability-dashboard`) showing total tokens awarded, total donations, and cumulative environmental savings.

### Interactive Sustainability Chatbot
- **Built-in Assistant (`POST /chat`)**: Frontend widget (`static/js/chatbot.js`) backed by an intent-based JSON API in `app.py` (200-character message limit).
- **Supported Topics**: Product recommendations, reward token explanations, platform overview, and sustainability impact metrics.

### Authentication & Access Control
- **Secure Accounts**: User registration (`/register`), login (`/login`), and logout (`/logout`) using `werkzeug.security` password hashing.
- **Role-Based Access Control (RBAC)**: Enforced via the `role_required` decorator for `customer`, `admin`, `warehouse`, and `delivery` roles.

---

## Role-Based Dashboards

| Role | Route | Capabilities |
| :--- | :--- | :--- |
| **Customer** | `/customer/dashboard` | View reward token balance and personal clothing donation history. |
| **Admin** | `/admin/dashboard` | View total users, orders, delivered revenue, and product counts; add products with image uploads (`/admin/add-product`); create staff accounts. |
| **Warehouse** | `/warehouse/dashboard` | Mark orders as packed (`/warehouse/pack/<order_id>`) and confirm receipt of customer donations (`/warehouse/receive-donation/<donation_id>`). |
| **Delivery** | `/delivery/dashboard` | Mark orders as delivered (`/delivery/delivered/<order_id>`) and grade collected donations to award tokens and update sustainability stats. |

---

## Tech Stack & Dependencies

- **Backend**: Python, Flask (`2.3.3`), Werkzeug (`2.3.7`)
- **Database**: MySQL via `Flask-MySQLdb` (`1.0.1`)
- **Templating**: Jinja2 (`ChoiceLoader` combining `templates/` and `dashboards/`)
- **Frontend**: HTML5, CSS3 (`static/css/`), Vanilla JavaScript (`static/js/script.js`, `static/js/chatbot.js`)

---

## Repository Structure

```text
thread-x/
├── app.py                          # Main Flask application, routes, RBAC, and chatbot API
├── requirements.txt                # Python package dependencies
├── LICENSE                         # MIT License
├── README.md                       # Project documentation
├── dashboards/                     # Role-based operational dashboard templates
│   ├── admin.html
│   ├── delivery.html
│   └── warehouse.html
├── templates/                      # Storefront, auth, and customer/sustainability templates
│   ├── about.html
│   ├── add-product.html
│   ├── base.html
│   ├── cart.html
│   ├── checkout.html
│   ├── create-staff.html
│   ├── customer-dashboard.html
│   ├── home.html
│   ├── login.html
│   ├── product.html
│   ├── register.html
│   ├── shop.html
│   └── sustainability-dashboard.html
└── static/                         # Static assets
    ├── css/                        # Stylesheets
    ├── images/                     # Product images and uploaded media
    └── js/
        ├── chatbot.js              # Sustainability chatbot frontend logic
        └── script.js               # General UI interactivity
```

---

## Setup & Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd thread-x
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the application (`config.py`)**
   Create a `config.py` file in the root directory with a `Config` class containing your Flask and MySQL settings:
   ```python
   class Config:
       SECRET_KEY = "your-secret-key"
       MYSQL_HOST = "localhost"
       MYSQL_USER = "your-mysql-user"
       MYSQL_PASSWORD = "your-mysql-password"
       MYSQL_DB = "thread_x"
   ```

5. **Set up the MySQL database**
   Ensure your MySQL server is running and the target database (`thread_x`) contains the required tables: `users`, `user_tokens`, `products`, `orders`, `donations`, `sustainability_stats`, and `newsletter`.

6. **Run the application**
   ```bash
   python app.py
   ```
   Open your browser and navigate to `http://localhost:5000`.

---

## Troubleshooting

- **`ModuleNotFoundError: No module named 'config'`**: `config.py` is excluded from version control. Create `config.py` in the project root with your `Config` class as shown in the Setup section.
- **`Flask-MySQLdb` / `mysqlclient` build errors**: On Linux, install system MySQL development headers (e.g., `sudo apt-get install python3-dev default-libmysqlclient-dev build-essential pkg-config`) before running `pip install -r requirements.txt`.
- **Product image upload issues**: Verify that `static/images/` exists and has write permissions for the user running `app.py`.

---

## License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.
