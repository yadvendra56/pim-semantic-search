

import re



import spacy





nlp = spacy.load("en_core_web_sm")







COLOR_MAP = {
    "red":        "Red",
    "blue":       "Blue",
    "navy":       "Navy Blue",
    "navy blue":  "Navy Blue",
    "black":      "Black",
    "white":      "White",
    "green":      "Green",
    "yellow":     "Yellow",
    "pink":       "Pink",
    "purple":     "Purple",
    "orange":     "Orange",
    "brown":      "Brown",
    "grey":       "Grey",
    "gray":       "Grey",
    "silver":     "Silver",
    "gold":       "Gold",
    "maroon":     "Maroon",
    "teal":       "Teal",
    "beige":      "Beige",
    "cream":      "Cream",
    "rust":       "Rust",
    "olive":      "Olive",
    "mustard":    "Mustard",
}


CATEGORY_MAP = {
    
    "phone":        "electronics",
    "mobile":       "electronics",
    "smartphone":   "electronics",
    "laptop":       "electronics",
    "headphone":    "electronics",
    "headphones":   "electronics",
    "earphone":     "electronics",
    "earbuds":      "electronics",
    "speaker":      "electronics",
    "tv":           "electronics",
    "television":   "electronics",
    "tablet":       "electronics",
    "watch":        "accessories",   
    "camera":       "electronics",
    "gadget":       "electronics",
    "electronic":   "electronics",
    
    "shirt":        "clothing",
    "tshirt":       "clothing",
    "t-shirt":      "clothing",
    "jeans":        "clothing",
    "jacket":       "clothing",
    "kurta":        "clothing",
    "kurti":        "clothing",
    "saree":        "clothing",
    "dress":        "clothing",
    "clothes":      "clothing",
    "clothing":     "clothing",
    "top":          "clothing",
    "hoodie":       "clothing",
    "blazer":       "clothing",
    "suit":         "clothing",
    
    "shoe":         "footwear",
    "shoes":        "footwear",
    "sneaker":      "footwear",
    "sneakers":     "footwear",
    "boot":         "footwear",
    "boots":        "footwear",
    "sandal":       "footwear",
    "sandals":      "footwear",
    "chappal":      "footwear",
    "footwear":     "footwear",
    "heels":        "footwear",
    
    "sofa":         "furniture",
    "couch":        "furniture",
    "chair":        "furniture",
    "table":        "furniture",
    "desk":         "furniture",
    "bed":          "furniture",
    "wardrobe":     "furniture",
    "shelf":        "furniture",
    "furniture":    "furniture",
    "cabinet":      "furniture",
    
    "bag":          "accessories",
    "wallet":       "accessories",
    "sunglasses":   "accessories",
    "belt":         "accessories",
    "watch":        "accessories",
    "jewellery":    "accessories",
    "jewelry":      "accessories",
    "accessory":    "accessories",
    "accessories":  "accessories",
    "handbag":      "accessories",
    "backpack":     "accessories",
}


GENDER_MAP = {
    "men":      "Men's",
    "men's":    "Men's",
    "mens":     "Men's",
    "male":     "Men's",
    "women":    "Women's",
    "women's":  "Women's",
    "womens":   "Women's",
    "female":   "Women's",
    "ladies":   "Women's",
    "lady":     "Women's",
    "girls":    "Women's",
    "boys":     "Men's",
    "unisex":   "Unisex",
    "kids":     "Kids",
    "children": "Kids",
    "child":    "Kids",
}




BUDGET_WORDS = {
    "affordable":    5000,
    "budget":        3000,
    "cheap":         2000,
    "inexpensive":   2000,
    "low-cost":      2000,
    "value":         5000,
    "economical":    3000,
}


PREMIUM_WORDS = {
    "premium":     5000,
    "luxury":      10000,
    "expensive":   8000,
    "high-end":    8000,
    "exclusive":   15000,
    "top-of-line": 10000,
}








