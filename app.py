import os
import re
import sqlite3
import hashlib
import random
import string
from datetime import datetime
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   flash, jsonify, session, g, abort)
from flask_login import (LoginManager, UserMixin, login_user,
                         logout_user, login_required, current_user)

app = Flask(__name__)
app.secret_key = os.urandom(24).hex()

DB_PATH = os.path.join(os.path.dirname(__file__), 'ecommerce.db')

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.init_app(app)


# ─── User Model ───────────────────────────────────────────────
class User(UserMixin):
    def __init__(self, user_dict):
        self.id = user_dict['id']
        self.username = user_dict['username']
        self.email = user_dict['email']
        self.is_admin = user_dict['is_admin']

    @staticmethod
    def get(user_id):
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        conn.close()
        if user:
            return User(dict(user))
        return None


@login_manager.user_loader
def load_user(user_id):
    return User.get(int(user_id))


# ─── Database Helper ───────────────────────────────────────────
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()


# ─── Admin Required Decorator ──────────────────────────────────
def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function


# ─── Context Processors ───────────────────────────────────────
@app.context_processor
def inject_globals():
    cart_count = 0
    cart = session.get('cart', {})
    for item in cart.values():
        cart_count += item.get('quantity', 0)
    categories = []
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        categories = conn.execute('SELECT * FROM categories ORDER BY name').fetchall()
        conn.close()
    except:
        pass
    return dict(cart_count=cart_count, categories=categories)


# ─── Home Page ─────────────────────────────────────────────────
@app.route('/')
def home():
    conn = get_db()
    featured = conn.execute('''
        SELECT p.*, c.name as category_name, c.slug as category_slug
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.featured = 1
        ORDER BY RANDOM()
        LIMIT 8
    ''').fetchall()
    new_products = conn.execute('''
        SELECT p.*, c.name as category_name, c.slug as category_slug
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        ORDER BY p.created_at DESC
        LIMIT 4
    ''').fetchall()
    best_sellers = conn.execute('''
        SELECT p.*, c.name as category_name, c.slug as category_slug
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        ORDER BY p.review_count DESC
        LIMIT 4
    ''').fetchall()
    conn.close()
    return render_template('home.html', featured=featured, new_products=new_products, best_sellers=best_sellers)


# ─── Product Catalog ──────────────────────────────────────────
@app.route('/products')
def products():
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '', type=str)
    search = request.args.get('search', '', type=str)
    min_price = request.args.get('min_price', 0, type=float)
    max_price = request.args.get('max_price', 99999, type=float)
    sort = request.args.get('sort', 'newest', type=str)
    per_page = 10

    conn = get_db()
    query = '''
        SELECT p.*, c.name as category_name, c.slug as category_slug
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE 1=1
    '''
    params = []

    if category:
        query += ' AND c.slug = ?'
        params.append(category)

    if search:
        query += ' AND (p.name LIKE ? OR p.description LIKE ?)'
        params.append(f'%{search}%')
        params.append(f'%{search}%')

    if min_price > 0:
        query += ' AND p.price >= ?'
        params.append(min_price)

    if max_price < 99999:
        query += ' AND p.price <= ?'
        params.append(max_price)

    # Sort
    if sort == 'price_low':
        query += ' ORDER BY p.price ASC'
    elif sort == 'price_high':
        query += ' ORDER BY p.price DESC'
    elif sort == 'rating':
        query += ' ORDER BY p.rating DESC'
    elif sort == 'popular':
        query += ' ORDER BY p.review_count DESC'
    else:
        query += ' ORDER BY p.created_at DESC'

    # Count total
    count_query = query.replace('SELECT p.*, c.name as category_name, c.slug as category_slug', 'SELECT COUNT(*) as count')
    total = conn.execute(count_query, params).fetchone()['count']

    # Paginate
    offset = (page - 1) * per_page
    query += ' LIMIT ? OFFSET ?'
    params.extend([per_page, offset])

    products_list = conn.execute(query, params).fetchall()
    total_pages = (total + per_page - 1) // per_page

    conn.close()

    return render_template('products.html',
                           products=products_list,
                           page=page,
                           total_pages=total_pages,
                           total=total,
                           category=category,
                           search=search,
                           min_price=min_price,
                           max_price=max_price,
                           sort=sort)


