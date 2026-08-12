# TechStore Online - E-Commerce Platform Specification

## Project Overview
Build a **clean, minimal e-commerce demonstration platform** with a professional, spacious design. This is a sample online store for training and learning purposes, showcasing a complete multi-page shopping experience with a modern, business-like aesthetic.

**Design Reference**: Clean white/gray minimal e-commerce design  
**Design Style**: Professional, spacious, functional, no flashy elements  
**Target Look**: Business e-commerce platform (not consumer/trendy)

---

## Technical Requirements

### Technology Stack
- **Backend**: Flask 3.1.0+ (Python 3.8+)
- **Database**: SQLite with proper schema
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Styling**: Custom CSS - Clean minimal design (NO frameworks, NO gradients, NO animations)
- **Data Format**: JSON for AJAX responses

### Dependencies
```
Flask>=3.1.0
SQLAlchemy==2.0.23
python-dotenv==1.0.0
```

---

## Design System

### Color Palette - CLEAN MINIMAL

**Primary Colors**:
```css
--primary-color: #333333        /* Dark gray for main text */
--secondary-color: #666666      /* Medium gray for secondary text */
--accent-color: #007bff         /* Blue for links and CTAs */
--accent-hover: #0056b3         /* Darker blue on hover */
```

**Background Colors**:
```css
--bg-body: #f8f9fa             /* Light gray page background */
--bg-white: #ffffff            /* Pure white for cards */
--bg-light: #f5f5f5            /* Light gray for containers */
--bg-hero: #e8f4f8             /* Light blue/green hero banner */
```

**Text Colors**:
```css
--text-dark: #222222           /* Primary headings */
--text-medium: #666666         /* Body text */
--text-light: #999999          /* Secondary/meta text */
--text-muted: #aaaaaa          /* Very light text */
```

**Borders**:
```css
--border-color: #e0e0e0        /* Standard borders */
--border-light: #f0f0f0        /* Very light borders */
```

**Special Colors**:
```css
--red-badge: #ff4444           /* Sale badges */
--red-countdown: #ff4444       /* Countdown timer */
--green-success: #0f5132       /* Success states */
--yellow-warning: #856404      /* Warning states */
```

### Typography

**Font Stack**:
```css
font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
```

**Font Sizes**:
- Base: 14px
- Hero Title: 42px, bold, uppercase
- Section Titles: 24px - 28px, bold
- Product Titles: 14px - 16px, semibold
- Prices: 16px - 18px, bold
- Small Text: 12px - 13px

**Font Weights**:
- Regular: 400
- Medium: 500
- Semibold: 600
- Bold: 700

### Spacing System

```css
--spacing-xs: 8px
--spacing-sm: 12px
--spacing-md: 16px
--spacing-lg: 24px
--spacing-xl: 32px
```

**Section Spacing**: 20-30px vertical padding  
**Card Padding**: 20-25px all sides  
**Grid Gaps**: 15-20px (clean, not too wide)

### Shadows - MINIMAL ONLY

```css
--shadow-sm: 0 1px 3px rgba(0,0,0,0.05);      /* Cards at rest */
--shadow-md: 0 2px 8px rgba(0,0,0,0.08);      /* Hover states */
--shadow-hover: 0 4px 12px rgba(0,0,0,0.1);   /* Elevated hover */
```

**Important**: NO multi-layer shadows, NO dramatic shadows, keep it subtle

### Border Radius

```css
--radius-sm: 4px               /* Buttons, inputs */
--radius-md: 8px               /* Cards */
--radius-lg: 12px              /* Large sections */
--radius-full: 30px            /* Pills (search bar, badges) */
```

### Buttons

**Primary Button**:
```css
background: #007bff;
color: white;
padding: 10px 20px;
border-radius: 4px;
font-size: 13px;
font-weight: 600;
```

**Secondary Button**:
```css
background: white;
color: #007bff;
border: 1px solid #007bff;
padding: 10px 20px;
border-radius: 4px;
```

**Button Sizes**:
- Small: 8px 16px padding, 12px font
- Normal: 10px 20px padding, 13px font
- Large: 14px 32px padding, 15px font

