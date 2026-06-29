from faker import Faker
import pandas as pd
import random

fake = Faker('en_IN')

random.seed(42)
fake.seed_instance(42)

CATEGORIES = {

    "electronics": {
        "types": [
            "Wireless Headphones", "Bluetooth Speaker", "Smart TV", "Laptop",
            "Smartphone", "Tablet", "Smartwatch", "Noise Cancelling Earbuds",
            "Gaming Mouse", "Mechanical Keyboard", "Webcam", "Power Bank",
            "Wireless Charger", "Smart Home Hub", "Action Camera", "Drone",
            "LED Monitor", "Graphics Card", "USB-C Hub", "Portable SSD"
        ],
        "brands": [
            "Sony", "Samsung", "Apple", "Bose", "JBL", "OnePlus", "Xiaomi",
            "Realme", "Logitech", "Asus", "HP", "Dell", "Lenovo", "Boat",
            "Noise", "PTron", "Zebronics", "Portronics", "Ambrane", "Intex"
        ],
        "adjectives": [
            "Premium", "Pro", "Ultra", "Lite", "Max", "Elite", "Advanced",
            "Smart", "Wireless", "High-Performance", "Budget-Friendly", "Compact"
        ],
        "colors": ["Black", "White", "Silver", "Grey", "Blue", "Red", "Gold"],
        "descriptions": [
            "with crystal clear sound and deep bass for immersive audio experience",
            "with advanced noise cancellation and up to 30 hour battery life",
            "featuring 4K display and HDR support for stunning visuals",
            "powered by the latest processor for smooth multitasking",
            "with fast charging support and all-day battery performance",
            "designed for professionals who demand the best performance",
            "perfect for gaming streaming and everyday use",
            "with Bluetooth 5.0 and seamless device connectivity",
            "featuring AI-enhanced camera for stunning photos and videos",
            "with ergonomic design for long hours of comfortable use"
        ],
        "price_range": (500, 150000)
    },

    "clothing": {
        "types": [
            "Casual T-Shirt", "Formal Shirt", "Jeans", "Chinos", "Kurta",
            "Kurti Set", "Saree", "Lehenga", "Blazer", "Winter Jacket",
            "Hoodie", "Sweatshirt", "Track Pants", "Shorts", "Ethnic Dress",
            "Anarkali Suit", "Palazzo Set", "Denim Jacket", "Overcoat",
            "Polo T-Shirt", "Crop Top", "Maxi Dress", "Midi Skirt", "Leggings"
        ],
        "brands": [
            "Fabindia", "Manyavar", "W for Woman", "Biba", "Global Desi",
            "Allen Solly", "Van Heusen", "Peter England", "Louis Philippe",
            "Roadster", "HRX", "Puma", "Adidas", "Nike", "Levi's",
            "Pepe Jeans", "Spykar", "UCB", "Forever 21", "Zara India"
        ],
        "adjectives": [
            "Comfortable", "Stylish", "Elegant", "Casual", "Formal",
            "Traditional", "Modern", "Classic", "Trendy", "Premium",
            "Affordable", "Lightweight", "Breathable", "Stretchable"
        ],
        "colors": [
            "Black", "White", "Navy Blue", "Red", "Green", "Yellow",
            "Pink", "Purple", "Orange", "Brown", "Grey", "Maroon",
            "Teal", "Beige", "Cream", "Rust", "Olive", "Mustard"
        ],
        "descriptions": [
            "crafted from premium cotton fabric for all-day comfort",
            "perfect for festive occasions and family gatherings",
            "with intricate embroidery and traditional Indian motifs",
            "suitable for both office wear and casual outings",
            "made with breathable fabric ideal for Indian summers",
            "featuring a modern slim fit design for a sharp look",
            "with easy care machine washable fabric",
            "inspired by contemporary fashion trends for the modern individual",
            "with zari border and handwoven texture for a premium feel",
            "ideal for winters with warm insulated lining inside"
        ],
        "price_range": (299, 25000)
    },

    "furniture": {
        "types": [
            "Sofa Set", "Coffee Table", "Dining Table", "Bed Frame",
            "Wardrobe", "Bookshelf", "Study Table", "Office Chair",
            "Recliner Chair", "TV Unit", "Shoe Rack", "Chest of Drawers",
            "Bedside Table", "Bar Cabinet", "Bean Bag", "Floor Lamp",
            "Wall Shelf", "Dressing Table", "L-Shaped Sofa", "Ottoman"
        ],
        "brands": [
            "Pepperfry", "Urban Ladder", "IKEA India", "Godrej Interio",
            "Durian", "Nilkamal", "HomeTown", "FurnitureWalla",
            "Wooden Street", "Livspace", "Spacewood", "Zuari",
            "Stanley Lifestyles", "Evok", "Ethnicia"
        ],
        "adjectives": [
            "Modern", "Contemporary", "Classic", "Minimalist", "Rustic",
            "Scandinavian", "Industrial", "Bohemian", "Compact", "Spacious",
            "Ergonomic", "Handcrafted", "Premium", "Solid Wood"
        ],
        "colors": [
            "Walnut Brown", "Oak White", "Dark Mahogany", "Light Grey",
            "Black Matte", "Natural Wood", "Beige", "Teak"
        ],
        "descriptions": [
            "crafted from solid sheesham wood for long-lasting durability",
            "with premium foam cushioning for ultimate sitting comfort",
            "featuring a minimalist design that complements any home decor",
            "with ample storage space to keep your home organized",
            "ergonomically designed for long hours of comfortable use",
            "finished with smooth lacquer for a premium look and feel",
            "with adjustable shelves to accommodate items of all sizes",
            "made from sustainable materials with eco-friendly finish",
            "featuring soft-close drawer hinges for smooth operation",
            "perfect for small apartments and compact living spaces"
        ],
        "price_range": (1500, 200000)
    },

    "footwear": {
        "types": [
            "Running Shoes", "Sneakers", "Formal Shoes", "Loafers",
            "Sandals", "Flip Flops", "Sports Shoes", "Casual Shoes",
            "Chelsea Boots", "Ankle Boots", "Heels", "Wedges",
            "Mules", "Kolhapuri Chappals", "Mojri", "Oxford Shoes",
            "Derby Shoes", "Slip-On Shoes", "Trail Running Shoes", "Basketball Shoes"
        ],
        "brands": [
            "Nike", "Adidas", "Puma", "Reebok", "New Balance",
            "Skechers", "Bata", "Liberty", "Red Chief", "Woodland",
            "Catwalk", "Steve Madden", "Metro", "Khadims", "Sparx",
            "Campus", "Asian", "HRX", "Fila", "Crocs"
        ],
        "adjectives": [
            "Comfortable", "Lightweight", "Durable", "Stylish", "Premium",
            "Athletic", "Formal", "Casual", "Breathable", "Waterproof",
            "Non-Slip", "Cushioned", "Flexible", "Affordable"
        ],
        "colors": [
            "Black", "White", "Grey", "Navy Blue", "Red", "Brown",
            "Tan", "Beige", "Multicolor", "Neon Green", "Pink"
        ],
        "descriptions": [
            "with responsive cushioning for maximum comfort during long runs",
            "featuring a lightweight mesh upper for breathability and flexibility",
            "with non-slip rubber sole for confident grip on all surfaces",
            "designed with memory foam insole for all-day comfort",
            "perfect for gym workouts trail running and outdoor adventures",
            "crafted from genuine leather for a classic polished look",
            "with EVA foam midsole for superior shock absorption",
            "featuring wide toe box for natural foot movement",
            "with anti-odour technology to keep your feet fresh",
            "ideal for both casual outings and formal occasions"
        ],
        "price_range": (299, 25000)
    },

    "accessories": {
        "types": [
            "Leather Wallet", "Handbag", "Backpack", "Tote Bag",
            "Sunglasses", "Analog Watch", "Digital Watch", "Smart Band",
            "Leather Belt", "Silk Scarf", "Stainless Steel Bracelet",
            "Sterling Silver Necklace", "Gold Plated Earrings", "Hair Clips Set",
            "Perfume", "Deodorant", "Makeup Kit", "Lipstick Set",
            "Travel Pouch", "Laptop Bag", "Camera Bag", "Gym Bag"
        ],
        "brands": [
            "Fossil", "Fastrack", "Titan", "Casio", "Timex",
            "Ray-Ban", "Oakley", "Vogue Eyewear", "Wildcraft", "Skybags",
            "Lavie", "Caprese", "Hidesign", "Tommy Hilfiger", "Calvin Klein",
            "Park Avenue", "Denver", "Fogg", "Boat", "Noise"
        ],
        "adjectives": [
            "Elegant", "Classic", "Modern", "Premium", "Stylish",
            "Compact", "Spacious", "Lightweight", "Durable", "Fashionable",
            "Handcrafted", "Vintage", "Trendy", "Luxurious"
        ],
        "colors": [
            "Black", "Brown", "Tan", "Navy Blue", "Red", "Pink",
            "Gold", "Silver", "Rose Gold", "White", "Olive", "Maroon"
        ],
        "descriptions": [
            "crafted from genuine leather with multiple card slots and compartments",
            "featuring UV400 protection lenses for complete sun protection",
            "with water resistant material and padded laptop compartment",
            "with scratch resistant sapphire crystal glass and 5ATM water resistance",
            "featuring RFID blocking technology to protect your cards",
            "with adjustable strap and multiple exterior pockets for organisation",
            "made from high quality stainless steel with anti-tarnish coating",
            "designed for the modern professional with sleek minimalist aesthetics",
            "featuring long-lasting fragrance with top notes of citrus and wood",
            "perfect as a gift for birthdays anniversaries and festive occasions"
        ],
        "price_range": (199, 50000)
    }
}

