# TechStore Online - Project Context

## Project Overview
This is an e-commerce web application for selling electronics. It's being built as part of a Claude Code workshop to demonstrate spec-driven development, debugging, documentation, and PR workflows.

---

## Technology Stack

**Backend**:
- Python 3.8+
- Flask 3.1.0
- SQLAlchemy for database ORM
- SQLite for data storage

**Frontend**:
- HTML5 with Jinja2 templating
- CSS3 (vanilla, no frameworks)
- Vanilla JavaScript (no jQuery, no React)

**Development**:
- VS Code as primary editor
- Git for version control
- Chrome/Firefox for testing

---

## Code Conventions

### Python Code Style
- Follow PEP 8 style guide
- Use 4 spaces for indentation (never tabs)
- Maximum line length: 88 characters (Black formatter standard)
- Use descriptive variable names (no single letters except loop counters)
- Function names: `snake_case`
- Class names: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`

**Example**:
```python
def calculate_cart_total(items, tax_rate=0.08):
    """Calculate the total price including tax and shipping."""
    subtotal = sum(item['price'] * item['quantity'] for item in items)
    tax = subtotal * tax_rate
    shipping = 0 if subtotal > 1000 else 15
    return subtotal + tax + shipping
```

### Flask Conventions
- Use blueprints for route organization if project grows
- Keep routes in `app.py` for this workshop project
- Use `@app.route` decorators with explicit methods
- Return JSON for AJAX endpoints using `jsonify()`
- Use session for cart storage (session-based, not database)

### JavaScript Style
- Use `const` and `let`, never `var`
- Use arrow functions for callbacks
- Use async/await for AJAX calls (fetch API)
- Use template literals for string interpolation
- Function names: `camelCase`

**Example**:
```javascript
async function addToCart(productId, quantity) {
    const response = await fetch('/api/cart/add', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({product_id: productId, quantity: quantity})
    });
    const data = await response.json();
    return data;
}
```

### CSS Organization
- Use BEM-like naming: `.block__element--modifier`
- Group related styles together
- Use CSS Grid for layouts, Flexbox for components
- Mobile-first responsive design
- CSS custom properties (variables) for colors and spacing

**Example**:
```css
:root {
    --primary-color: #2563eb;
    --spacing-md: 16px;
}

.product-card {
    padding: var(--spacing-md);
}

.product-card__title {
    font-size: 1.25rem;
    font-weight: 600;
}
```

### HTML/Template Guidelines
- Semantic HTML5 tags (`<header>`, `<nav>`, `<main>`, `<footer>`)
- Use `base.html` as layout template
- All other templates extend base
- Include CSRF protection for forms (Flask-WTF if needed)
- Use Jinja2 template inheritance properly

---

## File Structure Rules

### Directory Organization
```
techstore-online/
├── app.py                 # Main Flask application - ALL routes here
├── database/
│   ├── init_db.py        # Database schema creation
│   └── seed_data.py      # Sample data population
├── models/               # SQLAlchemy models (optional, can be in app.py)
├── templates/            # All HTML templates
│   └── base.html         # Base layout - ALWAYS extend this
├── static/
│   ├── css/
│   │   └── style.css     # Single stylesheet - no multiple files
│   ├── js/
│   │   ├── cart.js       # Cart-related functionality only
│   │   └── filters.js    # Filter/search functionality only
│   └── images/           # Static images
└── utils/                # Helper functions (optional)
```

### File Naming
- Python files: `snake_case.py`
- HTML templates: `lowercase.html`
- CSS/JS files: `lowercase.css`, `lowercase.js`
- No spaces in filenames

---

## Database Conventions

### Schema Rules
- Always use INTEGER for IDs (auto-increment)
- Use REAL for prices (not INTEGER cents)
- Store JSON as TEXT (use `json.dumps()` and `json.loads()`)
- Include `created_at` timestamp for auditing
- Use foreign keys with proper constraints

### Query Guidelines
- Use SQLAlchemy ORM, not raw SQL (except for complex queries)
- Always close database connections
- Use parameterized queries to prevent SQL injection
- Limit query results when displaying lists (pagination)

**Example**:
```python
products = db.session.query(Product)\
    .filter(Product.category == 'Laptops')\
    .filter(Product.price <= 1500)\
    .order_by(Product.price.desc())\
    .limit(12)\
    .all()
