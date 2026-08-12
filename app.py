"""
TechStore Online - E-Commerce Platform
Main Flask Application
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from datetime import datetime
import sqlite3
import json
import os

app = Flask(__name__)
app.secret_key = 'demo-secret-key-change-in-production'

DATABASE = 'database/techstoreonline.db'

# Database helper functions
def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def get_product_by_id(product_id):
    """Get single product by ID"""
    conn = get_db_connection()
    product = conn.execute(
        'SELECT * FROM products WHERE id = ?',
        (product_id,)
    ).fetchone()
    conn.close()
    return product


# Cart helper functions
def get_cart():
    """Get cart from session"""
    if 'cart' not in session:
        session['cart'] = {}
    return session['cart']


def add_to_cart(product_id, quantity=1):
    """Add item to cart"""
    cart = get_cart()
    product_id = str(product_id)

    if product_id in cart:
        cart[product_id]['quantity'] += quantity
    else:
        product = get_product_by_id(product_id)
        if product:
            cart[product_id] = {
                'quantity': quantity,
                'price': product['price']
            }

    session['cart'] = cart
    session.modified = True


def update_cart_item(product_id, quantity):
    """Update cart item quantity"""
    cart = get_cart()
    product_id = str(product_id)

    if quantity <= 0:
        remove_from_cart(product_id)
    elif product_id in cart:
        cart[product_id]['quantity'] = quantity
        session['cart'] = cart
        session.modified = True


def remove_from_cart(product_id):
    """Remove item from cart"""
    cart = get_cart()
    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]
        session['cart'] = cart
        session.modified = True


def get_cart_items():
    """Get cart items with full product details"""
    cart = get_cart()
    items = []

    conn = get_db_connection()
    for product_id, cart_data in cart.items():
        product = conn.execute(
            'SELECT * FROM products WHERE id = ?',
            (product_id,)
        ).fetchone()

        if product:
            items.append({
                'id': product['id'],
                'name': product['name'],
                'brand': product['brand'],
                'price': product['price'],
                'image_url': product['image_url'],
                'quantity': cart_data['quantity'],
                'subtotal': product['price'] * cart_data['quantity']
            })

    conn.close()
    return items


def calculate_cart_total():
    """Calculate cart totals"""
    items = get_cart_items()
    subtotal = sum(item['subtotal'] for item in items)
    shipping = 0 if subtotal > 1000 else 15  # Free shipping over $1000
    tax = subtotal * 0.08  # 8% tax, calculated before shipping
    total = subtotal + tax + shipping

    return {
        'subtotal': round(subtotal, 2),
        'tax': round(tax, 2),
        'shipping': round(shipping, 2),
        'total': round(total, 2),
        'item_count': sum(item['quantity'] for item in items)
    }


# Routes
@app.route('/')
@app.route('/home')
def index():
    """Homepage"""
    conn = get_db_connection()

    # Get featured products (highest rated)
    featured_products = conn.execute(
        'SELECT * FROM products ORDER BY rating DESC LIMIT 3'
    ).fetchall()

    # Get category counts
    categories = ['Laptops', 'Smartphones', 'Headphones', 'Smartwatches', 'Cameras']
    category_data = []
    for category in categories:
        count = conn.execute(
            'SELECT COUNT(*) as count FROM products WHERE category = ?',
            (category,)
        ).fetchone()['count']
        category_data.append({'name': category, 'count': count})

    conn.close()

    cart_summary = calculate_cart_total()

    return render_template(
        'index.html',
        featured_products=featured_products,
        categories=category_data,
        cart_count=cart_summary['item_count']
    )


@app.route('/catalog')
def catalog():
    """Product catalog page"""
    conn = get_db_connection()

    # Get filter parameters
    category = request.args.get('category', '')
    brand = request.args.get('brand', '')
    price_max = request.args.get('price_max', type=float)
    rating_min = request.args.get('rating_min', type=float)
    sort_by = request.args.get('sort_by', 'name')
    page = request.args.get('page', 1, type=int)
    per_page = 12

    # Build query
    query = 'SELECT * FROM products WHERE 1=1'
    params = []

    if category:
        query += ' AND category = ?'
        params.append(category)

    if brand:
        query += ' AND brand = ?'
        params.append(brand)

    if price_max:
        query += ' AND price <= ?'
        params.append(price_max)

    if rating_min:
        query += ' AND rating >= ?'
        params.append(rating_min)

    # Sorting
    sort_map = {
        'price_asc': 'price ASC',
        'price_desc': 'price DESC',
        'rating_desc': 'rating DESC',
        'name': 'name ASC'
    }
    query += f' ORDER BY {sort_map.get(sort_by, "name ASC")}'

    # Execute query
    products = conn.execute(query, params).fetchall()

    # Pagination
    total_products = len(products)
    start = (page - 1) * per_page
    end = start + per_page
    products_page = products[start:end]

    # Get all brands for filter
    all_brands = conn.execute(
        'SELECT DISTINCT brand FROM products ORDER BY brand'
    ).fetchall()

    conn.close()

    cart_summary = calculate_cart_total()

    return render_template(
        'catalog.html',
        products=products_page,
        brands=[b['brand'] for b in all_brands],
        total_products=total_products,
        page=page,
        per_page=per_page,
        cart_count=cart_summary['item_count'],
        filters={
            'category': category,
            'brand': brand,
            'price_max': price_max,
            'rating_min': rating_min,
            'sort_by': sort_by
        }
    )


@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Product detail page"""
    conn = get_db_connection()

    product = conn.execute(
        'SELECT * FROM products WHERE id = ?',
        (product_id,)
    ).fetchone()

    if not product:
        return "Product not found", 404

    # Parse specifications
    specs = {}
    if product['specifications']:
        try:
            specs = json.loads(product['specifications'])
        except:
            specs = {}

    # Get reviews
    reviews = conn.execute(
        'SELECT * FROM reviews WHERE product_id = ? ORDER BY created_at DESC',
        (product_id,)
    ).fetchall()

    # Get related products (same category)
    related_products = conn.execute(
        'SELECT * FROM products WHERE category = ? AND id != ? LIMIT 4',
        (product['category'], product_id)
    ).fetchall()

    conn.close()

    cart_summary = calculate_cart_total()

    return render_template(
        'product.html',
        product=product,
        specifications=specs,
        reviews=reviews,
        related_products=related_products,
        cart_count=cart_summary['item_count']
    )