def generate_product(product_id: int) -> dict:
    """
    Generates one realistic product by randomly picking
    a category, then randomly combining its templates.
    """
    
    category_name = random.choice(list(CATEGORIES.keys()))
    cat = CATEGORIES[category_name]

    
    brand      = random.choice(cat["brands"])
    adjective  = random.choice(cat["adjectives"])
    product_type = random.choice(cat["types"])
    color      = random.choice(cat["colors"])
    desc_snippet = random.choice(cat["descriptions"])

    
    name = f"{brand} {adjective} {product_type}"

    
    gender_words = ["", "Men's ", "Women's ", "Unisex "]
    gender = random.choice(gender_words)

    description = (
        f"{gender}{adjective.lower()} {product_type.lower()} by {brand}, "
        f"{desc_snippet}. "
        f"Available in {color.lower()} color."
    )
    min_price, max_price = cat["price_range"]
    
    raw_price = random.randint(min_price // 100, max_price // 100) * 100
    price = raw_price - 1 if random.random() > 0.3 else raw_price

    min_price, max_price = cat["price_range"]
    
    raw_price = random.randint(min_price // 100, max_price // 100) * 100
    price = raw_price - 1 if random.random() > 0.3 else raw_price

    
    rating = round(random.uniform(3.0, 5.0), 1)

    
    stock = random.randint(0, 500)

    return {
        "id":          product_id,
        "name":        name,
        "description": description,
        "category":    category_name,
        "price":       price,
        "color":       color,
        "brand":       brand,
        "rating":      rating,
        "stock":       stock
    }

def main():
     TARGET = 10000  # 

     print(f"Generating {TARGET} products...")
     products = []

     for i in range(1, TARGET + 1):
        product = generate_product(i)
        products.append(product)

        
        if i % 1000 == 0:
            print(f"  Generated {i}/{TARGET} products...")

    
        df = pd.DataFrame(products)

    
        output_path = "data/products.csv"
        df.to_csv(output_path, index=False)

        print(f"\nDone! Saved {TARGET} products to {output_path}")
        print("\nCategory breakdown:")
        print(df['category'].value_counts().to_string())

        print(f"\nPrice range: ₹{df['price'].min()} – ₹{df['price'].max()}")
        print(f"Sample products:")
        print(df[['name', 'category', 'price', 'color']].head(10).to_string())

if __name__ == "__main__":
    main()
