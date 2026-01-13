from datetime import datetime, timezone
from . import db

class Category(db.Model):
    __tablename__='categories'
    id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String(64), unique=True)
    description = db.Column(db.String(500), nullable=False)
    image = db.Column(db.String(60), nullable=False, default = 'defaultcity.jpg')
    slug = db.Column(db.String(64), unique=True, nullable=False)
    product = db.relationship('Product', backref='Category', cascade="all, delete-orphan")

    def __repr__(self):
        str = "Id: {}, Name: {}, Description: {}, Image: {}, slug: {}\n" 
        str =str.format( self.id, self.name, self.description, self.image, self.slug)
        return str

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), primary_key=True)
    product_id = db.Column(db.String, db.ForeignKey('products.id'), primary_key=True)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    product = db.relationship('Product')
    
    @property
    def subtotal(self):
        return self.product.price * self.quantity

orderdetails = db.Table('orderdetails', 
    db.Column('order_id', db.Integer,db.ForeignKey('orders.id'), nullable=False),
    db.Column('product_id',db.Integer,db.ForeignKey('products.id'),nullable=False),
    db.PrimaryKeyConstraint('order_id', 'product_id') )

class Product(db.Model):
    __tablename__='products'
    id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String(100),nullable=False)
    nickname = db.Column(db.String(64),nullable=False)
    brand = db.Column(db.String(64),nullable=False)
    description = db.Column(db.String(500), nullable=False)
    image = db.Column(db.String(60), nullable=False)
    price = db.Column(db.Float, nullable=False)
    on_sale = db.Column(db.Boolean, nullable=False)
    sale_reduction = db.Column(db.Float, nullable=True)
    is_new = db.Column(db.Boolean, nullable=False)
    stock = db.Column(db.Integer, nullable=False)
    features = db.Column(db.Text)
    category_id = db.Column(db.String, db.ForeignKey('categories.id'))
    category = db.relationship('Category', backref='products')

    def __repr__(self):
        str = "Id: {}, Name: {}, nickname: {}, brand {}, Description: {}, Image: {}, Price: {}, on_sale: {}, sale_reduction: {}, is_new: {}, stock: {}, features: {}\n" 
        str =str.format( self.id, self.name, self.nickname, self.brand, self.description, self.image, self.price, self.on_sale, self. sale_reduction, self.is_new, self.stock, self.features, self.category_id)
        return str

class Order(db.Model):
    __tablename__='orders'
    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.Boolean, default=False)
    firstname = db.Column(db.String(64))
    surname = db.Column(db.String(64))
    email = db.Column(db.String(128))
    phone = db.Column(db.String(32))
    ship_address_street = db.Column(db.String(64))
    ship_address_city = db.Column(db.String(64))
    ship_address_state = db.Column(db.String(64))
    ship_address_postcode = db.Column(db.String(64))
    ship_address_country = db.Column(db.String(64))
    bill_address_street = db.Column(db.String(64))
    bill_address_city = db.Column(db.String(64))
    bill_address_state = db.Column(db.String(64))
    bill_address_postcode = db.Column(db.String(64))
    bill_address_country = db.Column(db.String(64))
    payment_cc = db.Column(db.String(64)) #This should be encrypted for storage if we are going to keep the data - for now we will just add 
    payment_name = db.Column(db.String(64))
    expiry_date = db.Column(db.String(64)) #This should be encrypted for storage if we are going to keep the data - for now we will just add 
    cvv = db.Column(db.String(64)) #This should be encrypted for storage if we are going to keep the data - for now we will just add 
    totalcost = db.Column(db.Float)
    date = db.Column(db.DateTime)
    items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan')
    products = db.relationship("Product", secondary=orderdetails, backref="orders")
    
    def __repr__(self):
        str = "id: {}, Status: {}, Firstname: {}, Surname: {}, Email: {}, Phone: {}, Ship_address_street: {}, Ship_address_city: {}, Ship_address_state: {}, Ship_address_country: {}, Bill_address_street: {}, Bill_address_city: {}, Bill_address_state: {}, Bill_address_postcode: {}, Bill_address_country: {} Payment_cc: {}, Payment_name: {}, Expiry_date: {} Cvv: {}, {}Date: {}, Items: {}, Products: {}, Total Cost: {}\n" 
        str =str.format(self.id, self.status,self.firstname,self.surname, self.email, self.phone, self.ship_address_street, self.ship_address_city, self.ship_address_state, self.ship_address_postcode, self.ship_address_country, self.bill_address_street, self.bill_address_city, self.bill_address_state, self.bill_address_postcode, self.bill_address_country, self.payment_cc, self.payment_name, self.expiry_date, self.cvv, self.date, self.items, self.products, self.totalcost)
        return str

class Subscription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False, unique=True)
    subscribed_on = db.Column(db.DateTime, default=datetime.now(timezone.utc))
