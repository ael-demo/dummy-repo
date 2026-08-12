"""
TechStore Online - Sample Data Seeder
Populates database with realistic sample data
NOTE: Uses fully fictitious brand names, model names, and technology terms
for demonstration purposes.
"""

import sqlite3
import json
from datetime import datetime, timedelta
import random

DATABASE = 'database/techstoreonline.db'

# Sample product data - ALL BRANDS, MODEL NAMES, AND TECH TERMS ARE FICTITIOUS
PRODUCTS = [
    # Laptops (12 products)
    {
        'name': 'TechNova Studio 16', 'brand': 'TechNova', 'category': 'Laptops',
        'price': 2499.00, 'original_price': 2699.00,
        'description': 'Powerful laptop with our latest Pro chip, perfect for professionals and creators.',
        'specs': {'Screen': '16.2" UltraVivid XDR', 'Processor': 'NovaCore X3 Pro', 'RAM': '18GB', 'Storage': '512GB SSD'},
        'stock': 15
    },
    {
        'name': 'TechNova Air Slim', 'brand': 'TechNova', 'category': 'Laptops',
        'price': 1199.00, 'original_price': None,
        'description': 'Thin, light, and powerful laptop with all-day battery life.',
        'specs': {'Screen': '13.6" UltraVivid Display', 'Processor': 'NovaCore X2', 'RAM': '8GB', 'Storage': '256GB SSD'},
        'stock': 25
    },
    {
        'name': 'Cadence Vantage 15', 'brand': 'Cadence', 'category': 'Laptops',
        'price': 1899.00, 'original_price': 2099.00,
        'description': 'Premium Windows laptop with stunning OLED display.',
        'specs': {'Screen': '15.6" OLED 4K', 'Processor': 'SwiftCore H7-9800', 'RAM': '16GB', 'Storage': '512GB SSD'},
        'stock': 12
    },
    {
        'name': 'Cadence Vantage 13', 'brand': 'Cadence', 'category': 'Laptops',
        'price': 1299.00, 'original_price': None,
        'description': 'Compact and powerful ultrabook for productivity.',
        'specs': {'Screen': '13.4" FHD+', 'Processor': 'SwiftCore P5-6200', 'RAM': '16GB', 'Storage': '512GB SSD'},
        'stock': 18
    },
    {
        'name': 'Horizon Fold Elite', 'brand': 'Horizon', 'category': 'Laptops',
        'price': 1499.00, 'original_price': 1699.00,
        'description': '2-in-1 convertible laptop with pen support.',
        'specs': {'Screen': '13.5" OLED Touch', 'Processor': 'SwiftCore U7-4100', 'RAM': '16GB', 'Storage': '1TB SSD'},
        'stock': 10
    },
    {
        'name': 'Quantum Carbon One', 'brand': 'Quantum', 'category': 'Laptops',
        'price': 1599.00, 'original_price': None,
        'description': 'Business laptop built for professionals.',
        'specs': {'Screen': '14" WUXGA', 'Processor': 'SwiftCore U7-5300', 'RAM': '16GB', 'Storage': '512GB SSD'},
        'stock': 20
    },
    {
        'name': 'Quantum Flip 9', 'brand': 'Quantum', 'category': 'Laptops',
        'price': 1399.00, 'original_price': 1599.00,
        'description': 'Premium 2-in-1 with rotating soundbar hinge.',
        'specs': {'Screen': '14" 4K OLED Touch', 'Processor': 'SwiftCore P7-5100', 'RAM': '16GB', 'Storage': '512GB SSD'},
        'stock': 8
    },
    {
        'name': 'Vector Strike 14', 'brand': 'Vector', 'category': 'Laptops',
        'price': 1799.00, 'original_price': None,
        'description': 'Compact gaming laptop with powerful performance.',
        'specs': {'Screen': '14" QHD 165Hz', 'Processor': 'SwiftCore R9-8800HX', 'RAM': '16GB', 'Storage': '1TB SSD', 'GPU': 'VectorGPU X60'},
        'stock': 7
    },
    {
        'name': 'Vector Air 14', 'brand': 'Vector', 'category': 'Laptops',
        'price': 899.00, 'original_price': 1099.00,
        'description': 'Affordable premium ultrabook with OLED display.',
        'specs': {'Screen': '14" OLED FHD', 'Processor': 'SwiftCore U5-4400', 'RAM': '8GB', 'Storage': '512GB SSD'},
        'stock': 22
    },
    {
        'name': 'Horizon Slate Pro', 'brand': 'Horizon', 'category': 'Laptops',
        'price': 1299.00, 'original_price': None,
        'description': 'Elegant Windows laptop with a responsive touchscreen.',
        'specs': {'Screen': '13.5" ClearTouch Display', 'Processor': 'SwiftCore U5-3200', 'RAM': '8GB', 'Storage': '256GB SSD'},
        'stock': 15
    },
    {
        'name': 'Horizon Swift Pro 3', 'brand': 'Horizon', 'category': 'Laptops',
        'price': 699.00, 'original_price': 799.00,
        'description': 'Budget-friendly laptop for everyday tasks.',
        'specs': {'Screen': '14" FHD', 'Processor': 'SwiftCore U5-2800', 'RAM': '8GB', 'Storage': '512GB SSD'},
        'stock': 30
    },
    {
        'name': 'Vector Feather 17', 'brand': 'Vector', 'category': 'Laptops',
        'price': 1699.00, 'original_price': None,
        'description': 'Ultra-lightweight 17-inch laptop for productivity.',
        'specs': {'Screen': '17" WQXGA', 'Processor': 'SwiftCore P7-5100', 'RAM': '16GB', 'Storage': '1TB SSD'},
        'stock': 6
    },

    # Smartphones (12 products)
    {
        'name': 'NovaPhone 15 Pro Max', 'brand': 'TechNova', 'category': 'Smartphones',
        'price': 1199.00, 'original_price': None,
        'description': 'Premium smartphone with titanium design and our fastest chip yet.',
        'specs': {'Screen': '6.7" UltraVivid Pro', 'Processor': 'NovaCore Z9 Pro', 'RAM': '8GB', 'Storage': '256GB', 'Camera': '48MP Main'},
        'stock': 30
    },
    {
        'name': 'NovaPhone 15', 'brand': 'TechNova', 'category': 'Smartphones',
        'price': 799.00, 'original_price': 899.00,
        'description': 'Latest smartphone with an edge-to-edge display and USB-C.',
        'specs': {'Screen': '6.1" UltraVivid Pro', 'Processor': 'NovaCore Z8', 'RAM': '6GB', 'Storage': '128GB', 'Camera': '48MP Main'},
        'stock': 45
    },
    {
        'name': 'NovaPhone 14', 'brand': 'TechNova', 'category': 'Smartphones',
        'price': 699.00, 'original_price': 799.00,
        'description': 'Previous generation model, still powerful.',
        'specs': {'Screen': '6.1" UltraVivid Pro', 'Processor': 'NovaCore Z7', 'RAM': '6GB', 'Storage': '128GB', 'Camera': '12MP Dual'},
        'stock': 50
    },
    {
        'name': 'Stellar Prime 24 Ultra', 'brand': 'Stellar', 'category': 'Smartphones',
        'price': 1299.00, 'original_price': None,
        'description': 'Flagship phone with stylus support and AI features.',
        'specs': {'Screen': '6.8" AMOLED 2X', 'Processor': 'OctaCore Prime 3', 'RAM': '12GB', 'Storage': '256GB', 'Camera': '200MP Main'},
        'stock': 25
    },
    {
        'name': 'Stellar Prime 23', 'brand': 'Stellar', 'category': 'Smartphones',
        'price': 699.00, 'original_price': 799.00,
        'description': 'Compact flagship with excellent camera system.',
        'specs': {'Screen': '6.1" AMOLED 2X', 'Processor': 'OctaCore Prime 2', 'RAM': '8GB', 'Storage': '128GB', 'Camera': '50MP Main'},
        'stock': 35
    },
    {
        'name': 'Stellar Fold 5', 'brand': 'Stellar', 'category': 'Smartphones',
        'price': 1799.00, 'original_price': None,
        'description': 'Foldable phone that transforms into a tablet.',
        'specs': {'Screen': '7.6" Foldable AMOLED', 'Processor': 'OctaCore Prime 2', 'RAM': '12GB', 'Storage': '256GB', 'Camera': '50MP Triple'},
        'stock': 8
    },
    {
        'name': 'Cirrus Vision 8 Pro', 'brand': 'Cirrus', 'category': 'Smartphones',
        'price': 999.00, 'original_price': 1099.00,
        'description': 'Flagship phone with best-in-class AI and camera.',
        'specs': {'Screen': '6.7" LTPO OLED', 'Processor': 'Cirrus Core G3', 'RAM': '12GB', 'Storage': '128GB', 'Camera': '50MP Triple'},
        'stock': 20
    },
    {
        'name': 'Cirrus Vision 8', 'brand': 'Cirrus', 'category': 'Smartphones',
        'price': 699.00, 'original_price': None,
        'description': 'Compact flagship with excellent software experience.',
        'specs': {'Screen': '6.2" OLED', 'Processor': 'Cirrus Core G3', 'RAM': '8GB', 'Storage': '128GB', 'Camera': '50MP Dual'},
        'stock': 28
    },
    {
        'name': 'Apex 12 Pro', 'brand': 'Apex', 'category': 'Smartphones',
        'price': 799.00, 'original_price': 899.00,
        'description': 'Fast-charging flagship with a pro-grade camera system.',
        'specs': {'Screen': '6.82" AMOLED', 'Processor': 'OctaCore Prime 3', 'RAM': '12GB', 'Storage': '256GB', 'Camera': '50MP Triple'},
        'stock': 15
    },
    {
        'name': 'Apex Flex 3', 'brand': 'Apex', 'category': 'Smartphones',
        'price': 449.00, 'original_price': 499.00,
        'description': 'Mid-range phone with flagship features.',
        'specs': {'Screen': '6.74" AMOLED', 'Processor': 'OctaCore Flex 9', 'RAM': '8GB', 'Storage': '128GB', 'Camera': '50MP Dual'},
        'stock': 32
    },
    {
        'name': 'Halcyon 14 Pro', 'brand': 'Halcyon', 'category': 'Smartphones',
        'price': 999.00, 'original_price': None,
        'description': 'Premium phone with a professional-grade camera system.',
        'specs': {'Screen': '6.73" AMOLED', 'Processor': 'OctaCore Prime 3', 'RAM': '12GB', 'Storage': '256GB', 'Camera': '50MP Triple'},
        'stock': 12
    },
    {
        'name': 'Apex Vertex 40 Pro', 'brand': 'Apex', 'category': 'Smartphones',
        'price': 599.00, 'original_price': 699.00,
        'description': 'Clean, streamlined interface with a curved display.',
        'specs': {'Screen': '6.67" pOLED', 'Processor': 'OctaCore Prime 2', 'RAM': '12GB', 'Storage': '256GB', 'Camera': '50MP Dual'},
        'stock': 18
    },

    # Headphones (10 products)
    {
        'name': 'NovaPods Pro (2nd Gen)', 'brand': 'TechNova', 'category': 'Headphones',
        'price': 249.00, 'original_price': None,
        'description': 'Premium noise-cancelling earbuds with immersive spatial audio.',
        'specs': {'Type': 'In-Ear', 'Noise Cancelling': 'Yes', 'Battery': '6hrs (30hrs with case)', 'Connectivity': 'Bluetooth 5.3'},
        'stock': 50
    },
    {
        'name': 'NovaPods Max', 'brand': 'TechNova', 'category': 'Headphones',
        'price': 549.00, 'original_price': None,
        'description': 'Over-ear headphones with exceptional sound quality.',
        'specs': {'Type': 'Over-Ear', 'Noise Cancelling': 'Yes', 'Battery': '20hrs', 'Connectivity': 'Bluetooth 5.0'},
        'stock': 15
    },
    {
        'name': 'SonicWave Aura 500', 'brand': 'SonicWave', 'category': 'Headphones',
        'price': 399.00, 'original_price': 429.00,
        'description': 'Excellent noise cancellation and all-day comfort.',
        'specs': {'Type': 'Over-Ear', 'Noise Cancelling': 'Yes', 'Battery': '30hrs', 'Connectivity': 'Bluetooth 5.2'},
        'stock': 25
    },
    {
        'name': 'SonicWave Aura Buds 500', 'brand': 'SonicWave', 'category': 'Headphones',
        'price': 299.00, 'original_price': None,
        'description': 'Premium wireless earbuds with excellent ANC.',
        'specs': {'Type': 'In-Ear', 'Noise Cancelling': 'Yes', 'Battery': '8hrs (24hrs with case)', 'Connectivity': 'Bluetooth 5.3'},
        'stock': 30
    },
    {
        'name': 'QuietMax Ultra', 'brand': 'AudioMax', 'category': 'Headphones',
        'price': 429.00, 'original_price': None,
        'description': 'Legendary comfort with immersive audio.',
        'specs': {'Type': 'Over-Ear', 'Noise Cancelling': 'Yes', 'Battery': '24hrs', 'Connectivity': 'Bluetooth 5.3'},
        'stock': 18
    },
    {
        'name': 'QuietMax Earbuds II', 'brand': 'AudioMax', 'category': 'Headphones',
        'price': 279.00, 'original_price': 299.00,
        'description': 'Personalized noise cancellation earbuds.',
        'specs': {'Type': 'In-Ear', 'Noise Cancelling': 'Yes', 'Battery': '6hrs (24hrs with case)', 'Connectivity': 'Bluetooth 5.3'},
        'stock': 22
    },
    {
        'name': 'PureSound Drift 4', 'brand': 'PureSound', 'category': 'Headphones',
        'price': 349.00, 'original_price': 379.00,
        'description': 'Audiophile-grade wireless headphones.',
        'specs': {'Type': 'Over-Ear', 'Noise Cancelling': 'Yes', 'Battery': '60hrs', 'Connectivity': 'Bluetooth 5.2'},
        'stock': 12
    },
    {
        'name': 'BassBoost Journey 2', 'brand': 'BassBoost', 'category': 'Headphones',
        'price': 299.00, 'original_price': None,
        'description': 'Premium sound with smart ANC.',
        'specs': {'Type': 'Over-Ear', 'Noise Cancelling': 'Yes', 'Battery': '30hrs', 'Connectivity': 'Bluetooth 5.3'},
        'stock': 20
    },
    {
        'name': 'AudioMax Elite Air', 'brand': 'AudioMax', 'category': 'Headphones',
        'price': 229.00, 'original_price': 249.00,
        'description': 'Compact earbuds with great call quality.',
        'specs': {'Type': 'In-Ear', 'Noise Cancelling': 'Yes', 'Battery': '5.5hrs (25hrs with case)', 'Connectivity': 'Bluetooth 5.1'},
        'stock': 28
    },
    {
        'name': 'BassBoost Pulse Pro', 'brand': 'BassBoost', 'category': 'Headphones',
        'price': 349.00, 'original_price': None,
        'description': 'Stylish headphones with personalized spatial audio.',
        'specs': {'Type': 'Over-Ear', 'Noise Cancelling': 'Yes', 'Battery': '40hrs', 'Connectivity': 'Bluetooth 5.3'},
        'stock': 24
    },

    # Smartwatches (8 products)
    {
        'name': 'NovaWatch Gen 9', 'brand': 'TechNova', 'category': 'Smartwatches',
        'price': 399.00, 'original_price': 429.00,
        'description': 'Advanced health and fitness tracking.',
        'specs': {'Display': '1.9" OLED', 'Battery': '18hrs', 'Features': 'ECG, Blood Oxygen, Always-On', 'Water Resistant': '50m'},
        'stock': 40
    },
    {
        'name': 'NovaWatch Lite (2nd Gen)', 'brand': 'TechNova', 'category': 'Smartwatches',
        'price': 249.00, 'original_price': None,
        'description': 'Essential smartwatch features at a lower price.',
        'specs': {'Display': '1.75" OLED', 'Battery': '18hrs', 'Features': 'Heart Rate, Fall Detection', 'Water Resistant': '50m'},
        'stock': 50
    },
    {
        'name': 'Stellar Pulse Watch 6', 'brand': 'Stellar', 'category': 'Smartwatches',
        'price': 299.00, 'original_price': 329.00,
        'description': 'Feature-rich smartwatch with a modern interface.',
        'specs': {'Display': '1.5" AMOLED', 'Battery': '40hrs', 'Features': 'Body Composition, Sleep Tracking', 'Water Resistant': '50m'},
        'stock': 30
    },
    {
        'name': 'FitPro Trail 7', 'brand': 'FitPro', 'category': 'Smartwatches',
        'price': 699.00, 'original_price': None,
        'description': 'Rugged multisport GPS watch.',
        'specs': {'Display': '1.3" MIP', 'Battery': '18 days', 'Features': 'Multi-GNSS, Stamina, Maps', 'Water Resistant': '100m'},
        'stock': 15
    },
    {
        'name': 'FitPro Runner 265', 'brand': 'FitPro', 'category': 'Smartwatches',
        'price': 449.00, 'original_price': 499.00,
        'description': 'Running watch with AMOLED display.',
        'specs': {'Display': '1.3" AMOLED', 'Battery': '13 days', 'Features': 'Training Readiness, HRV Status', 'Water Resistant': '50m'},
        'stock': 20
    },
    {
        'name': 'VitalSense 2', 'brand': 'VitalTrack', 'category': 'Smartwatches',
        'price': 249.00, 'original_price': 299.00,
        'description': 'Health-focused smartwatch with stress tracking.',
        'specs': {'Display': '1.58" AMOLED', 'Battery': '6 days', 'Features': 'ECG, EDA, Sleep Score', 'Water Resistant': '50m'},
        'stock': 25
    },
    {
        'name': 'VitalTrack Pulse 4', 'brand': 'VitalTrack', 'category': 'Smartwatches',
        'price': 199.00, 'original_price': 229.00,
        'description': 'Affordable smartwatch with long battery life.',
        'specs': {'Display': '1.43" AMOLED', 'Battery': '14 days', 'Features': 'GPS, Heart Rate, 150+ Sports', 'Water Resistant': '50m'},
        'stock': 35
    },
    {
        'name': 'Stellar Aria Watch', 'brand': 'Stellar', 'category': 'Smartwatches',
        'price': 299.00, 'original_price': None,
        'description': 'Stylish smartwatch with a clean, modern interface.',
        'specs': {'Display': '1.28" AMOLED', 'Battery': '24hrs', 'Features': 'Voice Assistant, GPS, NFC', 'Water Resistant': '30m'},
        'stock': 18
    },

    # Cameras (8 products)
    {
        'name': 'OptiLens Halo R6', 'brand': 'OptiLens', 'category': 'Cameras',
        'price': 2499.00, 'original_price': None,
        'description': 'Professional mirrorless camera with 24MP sensor.',
        'specs': {'Sensor': '24.2MP Full Frame', 'Video': '6K RAW, 4K60', 'ISO': '100-102400', 'AF Points': 'Precision Phase AF II'},
        'stock': 10
    },
    {
        'name': 'OptiLens Halo R50', 'brand': 'OptiLens', 'category': 'Cameras',
        'price': 699.00, 'original_price': 799.00,
        'description': 'Entry-level mirrorless for content creators.',
        'specs': {'Sensor': '24.2MP APS-C', 'Video': '4K30', 'ISO': '100-32000', 'AF Points': 'Precision Phase AF'},
        'stock': 22
    },
    {
        'name': 'LensCraft Prism 8 Pro', 'brand': 'LensCraft', 'category': 'Cameras',
        'price': 3999.00, 'original_price': None,
        'description': 'Flagship mirrorless with 8K video.',
        'specs': {'Sensor': '45.7MP Full Frame', 'Video': '8K30, 4K120', 'ISO': '64-25600', 'AF Points': '493-point AF'},
        'stock': 5
    },
    {
        'name': 'LensCraft Prism 5', 'brand': 'LensCraft', 'category': 'Cameras',
        'price': 1399.00, 'original_price': 1499.00,
        'description': 'Affordable full-frame mirrorless.',
        'specs': {'Sensor': '24.3MP Full Frame', 'Video': '4K30', 'ISO': '100-51200', 'AF Points': '273-point AF'},
        'stock': 15
    },
    {
        'name': 'SonicWave Photon 7 IV', 'brand': 'SonicWave', 'category': 'Cameras',
        'price': 2499.00, 'original_price': None,
        'description': 'Versatile hybrid camera for photo and video.',
        'specs': {'Sensor': '33MP Full Frame', 'Video': '4K60', 'ISO': '100-51200', 'AF Points': '759-point AF'},
        'stock': 12
    },
    {
        'name': 'SonicWave Vlog 10', 'brand': 'SonicWave', 'category': 'Cameras',
        'price': 699.00, 'original_price': 799.00,
        'description': 'Compact vlogging camera with excellent autofocus.',
        'specs': {'Sensor': '24.2MP APS-C', 'Video': '4K30', 'ISO': '100-32000', 'AF Points': '425-point AF'},
        'stock': 28
    },
    {
        'name': 'CrystalView Retro 5', 'brand': 'CrystalView', 'category': 'Cameras',
        'price': 1699.00, 'original_price': None,
        'description': 'Retro-styled mirrorless with custom color profiles.',
        'specs': {'Sensor': '40.2MP APS-C', 'Video': '6.2K30', 'ISO': '125-12800', 'AF Points': '425-point AF'},
        'stock': 8
    },
    {
        'name': 'ImpactCam Extreme 12', 'brand': 'ImpactCam', 'category': 'Cameras',
        'price': 399.00, 'original_price': 449.00,
        'description': 'Ultimate action camera with 5.3K video.',
        'specs': {'Sensor': '27MP', 'Video': '5.3K60, 4K120', 'Waterproof': '10m', 'Features': 'SteadyShot Pro 6.0'},
        'stock': 40
    },
]