# ─── Product Detail ───────────────────────────────────────────
@app.route('/product/<int:product_id>')
def product_detail(product_id):
    conn = get_db()
    product = conn.execute('''
        SELECT p.*, c.name as category_name, c.slug as category_slug
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.id = ?
    ''', (product_id,)).fetchone()

    if not product:
        conn.close()
        abort(404)

    reviews = conn.execute('''
        SELECT r.*, u.username
        FROM reviews r
        LEFT JOIN users u ON r.user_id = u.id
        WHERE r.product_id = ?
        ORDER BY r.created_at DESC
    ''', (product_id,)).fetchall()

    related = conn.execute('''
        SELECT p.*, c.name as category_name, c.slug as category_slug
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.category_id = ? AND p.id != ?
        ORDER BY RANDOM()
        LIMIT 4
    ''', (product['category_id'], product_id)).fetchall()

    # Check wishlist
    in_wishlist = False
    if current_user.is_authenticated:
        wish = conn.execute(
            'SELECT id FROM wishlist WHERE user_id = ? AND product_id = ?',
            (current_user.id, product_id)
        ).fetchone()
        in_wishlist = wish is not None

    conn.close()
    return render_template('product_detail.html',
                           product=product,
                           reviews=reviews,
                           related=related,
                           in_wishlist=in_wishlist)


# ─── Cart API ──────────────────────────────────────────────────
@app.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    conn = get_db()
    product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()
    conn.close()

    if not product:
        return jsonify({'error': 'Product not found'}), 404

    quantity = request.form.get('quantity', 1, type=int)
    if quantity < 1:
        quantity = 1
    if quantity > product['stock']:
        quantity = product['stock']

    cart = session.get('cart', {})
    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += quantity
        if cart[str(product_id)]['quantity'] > product['stock']:
            cart[str(product_id)]['quantity'] = product['stock']
    else:
        cart[str(product_id)] = {
            'id': product['id'],
            'name': product['name'],
            'price': product['price'],
            'image': product['image'],
            'quantity': quantity
        }

    session['cart'] = cart
    session.modified = True

    total_items = sum(item['quantity'] for item in cart.values())
    return jsonify({'success': True, 'cart_count': total_items, 'message': f'{product["name"]} added to cart!'})


@app.route('/cart/update', methods=['POST'])
@login_required
def update_cart():
    product_id = request.form.get('product_id', type=int)
    quantity = request.form.get('quantity', 1, type=int)

    cart = session.get('cart', {})
    if str(product_id) in cart:
        if quantity <= 0:
            del cart[str(product_id)]
        else:
            cart[str(product_id)]['quantity'] = quantity

    session['cart'] = cart
    session.modified = True

    total_items = sum(item['quantity'] for item in cart.values())
    return jsonify({'success': True, 'cart_count': total_items})


