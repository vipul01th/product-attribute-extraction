"""
lexicon.py
Controlled vocabulary for the product-attribute extraction pipeline.
Each attribute maps canonical labels to the phrases used to describe them
in text (e.g. "V-Neck" <- "v neckline", "v-neck", "v neck").
"""

ATTRIBUTES = [
    "Silhouette", "Fabric", "Neckline", "Sleeve",
    "Length", "Embellishment", "Color", "Category",
]

LEXICON = {
    "Silhouette": {
        "A-line": ["a line", "a-line"],
        "Ball Gown": ["ball gown"],
        "Sheath": ["sheath"],
        "Mermaid": ["mermaid"],
        "Fit and Flare": ["fit and flare", "fit-and-flare"],
        "Empire": ["empire waist", "empire"],
        "Trumpet": ["trumpet"],
    },
    "Fabric": {
        "Chiffon": ["chiffon"],
        "Satin": ["satin"],
        "Lace": ["lace"],
        "Tulle": ["tulle"],
        "Velvet": ["velvet"],
        "Jersey": ["jersey", "stretch jersey"],
        "Sequin": ["sequin", "sequined", "sparkly sequin"],
        "Silk": ["silk"],
        "Organza": ["organza"],
        "Crepe": ["crepe"],
        "Glitter": ["glitter"],
    },
    "Neckline": {
        "V-Neck": ["v neckline", "v-neck", "v neck"],
        "Sweetheart": ["sweetheart neckline", "sweetheart"],
        "Off-Shoulder": ["off shoulder", "off-shoulder"],
        "One-Shoulder": ["one shoulder", "one-shoulder"],
        "Square": ["square neckline", "square neck"],
        "Illusion": ["illusion neckline", "illusion"],
        "Halter": ["halter neckline", "halter"],
        "Boat Neck": ["boat neckline", "boat neck"],
        "Strapless": ["strapless"],
        "Scoop": ["scoop neckline", "scoop neck"],
    },
    "Sleeve": {
        "Long Sleeves": ["long sleeves", "long sleeve"],
        "Cap Sleeves": ["cap sleeves", "cap sleeve"],
        "Puff Sleeves": ["puff sleeves", "puff sleeve"],
        "Sleeveless": ["sleeveless"],
        "Short Sleeves": ["short sleeves", "short sleeve"],
        "Bell Sleeves": ["bell sleeves", "bell sleeve"],
        "Strapless": ["strapless"],
    },
    "Length": {
        "Floor Length": ["floor length", "floor-length"],
        "Mini": ["short cocktail", "mini length", "mini"],
        "Knee Length": ["knee length", "knee-length"],
        "Tea Length": ["tea length", "tea-length"],
        "Ankle Length": ["ankle length", "ankle-length"],
        "Sweep Train": ["sweep train"],
    },
    "Embellishment": {
        "Beaded": ["beaded", "beading"],
        "Sequined": ["sequin", "sequined"],
        "Embroidered": ["embroidery", "embroidered"],
        "Feather Trim": ["feather trim", "feathers"],
        "Pleated": ["pleated", "pleats"],
        "Ruched": ["ruched", "ruching"],
        "Lace Appliqué": ["lace applique", "lace appliqué"],
        "Glitter": ["glitter"],
        "Corset": ["corset bodice", "corset"],
        "Draped": ["draped"],
        "Scalloped": ["scalloped hem", "scalloped"],
    },
    "Color": {
        "Sage": ["sage"],
        "Dusty Blue": ["dusty blue"],
        "Royal Navy": ["royal navy", "navy"],
        "Ivory": ["ivory"],
        "Black": ["black"],
        "Red": ["red"],
        "Emerald": ["emerald"],
        "Blush": ["blush"],
        "Burgundy": ["burgundy"],
        "Gold": ["gold"],
        "Silver": ["silver"],
        "Champagne": ["champagne"],
    },
    "Category": {
        "Bridesmaid Dress": ["bridesmaid dress", "bridesmaid"],
        "Prom Gown": ["prom gown", "prom dress"],
        "Wedding Dress": ["wedding dress", "bridal gown"],
        "Cocktail Dress": ["cocktail dress"],
        "Evening Gown": ["evening gown"],
        "Formal Dress": ["formal dress"],
    },
}


def flat_synonym_index():
    """Return {surface_form: (attribute, canonical_label)}."""
    index = {}
    for attr, labels in LEXICON.items():
        for canon, surface_forms in labels.items():
            for s in surface_forms:
                index.setdefault(s, []).append((attr, canon))
    return index