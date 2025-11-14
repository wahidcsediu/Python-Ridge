crm_project/
│
├── app.py
├── config.py
├── models.py
├── requirements.txt
├── static/
│   ├── css/
│   │   └── styles.css
│   └── js/
│       └── scripts.js
├── templates/
│   ├── base.html
│   ├── admin_dashboard.html
│   ├── agent_dashboard.html
│   ├── customer_form.html
│   ├── product_form.html
│   ├── agent_form.html
│   └── status_form.html
└── README.md

---

# app.py
from flask import Flask, render_template, request, redirect, url_for
from config import Config
from models import db, Customer, Product, Agent, Status

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

@app.before_first_request
def create_tables():
    db.create_all()
    if not Status.query.first():
        for s in ['Lead', 'Prospect', 'Customer']:
            db.session.add(Status(name=s))
        db.session.commit()

@app.route('/admin')
def admin_dashboard():
    customers = Customer.query.all()
    agents = Agent.query.all()
    products = Product.query.all()
    return render_template('admin_dashboard.html', customers=customers, agents=agents, products=products)

@app.route('/agent/<int:agent_id>')
def agent_dashboard(agent_id):
    agent = Agent.query.get_or_404(agent_id)
    return render_template('agent_dashboard.html', agent=agent)

@app.route('/customer/add', methods=['GET', 'POST'])
def add_customer():
    if request.method == 'POST':
        customer = Customer(
            name=request.form['name'],
            phone=request.form['phone'],
            project_id=request.form['project_id'],
            product_id=request.form['product_id'],
            agent_id=request.form['agent_id'],
            status_id=request.form['status_id']
        )
        db.session.add(customer)
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    agents = Agent.query.all()
    statuses = Status.query.all()
    products = Product.query.all()
    return render_template('customer_form.html', agents=agents, statuses=statuses, products=products)

if __name__ == '__main__':
    app.run(debug=True)

---

# config.py
import os
basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = 'your-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'crm.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

---

# models.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    project_id = db.Column(db.Integer)
    product_id = db.Column(db.Integer)
    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'))
    status_id = db.Column(db.Integer, db.ForeignKey('status.id'))

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer)
    name = db.Column(db.String(100))
    size = db.Column(db.String(50))
    min_value = db.Column(db.Float)
    asking_value = db.Column(db.Float)
    apt_no = db.Column(db.String(20))
    parking_no = db.Column(db.String(20))

class Agent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    address = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    designation = db.Column(db.String(50))
    customers = db.relationship('Customer', backref='agent', lazy=True)

class Status(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    customers = db.relationship('Customer', backref='status', lazy=True)

---

# requirements.txt
Flask==2.3.2
Flask-SQLAlchemy==3.0.5
Flask-WTF==1.1.1
WTForms==3.0.1

---

# templates/base.html
<!DOCTYPE html>
<html>
<head>
    <title>CRM</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/styles.css') }}">
</head>
<body>
    <header>
        <h1>CRM System</h1>
        <nav>
            <a href="{{ url_for('admin_dashboard') }}">Admin Dashboard</a>
        </nav>
    </header>
    <main>
        {% block content %}{% endblock %}
    </main>
</body>
</html>

---

# templates/admin_dashboard.html
{% extends "base.html" %}
{% block content %}
<h2>Admin Dashboard</h2>

<h3>Customers</h3>
<table border="1">
    <tr><th>ID</th><th>Name</th><th>Phone</th><th>Agent</th><th>Status</th></tr>
    {% for c in customers %}
    <tr>
        <td>{{ c.id }}</td>
        <td>{{ c.name }}</td>
        <td>{{ c.phone }}</td>
        <td>{{ c.agent.name if c.agent else '' }}</td>
        <td>{{ c.status.name if c.status else '' }}</td>
    </tr>
    {% endfor %}
</table>

<a href="{{ url_for('add_customer') }}">Add Customer</a>
{% endblock %}

---

# static/css/styles.css
body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
}
header {
    background: #007bff;
    color: white;
    padding: 10px;
}
main {
    padding: 20px;
}