@app.route('/cart/remove/<int:product_id>', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    cart = session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
    session['cart'] = cart
    session.modified = True

    total_items = sum(item['quantity'] for item in cart.values())
    return jsonify({'success': True, 'cart_count': total_items})


@app.route('/cart/clear', methods=['POST'])
@login_required
def clear_cart():
    session['cart'] = {}
    session.modified = True
    return jsonify({'success': True, 'cart_count': 0})


@app.route('/cart')
@login_required
def cart():
    cart = session.get('cart', {})
    subtotal = sum(item['price'] * item['quantity'] for item in cart.values())
    return render_template('cart.html', cart=cart, subtotal=subtotal)


# ─── Checkout ──────────────────────────────────────────────────
@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('products'))

    if request.method == 'POST':
        # Validate form
        errors = []
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        city = request.form.get('city', '').strip()
        state = request.form.get('state', '').strip()
        zip_code = request.form.get('zip_code', '').strip()
        country = request.form.get('country', '').strip()
        delivery_method = request.form.get('delivery_method', 'standard')
        payment_method = request.form.get('payment_method', 'Cash on Delivery')

        if not name:
            errors.append('Name is required.')
        if not email or not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            errors.append('Valid email is required.')
        if not phone:
            errors.append('Phone number is required.')
        if not address:
            errors.append('Address is required.')
        if not city:
            errors.append('City is required.')
        if not state:
            errors.append('State is required.')
        if not zip_code:
            errors.append('ZIP code is required.')
        if not country:
            errors.append('Country is required.')

        if errors:
            for e in errors:
                flash(e, 'error')
            subtotal = sum(item['price'] * item['quantity'] for item in cart.values())
            return render_template('checkout.html', cart=cart, subtotal=subtotal)

        # Calculate totals
        subtotal = sum(item['price'] * item['quantity'] for item in cart.values())
        tax = round(subtotal * 0.10, 2)
        shipping = 9.99 if delivery_method == 'express' else 0.0
        total = round(subtotal + tax + shipping, 2)

        # Generate order number
        order_num = 'ORD-' + datetime.now().strftime('%Y%m%d') + ''.join(random.choices(string.digits, k=4))

        conn = get_db()
        try:
            cursor = conn.execute('''
                INSERT INTO orders (order_number, user_id, guest_email, guest_name, status,
                    subtotal, tax, shipping_cost, total, shipping_address, city, state,
                    zip_code, country, phone, delivery_method, payment_method)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (order_num,
                  current_user.id if current_user.is_authenticated else None,
                  email if not current_user.is_authenticated else None,
                  name if not current_user.is_authenticated else None,
                  'Pending', subtotal, tax, shipping, total,
                  address, city, state, zip_code, country, phone,
                  delivery_method, payment_method))

            order_id = cursor.lastrowid

            for item in cart.values():
                conn.execute('''
                    INSERT INTO order_items (order_id, product_id, product_name, product_price, quantity)
                    VALUES (?, ?, ?, ?, ?)
                ''', (order_id, item['id'], item['name'], item['price'], item['quantity']))

                # Update stock
                conn.execute('UPDATE products SET stock = stock - ? WHERE id = ?',
                             (item['quantity'], item['id']))

            conn.commit()
            conn.close()

            session['cart'] = {}
            session['last_order'] = order_num
            return redirect(url_for('order_confirmation', order_number=order_num))

        except Exception as e:
            conn.rollback()
            conn.close()
            flash('An error occurred while processing your order. Please try again.', 'error')
            subtotal = sum(item['price'] * item['quantity'] for item in cart.values())
            return render_template('checkout.html', cart=cart, subtotal=subtotal)

    subtotal = sum(item['price'] * item['quantity'] for item in cart.values())
    return render_template('checkout.html', cart=cart, subtotal=subtotal)


@app.route('/order/confirmation/<order_number>')
@login_required
def order_confirmation(order_number):
    conn = get_db()
    order = conn.execute('SELECT * FROM orders WHERE order_number = ?', (order_number,)).fetchone()
    items = conn.execute('SELECT * FROM order_items WHERE order_id = ?', (order['id'],)).fetchall() if order else []
    conn.close()

    if not order:
        abort(404)

    return render_template('order_confirmation.html', order=order, items=items)


# ─── Auth Routes ──────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        errors = []
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if not email or not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            errors.append('Valid email is required.')
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != confirm:
            errors.append('Passwords do not match.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('register.html')

        password_hash = hashlib.sha256(password.encode()).hexdigest()

        conn = get_db()
        try:
            conn.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                         (username, email, password_hash))
            conn.commit()
            conn.close()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            conn.close()
            flash('Username or email already exists.', 'error')
            return render_template('register.html')

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Email and password are required.', 'error')
            return render_template('login.html')

        password_hash = hashlib.sha256(password.encode()).hexdigest()

        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE email = ? AND password_hash = ?',
                            (email, password_hash)).fetchone()
        conn.close()

        if user:
            login_user(User(dict(user)))
            flash(f'Welcome back, {user["username"]}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('home'))
        else:
            flash('Invalid email or password.', 'error')
            return render_template('login.html')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))


# ─── User Account ──────────────────────────────────────────────
@app.route('/account')
@login_required
def account():
    conn = get_db()
    orders = conn.execute('''
        SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC
    ''', (current_user.id,)).fetchall()

    wishlist = conn.execute('''
        SELECT p.*, c.name as category_name
        FROM wishlist w
        JOIN products p ON w.product_id = p.id
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE w.user_id = ?
        ORDER BY w.created_at DESC
    ''', (current_user.id,)).fetchall()
    conn.close()

    return render_template('account.html', orders=orders, wishlist=wishlist)


@app.route('/wishlist/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_wishlist(product_id):
    conn = get_db()
    try:
        conn.execute('INSERT OR IGNORE INTO wishlist (user_id, product_id) VALUES (?, ?)',
                     (current_user.id, product_id))
        conn.commit()
        msg = 'Added to wishlist!'
    except:
        msg = 'Already in wishlist.'
    conn.close()
    return jsonify({'success': True, 'message': msg})


@app.route('/wishlist/remove/<int:product_id>', methods=['POST'])
@login_required
def remove_from_wishlist(product_id):
    conn = get_db()
    conn.execute('DELETE FROM wishlist WHERE user_id = ? AND product_id = ?',
                 (current_user.id, product_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@app.route('/review/add/<int:product_id>', methods=['POST'])
@login_required
def add_review(product_id):
    rating = request.form.get('rating', type=int)
    comment = request.form.get('comment', '').strip()

    if not rating or rating < 1 or rating > 5:
        flash('Please provide a valid rating (1-5).', 'error')
        return redirect(url_for('product_detail', product_id=product_id))

    if not comment:
        flash('Please write a review comment.', 'error')
        return redirect(url_for('product_detail', product_id=product_id))

    conn = get_db()
    try:
        conn.execute('INSERT INTO reviews (product_id, user_id, rating, comment) VALUES (?, ?, ?, ?)',
                     (product_id, current_user.id, rating, comment))

        # Update product rating
        avg = conn.execute('SELECT AVG(rating) as avg FROM reviews WHERE product_id = ?', (product_id,)).fetchone()['avg']
        count = conn.execute('SELECT COUNT(*) as cnt FROM reviews WHERE product_id = ?', (product_id,)).fetchone()['cnt']
        conn.execute('UPDATE products SET rating = ?, review_count = ? WHERE id = ?',
                     (round(avg, 1), count, product_id))
        conn.commit()
        flash('Review submitted successfully!', 'success')
    except Exception as e:
        flash('You have already reviewed this product.', 'error')
    conn.close()

    return redirect(url_for('product_detail', product_id=product_id))


# ─── Admin Panel ───────────────────────────────────────────────
@app.route('/admin')
@admin_required
def admin_dashboard():
    conn = get_db()
    stats = {
        'total_products': conn.execute('SELECT COUNT(*) FROM products').fetchone()[0],
        'total_orders': conn.execute('SELECT COUNT(*) FROM orders').fetchone()[0],
        'total_users': conn.execute('SELECT COUNT(*) FROM users').fetchone()[0],
        'revenue': conn.execute('SELECT COALESCE(SUM(total), 0) FROM orders').fetchone()[0],
        'pending_orders': conn.execute("SELECT COUNT(*) FROM orders WHERE status = 'Pending'").fetchone()[0],
        'low_stock': conn.execute('SELECT COUNT(*) FROM products WHERE stock < 10').fetchone()[0],
    }
    recent_orders = conn.execute('''
        SELECT o.*, u.username
        FROM orders o
        LEFT JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC LIMIT 10
    ''').fetchall()
    conn.close()
    return render_template('admin/dashboard.html', stats=stats, recent_orders=recent_orders)


@app.route('/admin/products')
@admin_required
def admin_products():
    page = request.args.get('page', 1, type=int)
    per_page = 15
    conn = get_db()
    total = conn.execute('SELECT COUNT(*) FROM products').fetchone()[0]
    offset = (page - 1) * per_page
    products = conn.execute('''
        SELECT p.*, c.name as category_name
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        ORDER BY p.id DESC LIMIT ? OFFSET ?
    ''', (per_page, offset)).fetchall()
    conn.close()
    total_pages = (total + per_page - 1) // per_page
    return render_template('admin/products.html', products=products, page=page, total_pages=total_pages)


@app.route('/admin/products/add', methods=['GET', 'POST'])
@admin_required
def admin_add_product():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', type=float)
        stock = request.form.get('stock', type=int)
        category_id = request.form.get('category_id', type=int)
        image = request.form.get('image', '📦').strip()
        featured = 1 if request.form.get('featured') else 0

        errors = []
        if not name:
            errors.append('Product name is required.')
        if not price or price <= 0:
            errors.append('Valid price is required.')
        if stock is None or stock < 0:
            errors.append('Valid stock quantity is required.')
        if not category_id:
            errors.append('Category is required.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return redirect(url_for('admin_add_product'))

        conn = get_db()
        conn.execute('''
            INSERT INTO products (name, description, price, stock, category_id, image, featured)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (name, description, price, stock, category_id, image, featured))
        conn.commit()
        conn.close()
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin_products'))

    conn = get_db()
    categories = conn.execute('SELECT * FROM categories ORDER BY name').fetchall()
    conn.close()
    return render_template('admin/product_form.html', categories=categories, product=None)