---

## Product Images - Category Specific

Images are served locally from `static/images/`, not from an external placeholder service — this removes any dependency on a third-party host staying online:

```python
CATEGORY_IMAGES = {
    'Laptops': '/static/images/laptop.png',
    'Smartphones': '/static/images/smartphone.png',
    'Headphones': '/static/images/headphone.png',
    'Smartwatches': '/static/images/smartwatch.png',
    'Cameras': '/static/images/camera.png'
}
```

**All products in a category use the SAME image** (category-specific, not unique per product)

---

## Fictitious Brand Names - YouTube Safe

**Use ONLY these fictitious brands** (NO real company names):

**Laptops**: TechNova, Cadence, Horizon, Quantum, Vector  
**Smartphones**: TechNova, Stellar, Cirrus, Apex, Halcyon  
**Headphones**: SonicWave, AudioMax, TechNova, PureSound, BassBoost  
**Smartwatches**: TechNova, Stellar, FitPro, VitalTrack  
**Cameras**: OptiLens, LensCraft, SonicWave, CrystalView, ImpactCam

**Product Name Examples** (fully invented — brand AND model name, not just the brand):
- NovaPhone 15 Pro Max (invented model name, not a real phone line)
- TechNova Studio 16 (invented model name, not "MacBook Pro")
- Stellar Prime 24 Ultra (invented model name, not "Galaxy S24 Ultra")
- NovaWatch Gen 9 (invented model name, not "Apple Watch Series 9")

