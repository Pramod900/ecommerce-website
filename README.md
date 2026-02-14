# Django Ecommerce Website project

## 📱 Screenshots
1. **Home page**:   ![Home page](myproject/demo_screenshots/home_page.png)
2. **Profile**:     ![Profile](myproject/demo_screenshots/edit_profile.png)
3. **Admin Panel**: ![Admin Penel](myproject/demo_screenshots/admin_panel.png)
4. **Users**:       ![Users](myproject/demo_screenshots/users.png)
5. **Products**:    ![Products](myproject/demo_screenshots/products.png)
6. **Orders**:      ![Orders](myproject/demo_screenshots/orders.png)

A full-featured ecommerce web application built with Django and Python.

- **Backend**: Python 3.x, Django 4.x
- **Database**:SQLite
- **Frontend**: HTML5, CSS3, JavaScript, Tailwind
- **Payment**: Stripe API
- **Authentication**: Django Auth System
- **Media Storage**: Local

## 📋 Prerequisites

Before running this project, make sure you have:

- Python 3.8+ installed
- pip (Python package manager)
- Git

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Pramod900/ecommerce-website.git
   cd ecommerce-website
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   # after venv activation install django
   pip install django
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` file with your configuration:
   ```
  # Stripe Configuration
    STRIPE_PUBLISHABLE_KEY=your-publishable-key-here
    STRIPE_SECRET_KEY=your-secret-key-here
    STRIPE_WEBHOOK_SECRET=your-webhook-secret-here

    # Django Secret Key
    SECRET_KEY=your-django-secret-key-here

    # Email Settings
    EMAIL_HOST_USER=you@example.com
    EMAIL_HOST_PASSWORD=your-email-password
    DEFAULT_FROM_EMAIL=your-default-from-email@example.com

    # Debug mode (True for development, False for production)
    DEBUG=True

   ```

5. **Database setup**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

   Visit `http://127.0.0.1:8000/` to view the application.

## ⚙️ Configuration


### Payment Configuration
1. Create accounts with payment providers (Stripe)
2. Add API keys to environment variables
3. Configure webhook endpoints for payment confirmations
4. For dummpy payment use cart number: 4242 4242 4242 4242

## 🎯 Usage

### For Customers:
1. **Browse Products**: Visit the homepage to see featured products
2. **Search**: Use the search bar to find specific products
3. **Add to Cart**: Click "Add to Cart" on product pages
4. **Checkout**: Review cart and proceed to payment
5. **Account**: Register/login to track orders and save addresses

### For Admins:
1. **Access Admin Panel**: Visit `/admin/` and login with superuser credentials
2. **Manage Products**: Add, edit, or delete products and categories
3. **Process Orders**: View and update order statuses
4. **User Management**: Manage customer accounts and permissions
