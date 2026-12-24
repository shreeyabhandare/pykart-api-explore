"""
PyKart checker for Part 4.

Run it with:   python check.py
It tests the 3 endpoints you build and tells you what still needs work.
You don't need to start the server first, and you don't need to edit this file.
"""
import sys

try:
    from fastapi.testclient import TestClient
except ImportError:
    print("FastAPI is not installed in this environment.")
    print("Activate your virtual environment and run:  pip install -r requirements.txt")
    sys.exit(1)

try:
    from main import app
except Exception as error:
    print("main.py could not be loaded, so nothing can be checked.")
    print("Python says:", type(error).__name__, "-", error)
    print("Fix that error first (look at the line number it mentions), then run this again.")
    sys.exit(1)

client = TestClient(app, raise_server_exceptions=False)

# (task, what is checked, method, url, expected status, expected JSON keys or None, hint)
CHECKS = [
    (1, "GET /categories lists each category once, sorted", "GET", "/categories", 200,
     {"categories": ["Books", "Fashion", "Mobiles"]},
     "Loop over products.values(), add each category to a set, return sorted(...)."),

    (2, "Search ignores capital letters", "GET", "/search?q=SHIRT", 200,
     {"results": lambda r: isinstance(r, dict) and list(r) == ["P103"]},
     "Compare in lower case: q.lower() in product['name'].lower()."),
    (2, "Search matches part of a name", "GET", "/search?q=phone", 200,
     {"results": lambda r: isinstance(r, dict) and list(r) == ["P101"]},
     "'phone' is inside 'Smartphone X1'. Use the in operator on the name."),
    (2, "No match gives 404", "GET", "/search?q=xyz", 404,
     {"detail": "No products found"},
     "If results is empty, raise HTTPException(status_code=404, detail=\"No products found\")."),

    (3, "GET /cart starts empty", "GET", "/cart", 200,
     {"cart": {}},
     "Return {\"cart\": cart}."),
    (3, "Adding 2 T-shirts gives 201", "POST", "/cart/P103?quantity=2", 201,
     {"cart": {"P103": 2}},
     "Use @app.post(\"/cart/{product_id}\", status_code=201) and store cart[product_id] = quantity."),
    (3, "Unknown product gives 404", "POST", "/cart/P999?quantity=1", 404,
     {"detail": "Product not found"},
     "Check product_id in products first."),
    (3, "Quantity 0 gives 400", "POST", "/cart/P103?quantity=0", 400,
     {"detail": "Quantity must be at least 1"},
     "Check quantity < 1 and raise a 400."),
    (3, "More than the stock gives 400", "POST", "/cart/P102?quantity=5", 400,
     {"detail": "Only 4 left in stock"},
     "Earbuds have stock 4. Compare quantity with products[product_id]['stock']."),
    (3, "Adding the same product again adds up", "POST", "/cart/P102?quantity=3", 201,
     {"cart": {"P103": 2, "P102": 3}},
     "Earbuds: stock 4, none in the cart yet, so 3 is fine."),
    (3, "Stock counts what's already in the cart", "POST", "/cart/P102?quantity=2", 400,
     {"detail": "Only 1 left in stock"},
     "3 earbuds are already in the cart, so only 1 more fits. Use cart.get(product_id, 0)."),
    (3, "Lowercase product ID works", "POST", "/cart/p105?quantity=1", 201,
     {"cart": {"P103": 2, "P102": 3, "P105": 1}},
     "Clean the ID with .upper() before using it."),
]


def check(method, url, status, expected):
    response = client.request(method, url)
    if response.status_code == 404 and response.json().get("detail") == "Not Found":
        return False, "this endpoint doesn't exist yet (FastAPI says Not Found)"
    if response.status_code == 405:
        return False, "the URL exists but not with " + method + ". Check the @app.____ line"
    if response.status_code == 500:
        return False, "the endpoint crashed (500). Read the error in the terminal running the server"
    if response.status_code != status:
        return False, "expected status " + str(status) + ", got " + str(response.status_code)
    data = response.json()
    for key, value in expected.items():
        if callable(value):
            if not value(data.get(key)):
                return False, key + " is " + repr(data.get(key))
        elif data.get(key) != value:
            return False, "expected " + key + " = " + repr(value) + ", got " + repr(data.get(key))
    return True, ""


passed = 0
print()
print("PyKart Part 4 checker")
print("=" * 64)
for task, title, method, url, status, expected, hint in CHECKS:
    ok, problem = check(method, url, status, expected)
    label = "Task " + str(task)
    if ok:
        passed += 1
        print(label, " PASS  ", title)
    else:
        print(label, " FAIL  ", title)
        print("               Problem:", problem)
        print("               Hint:   ", hint)
print("=" * 64)
print(passed, "of", len(CHECKS), "checks passed.")
if passed == len(CHECKS):
    print("Everything works. Take a screenshot of this for your mentor!")
print()