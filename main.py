"""
PyKart API - Day 7: requests, responses and status codes.

Part 1 and 2: explore the endpoints that are already here.
Part 4: build the 3 new endpoints marked TODO at the bottom.

Run:  python -m uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, HTTPException

app = FastAPI(title="PyKart API")

products = {
    "P101": {"name": "Smartphone X1", "category": "Mobiles", "price": 14999, "stock": 10},
    "P102": {"name": "Wireless Earbuds", "category": "Mobiles", "price": 1999, "stock": 4},
    "P103": {"name": "Cotton T-Shirt", "category": "Fashion", "price": 499, "stock": 40},
    "P104": {"name": "Running Shoes", "category": "Fashion", "price": 2499, "stock": 0},
    "P105": {"name": "Python Basics Book", "category": "Books", "price": 399, "stock": 15},
}

# Product ID -> quantity in the customer's cart
cart = {}

REQUIRED_FIELDS = ["name", "category", "price", "stock"]


def missing_fields(product):
    missing = []
    for field in REQUIRED_FIELDS:
        if field not in product:
            missing.append(field)
    return missing


@app.get("/")
def home():
    return {"message": "Welcome to PyKart API. Open /docs to explore."}


# GET: read all products, or only one category with ?category=
@app.get("/products")
def list_products(category: str = ""):
    if category == "":
        return products
    result = {}
    for product_id, product in products.items():
        if product["category"].lower() == category.lower():
            result[product_id] = product
    return result


# GET: read one product (path parameter)
@app.get("/products/{product_id}")
def get_product(product_id: str):
    product_id = product_id.upper()
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    return products[product_id]


# GET with a number in the query: /price-table/P103?qty=3
@app.get("/price-table/{product_id}")
def price_table(product_id: str, qty: int = 3):
    product_id = product_id.upper()
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    price = products[product_id]["price"]
    table = {}
    for n in range(1, qty + 1):
        table[n] = price * n
    return {"product": products[product_id]["name"], "prices": table}


# POST: create a new product. The product comes in the request body as JSON.
@app.post("/products/{product_id}", status_code=201)
def add_product(product_id: str, product: dict):
    product_id = product_id.upper()
    if product_id in products:
        raise HTTPException(status_code=400, detail="Product already exists")
    missing = missing_fields(product)
    if len(missing) > 0:
        raise HTTPException(status_code=400, detail="Missing: " + ", ".join(missing))
    products[product_id] = product
    return {"message": "Product added", "product": product}


# PUT: replace the WHOLE product, so every field must be sent
@app.put("/products/{product_id}")
def replace_product(product_id: str, product: dict):
    product_id = product_id.upper()
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    missing = missing_fields(product)
    if len(missing) > 0:
        raise HTTPException(status_code=400, detail="Missing: " + ", ".join(missing))
    products[product_id] = product
    return {"message": "Product replaced", "product": product}


# PATCH: change only the fields that are sent
@app.patch("/products/{product_id}")
def update_product(product_id: str, changes: dict):
    product_id = product_id.upper()
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    for field, value in changes.items():
        if field in REQUIRED_FIELDS:
            products[product_id][field] = value
    return {"message": "Product updated", "product": products[product_id]}


# DELETE: remove a product
@app.delete("/products/{product_id}")
def delete_product(product_id: str):
    product_id = product_id.upper()
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    removed = products.pop(product_id)
    return {"message": "Product deleted", "product": removed}


# ---------------------------------------------------------------
# Part 4: build these endpoints. Read the README for the exact rules.
# ---------------------------------------------------------------

# TODO 1: GET /categories
#   Return every category once, sorted A to Z: {"categories": ["Books", "Fashion", "Mobiles"]}


# TODO 2: GET /search?q=...
#   Return the products whose NAME contains q, ignoring capital letters:
#   {"results": {"P103": {...}}}
#   If nothing matches, send status 404 with detail "No products found".


# TODO 3a: GET /cart
#   Return the cart: {"cart": {...}}

# TODO 3b: POST /cart/{product_id}?quantity=...
#   Add a product to the cart. quantity is a query parameter (default 1).
#   - Unknown product: 404, detail "Product not found"
#   - Quantity less than 1: 400, detail "Quantity must be at least 1"
#   - Not enough stock (count what's already in the cart): 400, detail "Only N left in stock"
#   - Success: status 201 and {"message": "Added to cart", "cart": {...}}


@app.get("/categories")
def get_categories():
    categories = []

    for product in products.values():
        if product["category"] not in categories:
            categories.append(product["category"])

    categories.sort()
    return {"categories": categories}

@app.get("/search")
def search_products(q: str):
    results = {}

    for product_id, product in products.items():
        if q.lower() in product["name"].lower():
            results[product_id] = product

    if len(results) == 0:
        raise HTTPException(status_code=404, detail="No products found")

    return {"results": results }

@app.get("/cart")
def get_cart():
    return {"cart": cart}

@app.post("/cart/{product_id}", status_code=201)
def add_to_cart(product_id: str, quantity: int = 1):
    product_id = product_id.upper()

    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")

    if quantity < 1:
        raise HTTPException(status_code=400, detail="Quantity must be at least 1")

    available = products[product_id]["stock"] - cart.get(product_id, 0)

    if quantity > available:
        raise HTTPException(status_code=400, detail=f"Only {available} left in stock")

    cart[product_id] = cart.get(product_id, 0) + quantity

    return {"message": "Added to cart", "cart": cart}