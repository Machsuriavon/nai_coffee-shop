from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, EmailField, TextAreaField, IntegerField, SelectField
from wtforms.validators import DataRequired, Email, NumberRange
from models import db, Booking, ContactMessage, SocialMediaPost, NewsletterSubscriber
from config import Config
import json
from datetime import datetime

app = Flask(_name_)
app.config.from_object(Config)
db.init_app(app)

# Coffee menu data
COFFEE_MENU = {
    "espresso": [
        {"name": "Classic Espresso", "description": "Rich and bold single shot", "price": 180},
        {"name": "Double Espresso", "description": "Double the intensity", "price": 220},
        {"name": "Macchiato", "description": "Espresso with a dollop of steamed milk", "price": 200}
    ],
    "filter": [
        {"name": "Pour Over", "description": "Single origin beans, carefully brewed", "price": 250},
        {"name": "French Press", "description": "Full-bodied and rich", "price": 280},
        {"name": "Aeropress", "description": "Smooth and clean cup", "price": 270}
    ],
    "specialty": [
        {"name": "Kenyan AA Special", "description": "Premium local beans from Mt. Kenya", "price": 350},
        {"name": "Caramel Macchiato", "description": "Espresso with caramel and steamed milk", "price": 320},
        {"name": "Hazelnut Latte", "description": "Creamy latte with hazelnut syrup", "price": 310}
    ]
}

# Social media configuration
SOCIAL_MEDIA = {
    'facebook': 'https://facebook.com/nairobigoffee',
    'instagram': 'https://instagram.com/nairobigoffee',
    'twitter': 'https://twitter.com/nairobigoffee',
    'tiktok': 'https://tiktok.com/@nairobigoffee',
    'whatsapp': 'https://wa.me/254700123456'
}

# Forms
class BookingForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone', validators=[DataRequired()])
    date = StringField('Date', validators=[DataRequired()])
    time = SelectField('Time', choices=[
        ('08:00', '8:00 AM'), ('09:00', '9:00 AM'), ('10:00', '10:00 AM'),
        ('11:00', '11:00 AM'), ('12:00', '12:00 PM'), ('13:00', '1:00 PM'),
        ('14:00', '2:00 PM'), ('15:00', '3:00 PM'), ('16:00', '4:00 PM')
    ], validators=[DataRequired()])
    guests = IntegerField('Number of Guests', validators=[DataRequired(), NumberRange(min=1, max=20)])
    message = TextAreaField('Special Requests')

class ContactForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = EmailField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired()])
    message = TextAreaField('Message', validators=[DataRequired()])

# Context processor for social media
@app.context_processor
def inject_social_media():
    return dict(social_media=SOCIAL_MEDIA)

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/menu')
def menu():
    return render_template('menu.html', menu=COFFEE_MENU)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        message = ContactMessage(
            name=form.name.data,
            email=form.email.data,
            subject=form.subject.data,
            message=form.message.data
        )
        db.session.add(message)
        db.session.commit()
        flash('Your message has been sent successfully!', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html', form=form)

@app.route('/booking', methods=['GET', 'POST'])
def booking():
    form = BookingForm()
    if form.validate_on_submit():
        booking = Booking(
            name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            date=form.date.data,
            time=form.time.data,
            guests=form.guests.data,
            message=form.message.data
        )
        db.session.add(booking)
        db.session.commit()
        flash('Your table has been booked successfully!', 'success')
        return redirect(url_for('booking'))
    return render_template('booking.html', form=form)

@app.route('/social-media')
def social_media():
    return render_template('social_media.html')

@app.route('/share-menu/<item_id>')
def share_menu_item(item_id):
    menu_item = None
    for category, items in COFFEE_MENU.items():
        for item in items:
            if item['name'].lower().replace(' ', '-') == item_id:
                menu_item = item
                menu_item['category'] = category
                break
    
    if menu_item:
        share_url = f"{request.host_url}share-menu/{item_id}"
        share_text = f"Check out {menu_item['name']} at Nairobi Coffee - KSh {menu_item['price']}"
        return render_template('share_item.html', 
                             item=menu_item, 
                             share_url=share_url, 
                             share_text=share_text)
    return redirect(url_for('menu'))

# API Routes
@app.route('/api/menu')
def api_menu():
    return jsonify(COFFEE_MENU)

@app.route('/api/social-feed')
def social_feed():
    feed_data = [
        {
            'platform': 'instagram',
            'username': '@nairobigoffee',
            'content': 'Morning brew vibes ☕ Our new Kenyan AA Special is here!',
            'image': '/static/images/social/instagram-1.jpg',
            'likes': 142,
            'timestamp': '2 hours ago',
            'url': 'https://instagram.com/p/coffee-post'
        },
        {
            'platform': 'facebook',
            'username': 'Nairobi Coffee Haven',
            'content': 'Join us for our weekly coffee tasting session every Friday!',
            'image': '/static/images/social/facebook-1.jpg',
            'likes': 89,
            'timestamp': '1 day ago',
            'url': 'https://facebook.com/nairobigoffee'
        },
        {
            'platform': 'twitter',
            'username': '@nairobigoffee',
            'content': 'Nothing beats the aroma of freshly roasted Kenyan coffee beans! #NairobiCoffee #KenyanCoffee',
            'image': None,
            'likes': 23,
            'timestamp': '3 hours ago',
            'url': 'https://twitter.com/nairobigoffee'
        }
    ]
    return jsonify(feed_data)

@app.route('/api/booking', methods=['POST'])
def api_booking():
    try:
        data = request.get_json()
        booking = Booking(
            name=data['name'],
            email=data['email'],
            phone=data['phone'],
            date=data['date'],
            time=data['time'],
            guests=data['guests'],
            message=data.get('message', '')
        )
        db.session.add(booking)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Booking successful!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/api/menu/search')
def search_menu():
    query = request.args.get('q', '').lower()
    results = []
    
    for category, items in COFFEE_MENU.items():
        for item in items:
            if query in item['name'].lower() or query in item['description'].lower():
                results.append({
                    'name': item['name'],
                    'description': item['description'],
                    'price': item['price'],
                    'category': category
                })
    
    return jsonify(results)

if _name_ == '_main_':
    with app.app_context():
        db.create_all()
    app.run(debug=True)