Model names must be fully invented, not a real competitor's model name with
the brand swapped out — e.g. "Stellar Prime 24 Ultra" is correct, "Stellar
Galaxy S24 Ultra" is not. Also avoid real chip/technology marketing terms
(e.g. no "Snapdragon", "Dynamic Island", "Liquid Retina", "HyperSmooth") —
invent fictional equivalents instead (e.g. "OctaCore Prime 3", "UltraVivid
Display").

---

## Database Schema

### Products Table
```sql
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    brand TEXT NOT NULL,                    -- Use fictitious brands only
    category TEXT NOT NULL,                 -- Laptops|Smartphones|Headphones|Smartwatches|Cameras
    price REAL NOT NULL,
    original_price REAL,                    -- For showing discounts
    description TEXT,
    specifications TEXT,                     -- JSON string
    image_url TEXT,                         -- Use category-specific images
    stock_quantity INTEGER DEFAULT 0,
    rating REAL DEFAULT 0.0,
    review_count INTEGER DEFAULT 0,
    created_at DATETIME
);
```

### Reviews Table
```sql
CREATE TABLE reviews (
    id INTEGER PRIMARY KEY,
    product_id INTEGER,
    reviewer_name TEXT NOT NULL,
    rating INTEGER NOT NULL,                -- 1-5 stars
    title TEXT,
    comment TEXT,
    helpful_count INTEGER DEFAULT 0,
    created_at DATETIME,
    FOREIGN KEY (product_id) REFERENCES products(id)
);
```

### Orders Table
```sql
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    customer_email TEXT NOT NULL,
    shipping_address TEXT NOT NULL,
    items TEXT,                             -- JSON string
    subtotal REAL NOT NULL,
    tax REAL NOT NULL,                      -- 8%
    shipping REAL NOT NULL,                 -- $15 or FREE if subtotal > $1000
    total REAL NOT NULL,
    status TEXT DEFAULT 'pending',          -- pending|processing|shipped|delivered
    created_at DATETIME
);
```

---

## Page Requirements

### 1. Homepage (`/` or `/home`)

**Layout**: 3-COLUMN LAYOUT (Desktop)

```
┌─────────────────────────────────────────────────────────────┐
│                      HEADER (White)                         │
├──────────┬────────────────────────────────┬─────────────────┤
│          │                                │                 │
│  Left    │      Main Content              │  Right Sidebar  │
│ Sidebar  │                                │                 │
│ (250px)  │      (Flexible)                │    (280px)      │
│          │                                │                 │
└──────────┴────────────────────────────────┴─────────────────┘
```

**Left Sidebar** (250px, sticky):
- Background: white
- Box shadow: subtle
- Border radius: 8px
- **Categories list**:
  - Laptops
  - Smartphones
  - Headphones
  - Smartwatches
  - Cameras
- Each item: padding 14px 20px, border-bottom
- Right arrow (›) indicator
- Hover: light gray background

**Main Content Area**:

1. **Hero Banner**:
   - Background: `#e8f4f8` (light blue/green)
   - Border radius: 12px
   - Padding: 60px
   - Min-height: 400px
   - Display: flex, align-items center
   
   Content:
   - Label: "Biggest Offer Revealed" (14px, medium gray)
   - Title: "MORE DEALS INSIDE UP TO 50% OFF" (42px, bold, uppercase, dark gray)
   - Link: "Shop Now →" (14px, blue, semibold)
   - Product image on right (absolute position, 400px max-width)

2. **Promo Cards** (3 cards, grid layout):
   ```
   Grid: 3 columns, gap 15px
   Card styling:
   - Background: white (with colored tints)
   - Padding: 30px 25px
   - Border radius: 8px
   - Box shadow: subtle
   - Text: centered
   ```
   
   **Card 1** (Laptops):
   - Background tint: `#fce4ec` (pink)
   - Label: "UP TO 30% OFF"
   - Title: "Premium"
   - Subtitle: "Laptops"
   - Image: 120px height
   
   **Card 2** (Smartwatches):
   - Background tint: `#f5f5f5` (gray)
   - Label: "EXPLORE"
   - Title: "Iconic"
   - Subtitle: "Smartwatches"
   
   **Card 3** (Cameras):
   - Background tint: `#e8f5e9` (green)
   - Label: "DON'T MISS THE"
   - Title: "Year End Sell"
   - Subtitle: "7 days left"

3. **Deals of the Day Section**:
   - Section header with title + countdown timer + "View All" link
   - Countdown: "20 : 45 : 12 Left" in red (#ff4444)
   - Product grid below (4-5 products)

**Right Sidebar** (280px, sticky):

1. **Recently Viewed Widget**:
   - White card
   - Title: "Recently Viewed"
   - Product image (150px max)
   - Link: "See your browsing history"

2. **Suggestions for You Widget**:
   - White card
   - Title: "Suggestions for You"
   - Product image
   - Product name + price
   - Link: "Watch more"

**Header/Navigation**:
- Background: white
- Border-bottom: 1px solid #e0e0e0
- Sticky position
- Layout: Logo | Search Bar | Links | Cart
- Search: pill-shaped (border-radius 30px), light gray background
- Logo: 20px, bold
- Links: 14px, medium weight

---

### 2. Catalog Page (`/catalog`)

**Layout**: 2-COLUMN (sidebar + main)

**Sidebar** (250px, sticky):
- White background
- Filter sections with borders between
- Checkboxes for filters
- Categories, Brands, Price ranges, Ratings

**Main Content**:
- Header bar: results count + sort dropdown
- Product grid: auto-fill, minmax(220px, 1fr), gap 20px
- Pagination at bottom

**Product Card Design** (CRITICAL - EXACT SPECIFICATIONS):
```css
.product-card {
    background: #ffffff;                    /* Pure white */
    border-radius: 8px;
    padding: 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05); /* Subtle */
    text-align: center;
    border: 1px solid transparent;
    transition: all 0.3s;
}

.product-card:hover {
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    transform: translateY(-3px);
    border-color: #e0e0e0;
}

.product-card__image-wrapper {
    width: 100%;
    height: 180px;
    background: #f5f5f5;                    /* Light gray */
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 15px;
}

.product-card__image {
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;                     /* NOT cover */
}

.product-card__badge {
    position: absolute;
    top: 10px;
    right: 10px;
    background: #ff4444;
    color: white;
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
}

.product-card__brand {
    font-size: 12px;
    color: #999999;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 5px;
}

.product-card__title {
    font-size: 14px;
    font-weight: 600;
    color: #222222;
    min-height: 40px;                        /* 2 lines */
    margin-bottom: 10px;
}

.product-card__price--current {
    font-size: 18px;
    font-weight: 700;
    color: #222222;                          /* NO gradients */
}
```

---

### 3. Product Detail Page (`/product/<id>`)

**Layout**: 2-COLUMN (image + info)

**Container**:
- White background
- Border radius: 12px
- Padding: 40px
- Box shadow: subtle
- Grid: 1fr 1fr, gap 40px

**Left Column - Image**:
- Width: 100%
- Height: 500px
- Background: #f5f5f5
- Border radius: 8px
- Display: flex, center aligned
- Image: object-fit contain

**Right Column - Info**:
- Brand: 13px, gray, uppercase
- Title: 32px, bold
- Rating + reviews
- Price: 36px, bold, dark gray (NO gradient)
- Original price: 20px, strikethrough, gray
- Discount badge: red pill, white text
- Stock status badge (green/yellow/red)
- Description: 14px, gray, line-height 1.7
- Quantity selector + Add to Cart button
- "Add to Wishlist" button (secondary)

**Below**: Specifications table, Reviews section, Related products

---

### 4. Shopping Cart Page (`/cart`)

**Layout**: 2-COLUMN (items + summary)

**Cart Items** (left):
- Each item: white card, 5-column grid
- Columns: Image | Details | Quantity | Subtotal | Remove
- Image: 120px, gray background
- Quantity: border, - + buttons

**Order Summary** (right, 380px, sticky):
- White card
- Shadow: medium
- Subtotal, Tax, Shipping rows
- "Add $X for free shipping" notice (yellow)
- Total: 18px, bold, blue
- "Proceed to Checkout" button (primary, large)
- "Continue Shopping" button (secondary)

**Empty State**:
- White card, centered
- Icon in gray circle
- "Your Cart is Empty" heading
- Description text
- "Start Shopping" button

---

### 5. Checkout Page (`/checkout`)

**Layout**: 2-COLUMN (form + summary)

**Form** (left):
- White card
- Border radius: 8px
- Padding: 25px
- Fields: Name, Email, Address, City, State, Zip
- Each input:
  - Border: 1px solid #e0e0e0
  - Border-radius: 4px
  - Padding: 10px 15px
  - Font-size: 14px

**Order Summary** (right, 380px, sticky):
- Same as cart page
- "Place Order" button at bottom

---

### 6. Account Page (`/account`)

**Order Cards**:
- White background
- Border radius: 8px
- Padding: 25px
- Box shadow: subtle
- Border: 1px solid #f0f0f0

**Order Header**:
- Order # + Date (left)
- Status badge (right) - color-coded pills
- Border-bottom: 1px

**Order Body**:
- 2-column grid for info
- Customer, Email, Total, Payment Status
- "View Details" button (secondary, small)

**Expandable Details**:
- Shipping address + Order summary
- 2-column grid layout

**Empty State**:
- White card
- Icon in gray circle (100px)
- "No Orders Yet" heading
- Description
- "Start Shopping" button

---

## Component Specifications

### Navigation Bar

**Structure**:
```html
<header class="header">
  <nav class="nav container">
    <a href="/" class="nav__logo">TechStore Online</a>
    <form class="nav__search">
      <input type="text" placeholder="Search products..." />
    </form>
    <ul class="nav__list">
      <li><a href="/home">Home</a></li>
      <li><a href="/catalog">Catalog</a></li>
      <li><a href="/cart">Cart</a></li>
      <li><a href="/account">Account</a></li>
    </ul>
    <a href="/cart" class="nav__cart-link">
      Cart <span class="nav__cart-badge">3</span>
    </a>
  </nav>
</header>
```

**Styling**:
- Background: white
- Border-bottom: 1px solid #e0e0e0
- Position: sticky, top 0
- Padding: 15px 0
- Display: flex, space-between
- Gap: 30px

### Product Card (Detailed Specs)

**CRITICAL**: This is the most important component - must be exactly as specified

**CRITICAL — every product card MUST link to its product detail page.** The image, title, and price must be wrapped in an `<a href="/product/{id}">` linking to that product's detail page — this is the only way a user can navigate from a card to the full product page, so it cannot be omitted. Do not rely on the "Add to Cart" button alone; that only adds the item, it does not navigate anywhere.

**HTML Structure**:
```html
<div class="product-card">
  <a href="/product/{id}" class="product-card__link">
    <div class="product-card__image-wrapper">
      <img src="[category-image-url]" alt="Product" class="product-card__image">
      <span class="product-card__badge">Sale</span>
    </div>
    <p class="product-card__brand">TECHNOVA</p>
    <h3 class="product-card__title">Product Name Here</h3>
    <div class="product-card__rating">
      <div class="stars">★★★★☆</div>
      <span class="product-card__reviews">(24)</span>
    </div>
    <div class="product-card__price">
      <span class="product-card__price--current">$999.99</span>
      <span class="product-card__price--original">$1299.99</span>
    </div>
  </a>
  <button class="btn btn--primary btn--small btn--block">Add to Cart</button>
</div>
```

Note: the "Add to Cart" button sits **outside** the `<a>` tag — an interactive button nested inside a link is invalid HTML and causes unpredictable click behavior. Style `.product-card__link` as `display: block; text-decoration: none; color: inherit;` so it doesn't visually look like a link.

**Dimensions**:
- Card width: Auto (grid controlled)
- Card padding: 20px all sides
- Image container: 180px height, 100% width
- Image: max-width 100%, max-height 100%, object-fit contain
- Title min-height: 40px (for 2 lines)

**Colors**:
- Card background: #ffffff (pure white)
- Image background: #f5f5f5 (light gray)
- Border: 1px solid transparent (hover: #e0e0e0)
- Brand text: #999999
- Title: #222222
- Price: #222222 (NO gradients)
- Stars filled: #ffa500 (orange)
- Stars empty: #dddddd

**Hover State**:
- Transform: translateY(-3px)
- Box-shadow: 0 4px 12px rgba(0,0,0,0.1)
- Border-color: #e0e0e0
- Transition: all 0.3s ease

### Footer

**Structure**:
- Background: white
- Border-top: 1px solid #e0e0e0
- Padding: 40px 0 20px
- 4-column grid for links

**Disclaimer** (CRITICAL - YouTube Safety):
```html
<div class="footer__disclaimer">
  <strong>⚠️ DEMO SITE NOTICE:</strong> This is a fictitious e-commerce 
  website created for training and educational purposes only. All product 
  names, brands, prices, and content are completely fictitious and used 
  solely for demonstration. No actual products are sold here. Not affiliated 
  with any real companies or brands.
</div>
```

**Disclaimer Styling**:
```css
background: #fff3cd;
border: 1px solid #ffc107;
border-radius: 8px;
padding: 15px;
font-size: 13px;
color: #856404;
margin-top: 20px;
```

---

## Shopping Cart Implementation

**Storage**: Flask session (NOT database)

**Session Structure**:
```python
session['cart'] = {
    'product_123': {'quantity': 2, 'price': 999.99},
    'product_456': {'quantity': 1, 'price': 1299.00}
}
```

**Tax & Shipping Rules**:
- Tax rate: 8% (0.08) on subtotal only
- Shipping: $15 flat rate
- **Free shipping** if subtotal > $1000
- Tax calculated BEFORE shipping

**Cart Functions**:
```python
add_to_cart(product_id, quantity)
update_cart_quantity(product_id, quantity)
remove_from_cart(product_id)
get_cart_items()           # Returns list with full product details
calculate_cart_total()     # Returns subtotal, tax, shipping, total
```

---

## Responsive Design

### Breakpoints

**Desktop** (1024px+):
- 3-column homepage layout
- Sidebars visible
- Product grid: 4-5 columns

**Tablet** (768px - 1023px):
- Single column (hide sidebars)
- Product grid: 3-4 columns
- Stack navigation

**Mobile** (< 768px):
- Single column everything
- Product grid: 2 columns
- Full-width search bar

### Mobile Adjustments

```css
@media (max-width: 1024px) {
    .main-layout { grid-template-columns: 1fr; }
    .sidebar, .right-sidebar { display: none; }
}

@media (max-width: 768px) {
    .products-grid { grid-template-columns: repeat(2, 1fr); }
    .hero-banner { padding: 30px; min-height: 300px; }
    .hero-banner__title { font-size: 28px; }
}
```

---

## JavaScript Requirements

### Cart Operations (cart.js)

```javascript
async function addToCart(productId, quantity = 1) {
    const response = await fetch('/api/cart/add', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({product_id: productId, quantity: quantity})
    });
    const data = await response.json();
    
    if (data.success) {
        updateCartBadge(data.cart_count);
        showToast('Item added to cart!');
    }
}

async function updateCartQuantity(productId, quantity) {
    // Update cart quantity
}

async function removeFromCart(productId) {
    // Remove item from cart
}

function updateCartBadge(count) {
    // Update badge number in nav
}

function showToast(message) {
    // Show notification
}
```

### Filter Operations (filters.js)

```javascript
function applyFilters() {
    // Collect checked filters
    // Update URL parameters
    // Reload page or fetch filtered results
}

function applySort(sortValue) {
    // Update URL with sort parameter
    // Reload page
}

function clearFilters() {
    // Uncheck all checkboxes
    // Clear URL parameters
    // Reload page
}
```

---

## API Endpoints

### Cart API

**POST** `/api/cart/add`
```json
Request: {"product_id": 123, "quantity": 2}
Response: {"success": true, "cart_count": 5, "message": "Item added"}
```

**POST** `/api/cart/update`
```json
Request: {"product_id": 123, "quantity": 3}
Response: {"success": true, "cart_count": 6, "subtotal": 2999.97}
```

**POST** `/api/cart/remove`
```json
Request: {"product_id": 123}
Response: {"success": true, "cart_count": 4, "message": "Item removed"}
```

**GET** `/api/cart/items`
```json
Response: {
    "success": true,
    "items": [...],
    "totals": {"subtotal": 2999.97, "tax": 239.99, "shipping": 0, "total": 3239.96}
}
```

---

## Sample Data Requirements

### 50 Products Across 5 Categories

**10 Laptops**:
- Brands: TechNova, Cadence, Horizon, Quantum, Vector
- Prices: $800 - $2500
- Examples: "TechNova Studio 16", "Quantum Carbon One", "Vector Air 14"
- Image: ALL use laptop category image

**10 Smartphones**:
- Brands: TechNova, Stellar, Cirrus, Apex, Halcyon
- Prices: $400 - $1200
- Examples: "NovaPhone 15 Pro Max", "Stellar Prime 24 Ultra", "Cirrus Vision 8 Pro"
- Image: ALL use smartphone category image

**10 Headphones**:
- Brands: SonicWave, AudioMax, TechNova, PureSound, BassBoost
- Prices: $50 - $400
- Examples: "SonicWave Aura 500", "QuietMax Ultra", "PureSound Drift 4"
- Image: ALL use headphones category image

**10 Smartwatches**:
- Brands: TechNova, Stellar, FitPro, VitalTrack
- Prices: $150 - $600
- Examples: "NovaWatch Gen 9", "Stellar Pulse Watch 6", "FitPro Trail 7"
- Image: ALL use smartwatch category image

**10 Cameras**:
- Brands: OptiLens, LensCraft, SonicWave, CrystalView, ImpactCam
- Prices: $400 - $3000
- Examples: "OptiLens Halo R6", "LensCraft Prism 8 Pro", "ImpactCam Extreme 12"
- Image: ALL use camera category image

### Reviews

- 250-300 total reviews across all products
- Random distribution (3-20 reviews per product)
- Generic reviewer names (e.g., "John D.", "Sarah M.")
- Ratings: 1-5 stars
- Created dates: last 6 months

### Orders

- 20 sample orders
- Various statuses: pending, processing, shipped, delivered
- Random products and quantities
- Proper totals calculated

---

## Critical Design Rules

### DO:
✅ Use pure white (#ffffff) for card backgrounds  
✅ Use light gray (#f5f5f5) for image containers  
✅ Keep shadows subtle (0 1px 3px rgba(0,0,0,0.05))  
✅ Use 14px base font size  
✅ Center product images with object-fit: contain  
✅ Use category-specific images (same image for all products in category)  
✅ Use fictitious brand names only  
✅ Add disclaimer footer on every page  
✅ Keep spacing tight (20px gaps, not 32px)  
✅ Make price text dark gray (#222222), not colored  

### DON'T:
❌ NO gradient backgrounds anywhere  
❌ NO gradient text effects  
❌ NO animations (pulse, bounce, fadeIn, etc.)  
❌ NO dramatic shadows or multi-layer shadows  
❌ NO large spacing (keep it compact)  
❌ NO colorful card backgrounds (white only)  
❌ NO oversized typography (keep it 14px base)  
❌ NO real brand names (Apple, Samsung, etc.)  
❌ NO unique product images (use category images)  
❌ NO flashy hover effects (keep it subtle)  

---

## File Structure

```
techstore-online/
├── app.py                          # Main Flask application
├── requirements.txt                # Dependencies
├── database/
│   ├── init_db.py                 # Schema creation
│   └── seed_data.py               # Sample data with fictitious brands
├── templates/
│   ├── base.html                  # Base template with header/footer
│   ├── index.html                 # Homepage (3-column layout)
│   ├── catalog.html               # Product listing
│   ├── product.html               # Product detail
│   ├── cart.html                  # Shopping cart
│   ├── checkout.html              # Checkout form
│   ├── order_confirmation.html    # Order success
│   ├── account.html               # Order history
│   └── search.html                # Search results
├── static/
│   ├── css/
│   │   └── style.css              # Single stylesheet (1500+ lines)
│   └── js/
│       ├── cart.js                # Cart operations
│       └── filters.js             # Filter/search functionality
└── README.md                       # Setup instructions
```

---

## Implementation Checklist

### Phase 1: Setup
- [ ] Create Flask app with routes
- [ ] Create database schema
- [ ] Add fictitious brand names to seed data
- [ ] Use category-specific image URLs
- [ ] Test database creation

### Phase 2: Design System
- [ ] Create CSS with clean minimal colors (gray/white)
- [ ] Add CSS variables for colors, spacing, shadows
- [ ] Create button styles (primary, secondary)
- [ ] Create product card component (WHITE background)
- [ ] NO gradients, NO animations

### Phase 3: Templates
- [ ] Create base.html with header/footer + disclaimer
- [ ] Create homepage with 3-column layout
- [ ] Add hero banner (light blue/green background)
- [ ] Add 3 promo cards below hero
- [ ] Create sidebar with categories
- [ ] Create right sidebar with widgets
- [ ] Create catalog page with filters
- [ ] Create product detail page
- [ ] Create cart page (2-column)
- [ ] Create checkout page
- [ ] Create account page

### Phase 4: JavaScript
- [ ] Implement cart.js (add, update, remove)
- [ ] Implement filters.js
- [ ] Add toast notifications
- [ ] Update cart badge dynamically

### Phase 5: Testing
- [ ] Test all pages load correctly
- [ ] Test cart operations (add, update, remove)
- [ ] Test filters and sorting
- [ ] Test search functionality
- [ ] Test responsive design (mobile, tablet, desktop)
- [ ] Verify NO real brand names exist
- [ ] Verify disclaimer visible on all pages
- [ ] Verify category images correct

---

## Quick Start Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python database/init_db.py

# Seed sample data (with fictitious brands)
python database/seed_data.py

# Run application
python app.py

# Open browser
http://localhost:5000
```

---

## Expected Result

A **clean, minimal, professional e-commerce platform** with:

✅ White/gray color scheme (NO colors/gradients)  
✅ 3-column homepage layout  
✅ Clean product cards with subtle shadows  
✅ Category-specific product images  
✅ Fictitious brand names (YouTube-safe)  
✅ Professional, business-like appearance  
✅ Spacious, organized layout  
✅ Functional cart and checkout  
✅ Responsive design  
✅ Disclaimer on every page  

**Design Philosophy**: Functional, professional, clean - like a business platform, NOT a trendy consumer site.

---

**Last Updated**: June 20, 2026  
**Version**: 3.0 - Clean Minimal Design  
**Status**: Complete & Production Ready ✅
