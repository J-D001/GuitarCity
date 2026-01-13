from flask import Blueprint, jsonify, render_template, url_for, request, session, flash, redirect, abort
from .models import Category, Product, Order, OrderItem, Subscription
from datetime import datetime, timezone
from .forms import CheckoutForm
from sqlalchemy.sql.expression import func
from . import db
import random

bp = Blueprint('main', __name__)

@bp.app_context_processor
def inject_counts():
    # Wishlist count from session
    wishlist_count = len(session.get('wishlist', []))

    # Cart count from Order model
    cart_count = 0
    order_id = session.get('order_id')
    if order_id:
        order = Order.query.get(order_id)
        if order and order.items:
            cart_count = sum(item.quantity for item in order.items)

    return dict(wishlist_count=wishlist_count, cart_count=cart_count)

@bp.route('/')
def index():
    random_items = Product.query.order_by(func.random()).limit(4).all()
    return render_template('index.html', similar_items=random_items)

@bp.route('/about')
def about():
    return render_template('about.html')

@bp.route('/cart')
def cart():
    order_id = session.get('order_id')
    if not order_id:
        flash("Your cart is empty.", "info")
        return render_template('cart.html', order=None, totalprice=0)

    order = Order.query.get(order_id)
    if not order:
        session.pop('order_id', None)
        flash("Your cart has expired.", "info")
        return render_template('cart.html', order=None, totalprice=0)

    totalprice = sum(item.product.price * item.quantity for item in order.items)
    return render_template('cart.html', order=order, totalprice=totalprice)

@bp.route('/category/<category_name>')
def category_page(category_name):
    if category_name == 'new':
        category = Category(name='New', description='Latest arrivals in our store.', slug='new')
        products = Product.query.filter_by(is_new=True).all()
    elif category_name == 'specials':
        category = Category(name='Specials', description='Discounted and on-sale items.', slug='specials')
        products = Product.query.filter_by(on_sale=True).all()
    else:
        category = Category.query.filter_by(slug=category_name).first()
        if not category:
            abort(404)
        products = Product.query.filter_by(category_id=category.id).all()
    
    wishlist_ids = session.get('wishlist', [])
    return render_template('category.html', category=category, products=products, wishlist_ids=wishlist_ids)

@bp.route('/category/<category_id>')
def category_view(category_id):
    category = Category.query.get_or_404(category_id)
    products = Product.query.filter_by(category_id=category.id).all()
    wishlist_ids = session.get('wishlist', [])
    return render_template('category.html', category=category, products=products, wishlist_ids=wishlist_ids)

@bp.route('/category/<category_name>/sort/<criteria>', endpoint='sorted_category_page')
def sorted_category_page(category_name, criteria):
    field, direction = criteria.split(":")
    
    # Default: show nothing if category not found
    products = []
    display_name = "Products"

    # Special filters
    if category_name == 'new':
        category = Category(name='New', description='Latest arrivals in our store.', slug='new')
        products = Product.query.filter_by(is_new=True).all()
    elif category_name == 'specials':
        category = Category(name='Specials', description='Discounted and on-sale items.', slug='specials')
        products = Product.query.filter_by(on_sale=True).all()
    else:
        category = Category.query.filter_by(slug=category_name).first()
    if not category:
        abort(404)
    query = Product.query.filter_by(category_id=category.id)

    # Handle sorting
    sort_map = {
        "brand": Product.brand,
        "price": Product.price,
        "name": Product.name
    }
    sort_col = sort_map.get(field.lower(), Product.name)
    products = query.order_by(sort_col.asc() if direction == "asc" else sort_col.desc()).all()
    
    wishlist_ids = session.get('wishlist', [])
    return render_template('category.html', category=category, products=products, criteria=criteria, display_name=display_name, wishlist_ids=wishlist_ids)

@bp.route('/contact')
def contact():
    return render_template('contact.html')

@bp.route('/contact', methods=['GET', 'POST'])
def contact_form():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')
        
        flash(f"Thanks, {name}. We've received your message!", "success")
        return redirect(url_for('main.contact_form')) 

    return render_template('contact.html')

