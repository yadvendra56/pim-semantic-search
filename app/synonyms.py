

SYNONYMS = {
    
    "sofa":         ["couch", "settee", "loveseat", "divan"],
    "couch":        ["sofa", "settee", "loveseat"],
    "settee":       ["sofa", "couch"],
    "bed":          ["cot", "mattress", "bedframe"],
    "wardrobe":     ["closet", "almirah", "cupboard", "armoire"],
    "desk":         ["study table", "writing table", "work table"],
    "shelf":        ["bookshelf", "bookcase", "rack", "shelving"],

    
    "headphones":   ["earphones", "earbuds", "headset"],
    "earbuds":      ["earphones", "headphones", "in-ear"],
    "phone":        ["smartphone", "mobile", "handset", "cellphone"],
    "mobile":       ["smartphone", "phone", "handset"],
    "tv":           ["television", "smart tv", "led tv", "display"],
    "laptop":       ["notebook", "computer", "ultrabook"],
    "speaker":      ["bluetooth speaker", "sound system", "audio"],
    "camera":       ["dslr", "mirrorless", "digicam", "action cam"],

    
    "shoes":        ["footwear", "sneakers", "kicks"],
    "sneakers":     ["shoes", "trainers", "kicks", "athletic shoes"],
    "boots":        ["ankle boots", "chelsea boots", "footwear"],
    "sandals":      ["slippers", "flip flops", "chappal", "jandals"],
    "heels":        ["pumps", "stilettos", "wedges", "high heels"],

    
    "jacket":       ["coat", "blazer", "outerwear", "windbreaker"],
    "shirt":        ["top", "blouse", "tee", "polo"],
    "jeans":        ["denim", "trousers", "pants", "chinos"],
    "kurti":        ["kurta", "ethnic top", "indian top"],
    "saree":        ["sari", "silk saree", "cotton saree"],
    "dress":        ["frock", "gown", "outfit", "attire"],
    "hoodie":       ["sweatshirt", "pullover", "fleece"],

    
    "bag":          ["handbag", "purse", "tote", "satchel"],
    "backpack":     ["rucksack", "bag", "daypack", "knapsack"],
    "wallet":       ["purse", "billfold", "cardholder"],
    "sunglasses":   ["shades", "glasses", "eyewear", "spectacles"],
    "watch":        ["timepiece", "wristwatch", "smartwatch"],
    "belt":         ["strap", "band", "waistband"],

    
    "comfortable":  ["ergonomic", "cushioned", "cozy", "padded", "soft"],
    "affordable":   ["budget", "cheap", "economical", "value", "inexpensive"],
    "premium":      ["luxury", "high-end", "exclusive", "superior", "elite"],
    "wireless":     ["bluetooth", "cordless", "wifi", "untethered"],
    "waterproof":   ["water resistant", "weatherproof", "splash proof"],
    "lightweight":  ["light", "portable", "featherweight", "compact"],
}


def expand_query(query: str) -> str:
    
    words = query.lower().split()
    additions = []  

    
    for word in words:
        
        clean_word = word.strip(".,!?;:'\"")

        if clean_word in SYNONYMS:
            
            synonyms_to_add = SYNONYMS[clean_word][:3]
            additions.extend(synonyms_to_add)

    if additions:
        
        seen = set(words)
        unique_additions = [s for s in additions if s not in seen]
        expanded = query + " " + " ".join(unique_additions)
        return expanded.strip()

   
    return query


def get_synonyms_for_word(word: str) -> list:
   
    return SYNONYMS.get(word.lower().strip(), [])



if __name__ == "__main__":
    tests = [
        "comfortable sofa for living room",
        "wireless headphones",
        "affordable shoes for running",
        "premium leather jacket",
        "laptop bag for travel",
    ]

    print("=" * 60)
    print("SYNONYM EXPANSION TEST")
    print("=" * 60)
    for q in tests:
        expanded = expand_query(q)
        print(f"\nOriginal: {q}")
        print(f"Expanded: {expanded}")