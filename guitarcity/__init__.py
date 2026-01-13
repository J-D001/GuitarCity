#import flask - from the package import class
from flask import Flask, render_template
from flask_bootstrap import Bootstrap
from flask_sqlalchemy import SQLAlchemy

db=SQLAlchemy()

#create a function that creates a web application
# a web server will run this web application
def create_app():
    app = Flask(__name__)
    app.debug=True
    app.secret_key='BetterSecretNeeded123'

    #set the app configuration data 
    app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///guitar.sqlite'

    #initialize db with flask app
    db.init_app(app)

    bootstrap = Bootstrap(app)
    
    from . import models

    with app.app_context():
        db.create_all()

    #importing modules here to avoid circular references, register blueprints of routes
    from . import views
    app.register_blueprint(views.bp)
    from . import admin
    app.register_blueprint(admin.bp) # commented out as you do not need to load the data a second time in this process. 

    @app.context_processor
    def inject_categories():
      from .models import Category
      categories = Category.query.order_by(Category.name).all()
      return dict(nav_categories=categories)

    @app.errorhandler(404) 
# inbuilt function which takes error as parameter 
    def not_found(e): 
      return render_template("404.html")

    @app.errorhandler(500)
    def internal_error(e):
      return render_template("500.html")

    return app