@app.route('/cart')
def cart():
    """Shopping cart page"""
    items = get_cart_items()
    totals = calculate_cart_total()

    return render_template(
        'cart.html',
        items=items,
        totals=totals,
        cart_count=totals['item_count']
    )


@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """Checkout page"""
    if request.method == 'POST':
        # Process checkout
        data = request.form

        # Validate required fields
        required_fields = ['name', 'email', 'address', 'city', 'zip']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400

        # Get cart data
        items = get_cart_items()
        totals = calculate_cart_total()

        if not items:
            return jsonify({
                'success': False,
                'error': 'Cart is empty'
            }), 400

        # Create order
        conn = get_db_connection()

        shipping_address = f"{data['address']}, {data['city']}, {data.get('state', '')}, {data['zip']}"

        cursor = conn.execute(
            '''INSERT INTO orders (customer_name, customer_email, shipping_address,
               items, subtotal, tax, shipping, total, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                data['name'],
                data['email'],
                shipping_address,
                json.dumps([{'id': item['id'], 'quantity': item['quantity']} for item in items]),
                totals['subtotal'],
                totals['tax'],
                totals['shipping'],
                totals['total'],
                'pending',
                datetime.now()
            )
        )

        order_id = cursor.lastrowid
        conn.commit()
        conn.close()

        # Clear cart
        session['cart'] = {}
        session.modified = True

        return redirect(url_for('order_confirmation', order_id=order_id))

    # GET request
    items = get_cart_items()
    totals = calculate_cart_total()

    if not items:
        return redirect(url_for('cart'))

    return render_template(
        'checkout.html',
        items=items,
        totals=totals,
        cart_count=totals['item_count']
    )


@app.route('/order-confirmation/<int:order_id>')
def order_confirmation(order_id):
    """Order confirmation page"""
    conn = get_db_connection()
    order = conn.execute(
        'SELECT * FROM orders WHERE id = ?',
        (order_id,)
    ).fetchone()
    conn.close()

    if not order:
        return "Order not found", 404

    return render_template(
        'order_confirmation.html',
        order=order,
        cart_count=0
    )


@app.route('/faq')
def faq():
    """FAQ / Help page"""
    cart_summary = calculate_cart_total()

    return render_template(
        'faq.html',
        cart_count=cart_summary['item_count']
    )


@app.route('/account')
def account():
    """Account/Order history page"""
    conn = get_db_connection()

    # Get all orders (in a real app, filter by user)
    orders = conn.execute(
        'SELECT * FROM orders ORDER BY created_at DESC LIMIT 20'
    ).fetchall()

    conn.close()

    cart_summary = calculate_cart_total()

    return render_template(
        'account.html',
        orders=orders,
        cart_count=cart_summary['item_count']
    )


@app.route('/search')
def search():
    """Search results page"""
    query = request.args.get('q', '').strip()

    if not query:
        return redirect(url_for('catalog'))

    conn = get_db_connection()

    # Search in name, brand, description, category
    search_query = f'%{query}%'
    products = conn.execute(
        '''SELECT * FROM products
           WHERE name LIKE ? OR brand LIKE ? OR description LIKE ? OR category LIKE ?
           ORDER BY rating DESC''',
        (search_query, search_query, search_query, search_query)
    ).fetchall()

    conn.close()

    cart_summary = calculate_cart_total()

    return render_template(
        'search.html',
        products=products,
        query=query,
        result_count=len(products),
        cart_count=cart_summary['item_count']
    )


# API Routes
@app.route('/api/cart/add', methods=['POST'])
def api_add_to_cart():
    """API: Add item to cart"""
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)

    if not product_id:
        return jsonify({
            'success': False,
            'error': 'Product ID required'
        }), 400

    # Verify product exists
    product = get_product_by_id(product_id)
    if not product:
        return jsonify({
            'success': False,
            'error': 'Product not found'
        }), 404

    add_to_cart(product_id, quantity)
    cart_summary = calculate_cart_total()

    return jsonify({
        'success': True,
        'message': 'Item added to cart',
        'cart_count': cart_summary['item_count']
    })


@app.route('/api/cart/update', methods=['POST'])
def api_update_cart():
    """API: Update cart item quantity"""
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = data.get('quantity', 1)

    if not product_id:
        return jsonify({
            'success': False,
            'error': 'Product ID required'
        }), 400

    update_cart_item(product_id, quantity)
    cart_summary = calculate_cart_total()

    return jsonify({
        'success': True,
        'message': 'Cart updated',
        'cart_count': cart_summary['item_count'],
        'totals': cart_summary
    })


@app.route('/api/cart/remove', methods=['POST'])
def api_remove_from_cart():
    """API: Remove item from cart"""
    data = request.get_json()
    product_id = data.get('product_id')

    if not product_id:
        return jsonify({
            'success': False,
            'error': 'Product ID required'
        }), 400

    remove_from_cart(product_id)
    cart_summary = calculate_cart_total()

    return jsonify({
        'success': True,
        'message': 'Item removed from cart',
        'cart_count': cart_summary['item_count'],
        'totals': cart_summary
    })


@app.route('/api/cart/summary')
def api_cart_summary():
    """API: Get cart summary"""
    cart_summary = calculate_cart_total()
    return jsonify(cart_summary)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
