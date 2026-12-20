
from flask import Flask, request, render_template_string
from calculator import add, subtract, multiply, divide

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Arumugam Calculator</title>
    <style>
        body {
            font-family: Arial;
            background: #eef2f7;
            text-align: center;
            padding: 50px;
        }
        .container {
            background: white;
            padding: 30px;
            max-width: 400px;
            margin: auto;
            border-radius: 12px;
        }
        input, select, button {
            padding: 12px;
            margin: 8px;
            width: 85%;
        }
        button {
            background: #2563eb;
            color: white;
            border: none;
            cursor: pointer;
        }
        .result {
            font-size: 22px;
            color: green;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Arumugam Calculator</h1>
        <form method="POST">
            <input type="number" step="any" name="a"
                   placeholder="First number" required>
            <select name="operation">
                <option value="add">Addition (+)</option>
                <option value="subtract">Subtraction (-)</option>
                <option value="multiply">Multiplication (*)</option>
                <option value="divide">Division (/)</option>
            </select>
            <input type="number" step="any" name="b"
                   placeholder="Second number" required>
            <button type="submit">Calculate</button>
        </form>
        {% if result is not none %}
            <p class="result">Result: {{ result }}</p>
        {% endif %}
        {% if error %}
            <p style="color:red">{{ error }}</p>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    error = None

    if request.method == "POST":
        try:
            a = float(request.form["a"])
            b = float(request.form["b"])
            operation = request.form["operation"]

            if operation == "add":
                result = add(a, b)
            elif operation == "subtract":
                result = subtract(a, b)
            elif operation == "multiply":
                result = multiply(a, b)
            elif operation == "divide":
                result = divide(a, b)
            else:
                error = "Invalid operation"

        except ValueError as e:
            if str(e) == "Cannot divide by zero":
                error = "Cannot divide by zero"
            else:
                error = "Please enter valid numbers"

    return render_template_string(
        HTML, result=result, error=error
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