@app.route('/admin/products/edit/<int:product_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_product(product_id):
    conn = get_db()
    product = conn.execute('SELECT * FROM products WHERE id = ?', (product_id,)).fetchone()

    if not product:
        conn.close()
        abort(404)

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', type=float)
        stock = request.form.get('stock', type=int)
        category_id = request.form.get('category_id', type=int)
        image = request.form.get('image', product['image']).strip()
        featured = 1 if request.form.get('featured') else 0

        errors = []
        if not name:
            errors.append('Product name is required.')
        if not price or price <= 0:
            errors.append('Valid price is required.')
        if stock is None or stock < 0:
            errors.append('Valid stock quantity is required.')
        if not category_id:
            errors.append('Category is required.')

        if errors:
            for e in errors:
                flash(e, 'error')
            categories = conn.execute('SELECT * FROM categories ORDER BY name').fetchall()
            conn.close()
            return render_template('admin/product_form.html', categories=categories, product=product)

        conn.execute('''
            UPDATE products SET name=?, description=?, price=?, stock=?, category_id=?, image=?, featured=?
            WHERE id=?
        ''', (name, description, price, stock, category_id, image, featured, product_id))
        conn.commit()
        conn.close()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin_products'))

    categories = conn.execute('SELECT * FROM categories ORDER BY name').fetchall()
    conn.close()
    return render_template('admin/product_form.html', categories=categories, product=product)


@app.route('/admin/products/delete/<int:product_id>', methods=['POST'])
@admin_required
def admin_delete_product(product_id):
    conn = get_db()
    conn.execute('DELETE FROM products WHERE id = ?', (product_id,))
    conn.commit()
    conn.close()
    flash('Product deleted successfully.', 'success')
    return redirect(url_for('admin_products'))


@app.route('/admin/orders')
@admin_required
def admin_orders():
    status_filter = request.args.get('status', '')
    page = request.args.get('page', 1, type=int)
    per_page = 15

    conn = get_db()
    query = '''
        SELECT o.*, u.username
        FROM orders o
        LEFT JOIN users u ON o.user_id = u.id
        WHERE 1=1
    '''
    params = []

    if status_filter:
        query += ' AND o.status = ?'
        params.append(status_filter)

    total = conn.execute(query.replace('SELECT o.*, u.username', 'SELECT COUNT(*)'), params).fetchone()[0]

    query += ' ORDER BY o.created_at DESC LIMIT ? OFFSET ?'
    params.extend([per_page, (page - 1) * per_page])

    orders = conn.execute(query, params).fetchall()
    conn.close()
    total_pages = (total + per_page - 1) // per_page
    return render_template('admin/orders.html', orders=orders, page=page, total_pages=total_pages, status_filter=status_filter)


@app.route('/admin/orders/<int:order_id>')
@admin_required
def admin_order_detail(order_id):
    conn = get_db()
    order = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    items = conn.execute('SELECT * FROM order_items WHERE order_id = ?', (order_id,)).fetchall()
    conn.close()
    if not order:
        abort(404)
    return render_template('admin/order_detail.html', order=order, items=items)


@app.route('/admin/orders/update-status/<int:order_id>', methods=['POST'])
@admin_required
def admin_update_order_status(order_id):
    status = request.form.get('status', 'Pending')
    conn = get_db()
    conn.execute('UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
                 (status, order_id))
    conn.commit()
    conn.close()
    flash('Order status updated.', 'success')
    return redirect(url_for('admin_order_detail', order_id=order_id))


# ─── Search API (for autocomplete) ───────────────────────────
@app.route('/api/search')
def api_search():
    q = request.args.get('q', '').strip()
    if len(q) < 2:
        return jsonify([])

    conn = get_db()
    results = conn.execute('''
        SELECT id, name, price, image FROM products
        WHERE name LIKE ? LIMIT 8
    ''', (f'%{q}%',)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in results])


# ─── Error Handlers ────────────────────────────────────────────
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(e):
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