@bp.route('/product/<product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    wishlist_ids = session.get('wishlist', [])

    similar_items = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product.id
    ).order_by(func.random()).limit(4).all()

    return render_template('product_detail.html', product=product, category=product.category, wishlist_ids=wishlist_ids, similar_items=similar_items)

@bp.route('/search')
def search():
    query = request.args.get('q', '').strip()
    if not query:
        flash("Please enter a search term.", "info")
        return redirect(url_for('main.index'))

    results = Product.query.filter(
        db.or_(
            Product.name.ilike(f"%{query}%"),
            Product.brand.ilike(f"%{query}%"),
            Product.description.ilike(f"%{query}%")
        )
    ).all()
    
    session['search_query'] = query
    session['search'] = [product.id for product in results]

    return render_template('search_results.html', query=query, results=results)

@bp.route('/search/sort/<criteria>')
def sorted_search(criteria):
    search_term = session.get('search_query', '')
    search_results_ids = session.get('search', [])
    base_query = Product.query.filter(Product.id.in_(search_results_ids))

    field, direction = criteria.split(':')
    sort_map = {
        "brand": Product.brand,
        "price": Product.price,
        "name": Product.name
    }
    sort_col = sort_map.get(field.lower(), Product.name)
    products = base_query.order_by(sort_col.asc() if direction == "asc" else sort_col.desc()).all()

    return render_template('search_results.html', products=products, criteria=criteria, query=search_term)

@bp.route('/subscribe', methods=['POST'])
def subscribe():
    email = request.form.get('email')
    if email:
        # Check if email already exists
        existing = Subscription.query.filter_by(email=email).first()
        if not existing:
            new_subscriber = Subscription(email=email)
            db.session.add(new_subscriber)
            db.session.commit()
            flash(f"Thanks for subscribing with {email}!", "success")
        else:
            flash("You're already subscribed!", "info")
    else:
        flash("Please enter a valid email address.", "danger")

    return redirect(request.referrer or url_for('main.index'))

@bp.route('/wishlist', methods=['GET'])
def wishlist_view():
    product_ids = session.get('wishlist', [])
    products = Product.query.filter(Product.id.in_(product_ids)).all()
    wishlist_ids = session.get('wishlist', [])
    return render_template('wishlist.html', products=products, wishlist_ids=wishlist_ids)

@bp.route('/wishlist', methods=['POST'])
def wishlist():
    product_id = request.form.get('product_id')
    if not product_id:
        print("⚠️ product_id not provided in form")
        return '', 400  # Bad request

    wishlist_items = session.get('wishlist', [])
    if product_id not in wishlist_items:
        wishlist_items.append(product_id)
    session['wishlist'] = wishlist_items
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return '', 204

    product = Product.query.get(product_id)
    flash(f"Added {product.name} to your wishlist!", "success")
    return redirect(request.referrer or url_for('main.index'))

@bp.route('/wishlist/clear', methods=['POST'])
def clear_wishlist():
    session.pop('wishlist', None)  # Remove all items from wishlist

    flash("Your wishlist has been cleared.", "success")
    return redirect(url_for('main.wishlist_view'))


@bp.route('/wishlist/remove', methods=['POST'])
def remove_from_wishlist():
    product_id = request.form.get('product_id')
    wishlist = session.get('wishlist', [])
    if product_id in wishlist:
        wishlist.remove(product_id)
        session['wishlist'] = wishlist
    return '', 204  # or redirect as needed

@bp.route('/wishlist/count')
def wishlist_count():
    count = len(session.get('wishlist', []))
    return jsonify({'wishlist_count': count})

@bp.route('/wishlist/sort/<criteria>')
def sorted_wishlist(criteria):
    wishlist_ids = session.get('wishlist', [])
    query = Product.query.filter(Product.id.in_(wishlist_ids))

    # Parse sorting criteria
    field, direction = criteria.split(':')
    sort_map = {
        "brand": Product.brand,
        "price": Product.price,
        "name": Product.name
    }
    sort_col = sort_map.get(field.lower(), Product.name)
    products = query.order_by(sort_col.asc() if direction == "asc" else sort_col.desc()).all()

    return render_template('wishlist.html', products=products, wishlist_ids=wishlist_ids, criteria=criteria)


