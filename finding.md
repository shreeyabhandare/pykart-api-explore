Day 7 findings
Name: Mentor:
Part 1: Requests and responses
#
Method
URL
Status code
What came back (one line)
1
GET
/products
200
Displays all products

2
GET
/products?category=fashion
200
Displays product in fashion category

3
GET
/products/P103
200
Display product P103

4
GET
/products/p103
200
Lowercase also works



5
GET
/products/P999
404
Product not found

6
GET
/price-table/P103?qty=3
200
Display price for 3 tables

7
GET
/price-table/P103?qty=three
422
Quantity must be a vaild integer

8
POST
/products/P106
201
Product added succesfully

9
POST
/products/P106 (again)
400
Product already exist

10
POST
/products/P107
400
Required fields are missing

11
PUT
/products/P103 (full body)
200
Product replace successfully

12
PUT
/products/P103 (price only)
400
Reqired files are missing

13
PATCH
/products/P101
200
Product price updated

14
DELETE
/products/P106
200
Product deleted successfully

15
DELETE
/products/P106 (again)
404
Product not found because it was deleted

In request 2, is category=fashion a path parameter or a query parameter? How can you tell?
Requests 8 and 9 send exactly the same thing. Why are the status codes different?
Requests 12 and 13 both send only a price. Why does one fail and the other work?
Request 7 gives 422 and request 10 gives 400. Both are client mistakes. What's the difference between them?
What changed when you ran request 1 again after request 13?


Part 2: Inside a request and a response
1. In the Curl box of a POST request, write down the method, URL, one header and the body.
- Method: POST
- URL: "http://127.0.0.1:8000/products/P108"
- Header: "Content-Type: application/json"
- Body:
{
  "name": "Gel Pen",
  "category": "Stationery",
  "price": 49,
  "stock": 100
}

2. What is the first line of the curl -i output? What are its three parts?
First line: "HTTP/1.1 200 OK"
Its three parts are:
- HTTP version: HTTP/1.1
- Status code: 200
- Status message: OK

3. What is the content-type of the response? What does it tell the client?
The content-type is "application/json". It tells the client that the response data is in JSON format.

4. What status code did DELETE /products give, and why?
It returned 405 Method Not Allowed because DELETE is supported on "/products/{product_id}", not directly on "/products".

5. Copy one line from the server's log and point out the method, path and status code.
Example: "GET /products/P103 HTTP/1.1 200 OK"
- Method: GET
- Path: /products/P103
- Status code: 200

6. In the browser's Network tab, what is the Request Method and Status Code of /products/P103?
- Request Method: GET
- Status Code: 200 OK

7. /products/P999 and /productz are both 404. Who wrote each message, and why are they different?
- "/products/P999": Our application generated the message ""Product not found"" because the route exists, but the product ID does not.
- "/productz": FastAPI generated the message ""Not Found"" because the requested route does not exist.

Part 3: Exploring FastAPI
1. What does "--reload" do?
It automatically restarts the server whenever we make changes to the Python code. It is useful during development.

2. What is the difference between "/docs" and "/redoc"?
Both display API documentation.
- "/docs" provides interactive documentation using Swagger UI, where we can test API endpoints.
- "/redoc" displays API documentation in a more organised and readable format.

3. What is "/openapi.json", and how is it related to "/docs"?
"/openapi.json" contains the API specification in JSON format. It describes endpoints, methods, parameters and responses. Swagger UI at "/docs" uses this specification to display the interactive documentation.

4. How does FastAPI decide whether a function parameter is a path parameter or a query parameter?
If a parameter is present in the URL path, FastAPI treats it as a path parameter. Other simple parameters are treated as query parameters by default.

5. What happens if a query parameter has no default value and the URL doesn't include it?
FastAPI treats it as a required parameter and returns a 422 Unprocessable Entity error if it is missing.

6. Write one thing you found in the FastAPI documentation that we didn't cover in class.
I learned that FastAPI automatically generates interactive API documentation using OpenAPI and provides both Swagger UI and ReDoc without requiring us to create them manually.