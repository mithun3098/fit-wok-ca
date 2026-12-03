from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import os
import json
class Myserver(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/menu":
                self.send_response(200)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                with open("menu.json","r") as file:
                     dishes = json.load(file)
                     html = "<h1>Menu</h1>"
                     for dish in dishes:
                          html += f"<p>{dish['name']} - ${dish['price']} - {dish['calories']} cal</p>"
                self.wfile.write(html.encode())
        elif self.path == "/order":
             self.send_response(200)
             self.send_header("Content-type", "text/html")
             self.end_headers()
             with open("menu.json","r") as file:
                  dishes = json.load(file)
             html = "<h1>Order</h1>"
             html += '<form action= "/order" method="post">'
             html += 'Name: <input name="customer_name"><br>'
             html += 'Phone: <input name="phone"><br>'
             html += 'Dish: <select name="dish">'
             for dish in dishes:
                  html += f'<option value="{dish["name"]}">{dish["name"]} - ${dish["price"]}</option>'
             html += '</select><br>'
             html += 'Quantity: <input type="number" name="quantity" value="1"><br>'
             html += '<input type="radio" name="order_type" value="pickup"> Pickup '
             html += '<input type="radio" name="order_type" value="delivery"> Delivery<br>'
             html += 'Address: <input name="address"><br>'
             html += '<button>Place Order</button>'
             html += '</form>'
             self.wfile.write(html.encode())
        else:
            self.send_response(200)
            self.send_header("Content-type","text/html")
            self.end_headers()
            with open("index.html", "rb") as file:
                self.wfile.write(file.read())

    def do_POST(self):
        if self.path == "/order":
            length = int(self.headers["Content-Length"])
            body = self.rfile.read(length).decode()
            data = parse_qs(body)
            name = data["customer_name"][0]
            phone = data["phone"][0]
            dish = data["dish"][0]
            quantity = int(data["quantity"][0])
            order_type = data["order_type"][0]
            address = data.get("address", [""])[0]

            with open("menu.json", "r") as f:
                menu = json.load(f)
            price = 0
            for item in menu:
                if item["name"] == dish:
                    price = item["price"]
            total = price * quantity

            order = {
                "name": name,
                "phone": phone,
                "dish": dish,
                "quantity": quantity,
                "order_type": order_type,
                "address": address,
                "total": total,
            }

            if os.path.exists("orders.json"):
                with open("orders.json", "r") as f:
                    orders = json.load(f)
            else:
                orders = []
            orders.append(order)
            with open("orders.json", "w") as f:
                json.dump(orders, f, indent=2)

            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(
                f"Thank you, {name}! Your order: {quantity} x {dish} - "
                f"Total: ${total:.2f}".encode()
            )

server=HTTPServer(("localhost", 8001), Myserver)
server.serve_forever()