def parse_query(raw_query: str) -> dict:
    """
    Parses a natural language query and extracts structured filters.

    Returns a dict like:
    {
        "clean_query":  "men's black jacket",   
        "color":        "Black",                 
        "category":     "clothing",              
        "gender":       "Men's",                 
        "price_min":    None,                    
        "price_max":    3000,                    
        "brand":        None,                    
        "rating_min":   None,                    
    }
    """
    
    
    query_lower = raw_query.lower().strip()

    
    filters = {
        "clean_query":  raw_query,  
        "color":        None,
        "category":     None,
        "gender":       None,
        "price_min":    None,
        "price_max":    None,
        "brand":        None,
        "rating_min":   None,
    }

    
    
    words_to_remove = []


    
    
    
    
    
    

    
    
    
    
    
    
    under_match = re.search(
        r'\b(under|below|less than|within|upto|up to|max|maximum)\s*[₹rs\.]*\s*(\d[\d,]*)',
        query_lower
    )
    if under_match:
        
        price_str = under_match.group(2).replace(",", "")
        filters["price_max"] = int(price_str)
        
        words_to_remove.append(under_match.group(0))

    
    over_match = re.search(
        r'\b(above|over|more than|greater than|min|minimum|atleast|at least)\s*[₹rs\.]*\s*(\d[\d,]*)',
        query_lower
    )
    if over_match:
        price_str = over_match.group(2).replace(",", "")
        filters["price_min"] = int(price_str)
        words_to_remove.append(over_match.group(0))

    
    between_match = re.search(
        r'\bbetween\s*[₹rs\.]*\s*(\d[\d,]*)\s*(?:and|to|-)\s*[₹rs\.]*\s*(\d[\d,]*)',
        query_lower
    )
    if between_match:
        filters["price_min"] = int(between_match.group(1).replace(",", ""))
        filters["price_max"] = int(between_match.group(2).replace(",", ""))
        words_to_remove.append(between_match.group(0))

    
    rupee_match = re.search(r'₹\s*(\d[\d,]*)', query_lower)
    if rupee_match and not under_match and not between_match:
        
        filters["price_max"] = int(rupee_match.group(1).replace(",", ""))
        words_to_remove.append(rupee_match.group(0))

    
    
    
    
    for word, price in BUDGET_WORDS.items():
        if word in query_lower:
            if filters["price_max"] is None:
                filters["price_max"] = price
            words_to_remove.append(word)
            break  

    for word, price in PREMIUM_WORDS.items():
        if word in query_lower:
            if filters["price_min"] is None:
                filters["price_min"] = price
            words_to_remove.append(word)
            break

    
    
    
    for color_phrase, color_value in sorted(COLOR_MAP.items(), key=lambda x: -len(x[0])):
        if color_phrase in query_lower:
            filters["color"] = color_value
            words_to_remove.append(color_phrase)
            break  

    
    
    for cat_word, cat_value in CATEGORY_MAP.items():
        if cat_word in query_lower:
            filters["category"] = cat_value
            
            break

    
    for gender_word, gender_value in GENDER_MAP.items():
        if gender_word in query_lower:
            filters["gender"] = gender_value
            
            break

    
    
    rating_match = re.search(
        r'(?:rated?|rating|stars?)\s*(?:above|over|more than|≥|>=|atleast)?\s*(\d+(?:\.\d+)?)',
        query_lower
    )
    if rating_match:
        filters["rating_min"] = float(rating_match.group(1))
        words_to_remove.append(rating_match.group(0))

    
    
    
    
    
    
    

    clean = query_lower
    for phrase in words_to_remove:
        clean = clean.replace(phrase, " ")

    
    
    filler_words = [
        "for", "the", "a", "an", "of", "in", "with", "that", "are",
        "is", "give", "me", "show", "find", "search", "get", "list",
        "all", "products", "product", "items", "item", "i", "want",
        "need", "looking", "look", "please", "good", "best",
        "and", "or", "some", "any", "my",
    ]
    for filler in filler_words:
        
        clean = re.sub(r'\b' + re.escape(filler) + r'\b', ' ', clean)

    
    clean = re.sub(r'\s+', ' ', clean).strip()

    
    
    if len(clean) < 2:
        clean = raw_query

    filters["clean_query"] = clean

    return filters



def filters_to_display(filters: dict) -> dict:
    """
    Returns a human-readable version of extracted filters.
    Used in the API response so the user can see what was extracted.
    """
    display = {}
    if filters["color"]:
        display["color"] = filters["color"]
    if filters["category"]:
        display["category"] = filters["category"]
    if filters["gender"]:
        display["gender"] = filters["gender"]
    if filters["price_min"] is not None:
        display["price_min"] = f"₹{filters['price_min']:,}"
    if filters["price_max"] is not None:
        display["price_max"] = f"₹{filters['price_max']:,}"
    if filters["rating_min"] is not None:
        display["rating_min"] = f"{filters['rating_min']}+ stars"
    return display





if __name__ == "__main__":
    test_queries = [
        "affordable men's black leather jacket for winter",
        "comfortable running shoes under 3000",
        "red color products",
        "give me all products above 500",
        "premium wireless headphones",
        "women's kurti below ₹1500",
        "between 1000 and 5000 furniture",
        "comfortable sofa for living room",
        "laptop with good battery",
        "blue sneakers for men rated above 4",
    ]

    print("=" * 60)
    print("NLP PARSER TEST")
    print("=" * 60)
    for q in test_queries:
        result = parse_query(q)
        print(f"\nQuery:  {q}")
        print(f"Clean:  {result['clean_query']}")
        disp = filters_to_display(result)
        if disp:
            print(f"Filters: {disp}")
        else:
            print(f"Filters: (none extracted)")
    print("\n" + "=" * 60)