def seed_database():
    """Seed database with sample data"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    print("Seeding database with sample data...")

    # Insert products
    # Category-specific images — served locally from static/images so they always load,
    # no dependency on any external image host
    CATEGORY_IMAGES = {
        'Laptops': '/static/images/laptop.png',
        'Smartphones': '/static/images/smartphone.png',
        'Headphones': '/static/images/headphone.png',
        'Smartwatches': '/static/images/smartwatch.png',
        'Cameras': '/static/images/camera.png'
    }

    product_ids = []
    for i, product in enumerate(PRODUCTS):
        # Use category-specific placeholder image
        image_url = CATEGORY_IMAGES.get(product['category'], '/static/images/laptop.png')

        # Random rating between 3.5 and 5.0
        rating = round(random.uniform(3.5, 5.0), 1)
        review_count = random.randint(10, 200)

        cursor.execute('''
            INSERT INTO products (name, brand, category, price, original_price,
                                description, specifications, image_url,
                                stock_quantity, rating, review_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            product['name'],
            product['brand'],
            product['category'],
            product['price'],
            product['original_price'],
            product['description'],
            json.dumps(product['specs']),
            image_url,
            product['stock'],
            rating,
            review_count
        ))

        product_ids.append(cursor.lastrowid)

    print(f"Inserted {len(PRODUCTS)} products")

    # Generate reviews for products
    review_templates = [
        ("Excellent product!", "This exceeded my expectations. Highly recommend!"),
        ("Great value", "Perfect for my needs. Very satisfied with the purchase."),
        ("Love it!", "Amazing quality and performance. Worth every penny."),
        ("Disappointed", "Not what I expected. Several issues out of the box."),
        ("Decent", "It's okay. Does the job but nothing special."),
        ("Perfect!", "Exactly what I needed. Fast shipping too!"),
        ("Amazing", "Best purchase I've made this year. Five stars!"),
        ("Good but...", "Good product overall but could be better in some areas."),
        ("Impressed", "Very impressed with the build quality and features."),
        ("Not bad", "It works well but there are better options available."),
        ("Highly recommended", "Fantastic product. Would buy again without hesitation."),
        ("Meh", "It's average. Nothing to write home about."),
        ("Superb quality", "The quality is outstanding. You get what you pay for."),
        ("Issues", "Had some problems with it. Customer service was helpful though."),
        ("Best in class", "Compared to competitors, this is clearly the best option."),
    ]

    reviewer_names = [
        "John Smith", "Sarah Johnson", "Mike Wilson", "Emily Brown", "David Lee",
        "Jessica Garcia", "Chris Martinez", "Amanda Rodriguez", "James Anderson",
        "Michelle Taylor", "Robert Thomas", "Jennifer Moore", "Daniel Jackson",
        "Lisa White", "Matthew Harris", "Karen Martin", "Joseph Thompson"
    ]

    total_reviews = 0
    for product_id in product_ids:
        # Random number of reviews per product (2-8)
        num_reviews = random.randint(2, 8)

        for _ in range(num_reviews):
            title, comment = random.choice(review_templates)
            reviewer = random.choice(reviewer_names)
            rating = random.randint(3, 5)  # Mostly positive reviews
            helpful = random.randint(0, 50)
            days_ago = random.randint(1, 365)
            created_at = datetime.now() - timedelta(days=days_ago)

            cursor.execute('''
                INSERT INTO reviews (product_id, reviewer_name, rating, title,
                                   comment, helpful_count, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (product_id, reviewer, rating, title, comment, helpful, created_at))

            total_reviews += 1

    print(f"Inserted {total_reviews} reviews")

    # Generate sample orders
    order_statuses = ['pending', 'processing', 'shipped', 'delivered']
    sample_customers = [
        ("Nina Patel", "nina@example.com", "123 Main St, New York, NY 10001"),
        ("Marcus Webb", "marcus@example.com", "456 Oak Ave, Los Angeles, CA 90001"),
        ("Grace Sullivan", "grace@example.com", "789 Pine Rd, Chicago, IL 60601"),
        ("Derek Chen", "derek@example.com", "321 Elm St, Houston, TX 77001"),
        ("Olivia Foster", "olivia@example.com", "654 Maple Dr, Phoenix, AZ 85001"),
    ]

    for i in range(20):
        customer_name, customer_email, shipping_address = random.choice(sample_customers)
        status = random.choice(order_statuses)
        days_ago = random.randint(1, 90)
        created_at = datetime.now() - timedelta(days=days_ago)

        # Random items in order (1-3 items)
        num_items = random.randint(1, 3)
        order_items = []
        subtotal = 0

        for _ in range(num_items):
            product_id = random.choice(product_ids)
            quantity = random.randint(1, 2)

            # Get product price
            product = cursor.execute(
                'SELECT price FROM products WHERE id = ?',
                (product_id,)
            ).fetchone()

            if product:
                price = product[0]
                order_items.append({'id': product_id, 'quantity': quantity})
                subtotal += price * quantity

        tax = subtotal * 0.08
        shipping = 0 if subtotal > 1000 else 15
        total = subtotal + tax + shipping

        cursor.execute('''
            INSERT INTO orders (customer_name, customer_email, shipping_address,
                              items, subtotal, tax, shipping, total, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            customer_name, customer_email, shipping_address,
            json.dumps(order_items), subtotal, tax, shipping, total,
            status, created_at
        ))

    print(f"Inserted 20 sample orders")

    conn.commit()
    conn.close()

    print("\nDatabase seeded successfully!")
    print(f"Total: {len(PRODUCTS)} products, {total_reviews} reviews, 20 orders")


if __name__ == '__main__':
    seed_database()
