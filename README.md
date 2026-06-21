# Luxora E-commerce

A modern Flask-based e-commerce web application with complete shopping functionality.

## Features

### Frontend Features
- **Product Browsing**: Browse products with category filtering, price range, and search
- **Product Details**: View product information, ratings, and reviews
- **Shopping Cart**: Add/remove/update items, view cart summary
- **Checkout**: Complete order with shipping info and payment method
- **Wishlist**: Save favorite products for later (requires login)
- **User Account**: View orders, manage account

### Admin Features
- **Dashboard**: Overview of sales, orders, and inventory
- **Product Management**: Add, edit, and delete products
- **Order Management**: View orders, update status (Pending → Shipped → Delivered)
- **Access Control**: Admin-only pages with authentication

### Technical Features
- Responsive design with Tailwind CSS
- AJAX-powered cart interactions
- Session-based cart for guests
- SQLite database with Flask-SQLAlchemy
- User authentication with Flask-Login

## Tech Stack

- **Framework**: Flask 2.3+
- **Database**: SQLite
- **Authentication**: Flask-Login
- **Styling**: Tailwind CSS 3
- **Icons**: Lucide Icons

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/luxora_ecommerce.git
   cd luxora_ecommerce
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   - Linux/Mac: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate`

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Initialize database**
   ```bash
   python init_db.py
   ```

6. **Run the application**
   ```bash
   flask run
   ```

   Or with debug mode:
   ```bash
   FLASK_DEBUG=True flask run
   ```

7. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

## Default Credentials

### Admin Account
- Email: `admin@store.com`
- Password: `admin123`

### Demo User Account
- Email: `demo@store.com`
- Password: `demo123`

## Project Structure

```
luxora_ecommerce/
├── app.py                 # Main Flask application
├── init_db.py             # Database initialization script
├── requirements.txt       # Python dependencies
├── ecommerce.db           # SQLite database (generated)
├── static/
│   ├── css/
│   │   └── style.css      # Custom styles
│   ├── js/
│   │   └── main.js        # AJAX handlers and interactions
│   └── img/
│       └── products/      # Product images
└── templates/
    ├── admin/             # Admin templates
    │   ├── dashboard.html
    │   ├── products.html
    │   ├── product_form.html
    │   ├── orders.html
    │   └── order_detail.html
    ├── components/        # Reusable components
    │   ├── product_card.html
    │   └── product_card_dark.html
    ├── base.html          # Base template
    ├── home.html          # Home page
    ├── products.html      # Product listing
    ├── product_detail.html # Product detail page
    ├── cart.html          # Shopping cart
    ├── checkout.html      # Checkout page
    ├── login.html         # Login page
    ├── register.html      # Registration page
    ├── account.html       # User account
    └── order_confirmation.html # Order confirmation
```

## Usage

### Adding Products (Admin)
1. Login as admin (`admin@store.com`)
2. Go to Admin Dashboard → Products
3. Click "Add Product"
4. Fill in product details including:
   - Name, Description, Price, Stock
   - Category selection
   - Image URL (use `/static/img/products/product_X.jpg`)

### Managing Orders (Admin)
1. Go to Admin Dashboard → Orders
2. Click "View" on any order
3. Update status: Pending → Shipped → Delivered

### Browsing Products (User)
1. Browse products on the home page or products page
2. Filter by category using the sidebar
3. Search for products using the search bar
4. Click "Add to Cart" to add items (requires login)

## License

This project is for educational purposes.

## Contributing

Feel free to fork and submit pull requests.
