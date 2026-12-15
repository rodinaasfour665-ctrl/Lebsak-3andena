
import re

from src.category_normalization import category_key, normalize_category
from src.runtime import serialized


# Explicit fashion category aliases

CATEGORY_ALIASES = {

    "Dress": [
        "dress", "dresses", "gown", "ball gown",
        "evening gown"
    ],

    "T-shirt": [
        "t-shirt", "tshirt", "t shirt", "tee"
    ],

    "Shirt": [
        "shirt", "shirts"
    ],

    "Blazer": [
        "blazer", "blazers"
    ],

    "Jacket": [
        "jacket", "jackets"
    ],

    "Trousers": [
        "trousers", "pants"
    ],

    "Skirt": [
        "skirt", "skirts"
    ],

    "Hoodie": [
        "hoodie", "hoodies"
    ],

    "Blouse": [
        "blouse", "blouses"
    ],

    "Sweater": [
        "sweater", "sweaters", "pullover"
    ],

    "Jeans": [
        "jeans"
    ],

    "Sneakers": [
        "sneakers", "trainers"
    ],

    "Socks": [
        "sock", "socks"
    ],

    "Shorts": [
        "shorts"
    ],

    "Coat": [
        "coat", "coats"
    ]
}


def extract_text_categories(text):

    text = str(text or "").casefold()

    alias_map = {
        alias: category
        for category, aliases in CATEGORY_ALIASES.items()
        for alias in aliases
    }

    aliases = sorted(
        alias_map,
        key=len,
        reverse=True
    )

    pattern = (
        r"(?<!\w)(?:"
        + "|".join(re.escape(a) for a in aliases)
        + r")(?!\w)"
    )

    matches = re.finditer(pattern, text)

    return sorted({
        alias_map[m.group()]
        for m in matches
    })


@serialized
def check_product_consistency(
    image,
    product_name,
    product_type,
    description,
    recognition=None
):

    confirmed_type = normalize_category(product_type) if category_key(product_type) else ""

    # Get the visual category independently

    if recognition is None:
        from src.product_recognition import recognize_product
        recognition = recognize_product(
            image,
            top_k=3
        )

    detected_type = recognition["suggested_type"]

    visual_categories = [
        item["product_type"]
        for item in recognition["top_categories"]
    ]

    name_categories = extract_text_categories(
        product_name
    )

    description_categories = extract_text_categories(
        description
    )

    warnings = []
    notes = []

    # Check 1 — Category confirmation

    if not confirmed_type:

        warnings.append(
            "Product category must be confirmed."
        )

    elif confirmed_type != detected_type:

        warnings.append(
            f"Image suggests '{detected_type}', "
            f"but selected category is '{confirmed_type}'."
        )

    # Check 2 — Product name

    if (
        confirmed_type
        and name_categories
        and confirmed_type not in name_categories
    ):

        warnings.append(
            f"Product name mentions {name_categories}, "
            f"but selected category is '{confirmed_type}'."
        )

    # Check 3 — Product description

    if (
        confirmed_type
        and description_categories
        and confirmed_type not in description_categories
    ):

        warnings.append(
            f"Description mentions "
            f"{description_categories}, "
            f"but selected category is "
            f"'{confirmed_type}'."
        )

    # Multiple product types may indicate ambiguity

    if len(name_categories) > 1:

        warnings.append(
            "Product name mentions multiple categories."
        )

    if len(description_categories) > 1:

        warnings.append(
            "Description mentions multiple categories. "
            "Please review."
        )

    # No explicit category keyword does not prove a match

    if not name_categories and not description_categories:

        notes.append(
            "No explicit category keyword found in text. "
            "Semantic consistency has not been verified."
        )

    status = (
        "REVIEW_REQUIRED"
        if warnings
        else "NO_CONFLICT_DETECTED"
    )

    return {

        "detected_image_type": detected_type,

        "confirmed_product_type": confirmed_type,

        "visual_top3": visual_categories,

        "name_categories": name_categories,

        "description_categories": description_categories,

        "status": status,

        "warnings": warnings,

        "notes": notes,

        "can_continue": bool(confirmed_type) and not warnings,

        "method": "Visual classification + category keyword rules"
    }


# Preserve one canonical module for legacy bare imports.
if __name__ == "product_consistency":
    import importlib
    import sys
    sys.modules[__name__] = importlib.import_module("src.product_consistency")