```

---

## API Endpoint Conventions

### Response Format
All JSON responses should follow this structure:
```json
{
    "success": true,
    "data": { ... },
    "message": "Operation completed successfully"
}
```

Or for errors:
```json
{
    "success": false,
    "error": "Error description",
    "message": "User-friendly error message"
}
```

### HTTP Status Codes
- `200` - Success
- `201` - Created (for new resources)
- `400` - Bad Request (validation errors)
- `404` - Not Found
- `500` - Server Error

---

## Shopping Cart Implementation

**Storage**: Use Flask session (not database)

**Session Structure**:
```python
session['cart'] = {
    'product_123': {'quantity': 2, 'price': 999.99},
    'product_456': {'quantity': 1, 'price': 1299.00}
}
```

**Cart Functions** (must be implemented):
- `add_to_cart(product_id, quantity)`
- `update_cart_item(product_id, quantity)`
- `remove_from_cart(product_id)`
- `get_cart_items()` - Returns list with full product details
- `calculate_cart_total()` - Returns subtotal, tax, shipping, total

**Important Rules**:
- Tax rate: 8% (0.08)
- Free shipping if subtotal > $1000, else $15 flat rate
- Tax is calculated BEFORE shipping (not on shipping)
- Always validate product exists before adding to cart
- Check stock quantity before adding

---

## Testing Guidelines

### What to Test Manually
Before committing code, always test:
1. Homepage loads and displays featured products
2. All navigation links work
3. Catalog page shows products with filters working
4. Product detail page displays all information
5. Add to cart works (check cart icon updates)
6. Cart page shows correct items and totals
7. Checkout form validates properly
8. Search returns relevant results
9. Mobile responsive (resize browser window)

### Browser Console
- Should have NO JavaScript errors
- Should have NO 404 errors for missing files
- Network tab should show all AJAX calls succeeding

### Database
- Run `python database/init_db.py` to reset database
- Run `python database/seed_data.py` to reload sample data
- Check database file exists: `database/techstoreonline.db`

---

## Common Pitfalls to Avoid

### ❌ DO NOT
- Use jQuery (use vanilla JS)
- Install Bootstrap or Tailwind (write custom CSS)
- Create multiple CSS files (use one `style.css`)
- Hardcode URLs (use `url_for()` in templates)
- Store sensitive data in session
- Use global variables in JavaScript
- Forget to handle errors in AJAX calls
- Skip input validation on backend

### ✅ DO
- Use `flask.session` for cart storage
- Use `flask.jsonify()` for JSON responses
- Use `url_for('static', filename='...')` for static files
- Handle both GET and POST methods where needed
- Show user-friendly error messages
- Use semantic HTML
- Make site responsive
- Comment complex logic

---

## Error Handling

### Frontend (JavaScript)
```javascript
try {
    const response = await fetch('/api/cart/add', {...});
    if (!response.ok) throw new Error('Failed to add item');
    const data = await response.json();
    showSuccessMessage('Item added to cart');
} catch (error) {
    showErrorMessage('Could not add item. Please try again.');
    console.error(error);
}
```

### Backend (Python)
```python
@app.route('/api/cart/add', methods=['POST'])
def add_to_cart_api():
    try:
        data = request.get_json()
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1)
        
        # Validation
        if not product_id:
            return jsonify({'success': False, 'error': 'Product ID required'}), 400
        
        # Business logic
        add_to_cart(product_id, quantity)
        
        return jsonify({'success': True, 'message': 'Item added to cart'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
```

---

## Git Workflow

### Branch Naming
- Feature branches: `feature/short-description`
- Bug fixes: `fix/bug-description`
- Documentation: `docs/what-changed`

**Examples**:
- `feature/add-wishlist`
- `fix/cart-calculation-bug`
- `docs/update-readme`

### Commit Messages
Use conventional commit format:
```
<type>: <short description>

<optional detailed description>

<optional footer>
```

**Types**:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting)
- `refactor:` - Code refactoring
- `test:` - Adding tests
- `chore:` - Maintenance tasks

**Example**:
```
feat: add product filtering by price range

Implemented client-side price range filtering with checkboxes.
Updated catalog.html and filters.js. Products now filter correctly
when multiple price ranges are selected.
```

### Before Committing
1. Test all changed functionality manually
2. Check browser console for errors
3. Verify no syntax errors: `python app.py` should run without errors
4. Check git status: `git status`
5. Review diff: `git diff`
6. Stage changes: `git add <files>`
7. Commit with clear message
8. Push to feature branch: `git push origin feature/branch-name`

---

## Development Workflow

### Starting Development
```bash
# 1. Activate virtual environment (if using)
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize database
python database/init_db.py
python database/seed_data.py

# 4. Run application
python app.py

# 5. Open browser
# Navigate to http://localhost:5000
```

### Making Changes
1. Create a feature branch: `git checkout -b feature/my-feature`
2. Make your changes
3. Test thoroughly
4. Commit with clear message
5. Push branch
6. Create PR (Pull Request)

### Before Creating PR
- All pages load without errors
- All features work as expected
- No console errors
- Code follows conventions above
- Commit messages are clear
- Branch is up to date with main

---

## Performance Guidelines

### Frontend
- Minimize DOM manipulations
- Use event delegation for dynamic elements
- Debounce search input (wait 300ms after typing stops)
- Lazy load images if many products
- Minify CSS/JS for production (not needed for workshop)

### Backend
- Use database indexes on frequently queried columns
- Limit query results (pagination)
- Cache static data if needed
- Use connection pooling for database

---

## Accessibility Guidelines

- All images have `alt` attributes
- Forms have proper `<label>` tags
- Use semantic HTML
- Ensure sufficient color contrast
- Keyboard navigation works
- Focus states are visible

---

## Resources

### Documentation
- Flask: https://flask.palletsprojects.com/
- SQLAlchemy: https://docs.sqlalchemy.org/
- MDN Web Docs: https://developer.mozilla.org/

### Tools
- VS Code: https://code.visualstudio.com/
- DB Browser for SQLite: https://sqlitebrowser.org/
- Postman (API testing): https://www.postman.com/

---

## Workshop-Specific Notes

**This project is part of Module 4 - Claude Code for Developers**

**Exercise 4.1**: Build from SPEC.md (this is the starting point)
**Exercise 4.2**: Debug intentional bugs in cart logic and pricing
**Exercise 4.3**: Generate documentation (README, docstrings)
**Exercise 4.4**: Create PR with proper description and review

**Remember**: 
- This is a learning project, not production code
- Focus on understanding Claude Code workflows
- Ask questions if anything is unclear
- Security measures are simplified for workshop purposes
- Payment processing is simulated (not real)

---

## Questions or Issues?

If you encounter problems:
1. Check browser console for JavaScript errors
2. Check terminal for Python errors
3. Verify database file exists and has data
4. Check that all dependencies are installed
5. Make sure you're in the right directory
6. Ask Claude Code for help: "Debug this error: [paste error]"