# ------------add the order and cart functions below here ---------- #
@bp.route('/order', methods=['GET', 'POST'])
def order():
    product_id = request.values.get('product_id')

    order_id = session.get('order_id')
    order = Order.query.get(order_id) if order_id else None

    if product_id:
        product = Product.query.get_or_404(product_id)

        if not order:
            order = Order(status=False, totalcost=0, date=datetime.now(timezone.utc))
            db.session.add(order)
            db.session.commit()
            session['order_id'] = order.id

        try:
            quantity = int(request.form.get('quantity', 1))
            quantity = max(1, min(quantity, product.stock))
        except (ValueError, TypeError):
            quantity = 1

        item = next((i for i in order.items if i.product_id == product.id), None)
        if item:
            item.quantity += quantity
        else:
            new_item = OrderItem(order_id=order.id, product_id=product.id, quantity=quantity)
            db.session.add(new_item)

        db.session.commit()
        return redirect(url_for('main.order'))

    # Cart summary display
    if not order or not order.items:
        flash("Your cart is empty.", "warning")
        return render_template('cart.html', order=None, totalprice=0)

    totalprice = sum(
        (item.product.price - item.product.sale_reduction if item.product.on_sale else item.product.price)
        * item.quantity
        for item in order.items
    )

    return render_template('cart.html', order=order, totalprice=totalprice) 

# Delete specific basket items
@bp.route('/deleteorderitem', methods=['POST'])
def deleteorderitem():
    id=request.form['id']
    if 'order_id' in session:
        order = Order.query.get_or_404(session['order_id'])
        product_to_delete = Product.query.get(id)
        try:
            item = next((i for i in order.items if i.product_id == id), None)
            if item:
                db.session.delete(item)
                db.session.commit()
            return redirect(url_for('main.order'))
        except:
            return 'Problem deleting item from order'
    return redirect(url_for('main.order'))

# Scrap basket
@bp.route('/deleteorder')
def deleteorder():
    if 'order_id' in session:
        del session['order_id']
        flash('All items deleted', "success")
    return redirect(url_for('main.index'))

#update the quantity in the basket.
@bp.route('/update_quantity', methods=['POST'])
def update_quantity():
    product_id = (request.form['product_id'])
    quantity = (request.form['quantity'])
    order = Order.query.get(session['order_id'])

    item = next((i for i in order.items if i.product_id == product_id), None)
    if item:
        item.quantity = quantity
        db.session.commit()
    return redirect(url_for('main.order'))

# ------ Add in a buy now route, so we can go straight to the checkout for this one item. ------ #
@bp.route('/buy-now', methods=['POST'])
def buy_now():
    product_id = request.form.get('product_id')
    if not product_id:
        flash("No product selected.", "danger")
        return redirect(url_for('main.index'))

    # Wipe any existing order first to avoid merge
    session.pop('order_id', None)

    # Create a fresh order
    order = Order(status=False, totalcost=0, date=datetime.now(timezone.utc))
    db.session.add(order)
    db.session.commit()
    session['order_id'] = order.id

    # Add only the selected product
    product = Product.query.get_or_404(product_id)
    new_item = OrderItem(order_id=order.id, product_id=product.id, quantity=1)
    db.session.add(new_item)
    db.session.commit()

    return redirect(url_for('main.checkout'))

# -------- Checkout route, input the information here and pass to the review phase -------- #
@bp.route('/checkout', methods=['GET', 'POST'])
def checkout():
    form = CheckoutForm()

    order_id = session.get('order_id')
    if not order_id:
        flash('Your cart is empty or expired.', "info")
        return redirect(url_for('main.index'))

    order = Order.query.get(order_id)
    if not order or not order.items:
        flash("No items found in your order.", "warning")
        return redirect(url_for('main.index'))

    cart_total = sum(
        (item.product.price - item.product.sale_reduction if item.product.on_sale else item.product.price)
        * item.quantity for item in order.items
    )

    if form.validate_on_submit():
        session['checkout_data'] = {
            'firstname': form.firstname.data,
            'surname': form.surname.data,
            'email': form.email.data,
            'phone': form.phone.data,
            'same_as_shipping': form.same_as_shipping.data,
            'ship': {
                'street': form.ship_address_street.data,
                'city': form.ship_address_city.data,
                'state': form.ship_address_state.data,
                'postcode': form.ship_address_postcode.data,
                'country': form.ship_address_country.data
            },
            'bill': {
                'street': form.bill_address_street.data,
                'city': form.bill_address_city.data,
                'state': form.bill_address_state.data,
                'postcode': form.bill_address_postcode.data,
                'country': form.bill_address_country.data
            },
            'payment': {
                'cc': form.payment_cc.data,
                'name': form.payment_name.data,
                'expiry': form.expiry_date.data,
                'cvv': form.cvv.data
            }
        }
        return redirect(url_for('main.review'))
    
    if request.method == 'GET' and 'checkout_data' in session:
        data = session['checkout_data']
        form.firstname.data = data.get('firstname')
        form.surname.data = data.get('surname')
        form.email.data = data.get('email')
        form.phone.data = data.get('phone')
        form.same_as_shipping.data = data.get('same_as_shipping')

        form.ship_address_street.data = data['ship'].get('street')
        form.ship_address_city.data = data['ship'].get('city')
        form.ship_address_state.data = data['ship'].get('state')
        form.ship_address_postcode.data = data['ship'].get('postcode')
        form.ship_address_country.data = data['ship'].get('country')

        form.bill_address_street.data = data['bill'].get('street')
        form.bill_address_city.data = data['bill'].get('city')
        form.bill_address_state.data = data['bill'].get('state')
        form.bill_address_postcode.data = data['bill'].get('postcode')
        form.bill_address_country.data = data['bill'].get('country')

    return render_template('checkout.html', form=form, cart_items=order.items, cart_total=cart_total)

# ------ Checkout Review here --------- #
@bp.route('/checkout/review', methods=['GET', 'POST'])
def review():
    if 'checkout_data' not in session or 'order_id' not in session:
        flash("Session expired. Please start again.", "info")
        return redirect(url_for('main.checkout'))

    order = Order.query.get(session['order_id'])
    if not order:
        flash("Order not found.", "danger")
        return redirect(url_for('main.index'))

    data = session['checkout_data']
    cart_total = sum(
        (item.product.price - item.product.sale_reduction if item.product.on_sale else item.product.price)
        * item.quantity for item in order.items
    )

    if request.method == 'POST':
        order.firstname = data['firstname']
        order.surname = data['surname']
        order.email = data['email']
        order.phone = data['phone']
        order.ship_address_street = data['ship']['street']
        order.ship_address_city = data['ship']['city']
        order.ship_address_state = data['ship']['state']
        order.ship_address_postcode = data['ship']['postcode']
        order.ship_address_country = data['ship']['country']

        if data['same_as_shipping'] == 'yes':
            order.bill_address_street = order.ship_address_street
            order.bill_address_city = order.ship_address_city
            order.bill_address_state = order.ship_address_state
            order.bill_address_postcode = order.ship_address_postcode
            order.bill_address_country = order.ship_address_country
        else:
            order.bill_address_street = data['bill']['street']
            order.bill_address_city = data['bill']['city']
            order.bill_address_state = data['bill']['state']
            order.bill_address_postcode = data['bill']['postcode']
            order.bill_address_country = data['bill']['country']

        order.payment_cc = data['payment']['cc']
        order.payment_name = data['payment']['name']
        order.expiry_date = data['payment']['expiry']
        order.cvv = data['payment']['cvv']
        shipping_fee = 20 if cart_total < 100 else 0
        order.totalcost = cart_total + shipping_fee
        order.status = True
        order.date = datetime.now(timezone.utc)

        try:
            db.session.commit()
            session.pop('order_id', None)
            session.pop('checkout_data', None)
            flash("Thank you for your purchase!", "success")
            return redirect(url_for('main.thank_you'))
        except Exception as e:
            print(f"Commit error: {e}")
            flash("There was an issue completing your order.", "danger")
            return redirect(url_for('main.checkout'))

    return render_template('review.html', order=order, data=data, cart_total=cart_total)

# ------- Thank you route after checkout review is complete ------- #
@bp.route('/thank-you')
def thank_you():
    return render_template('thank_you.html')
