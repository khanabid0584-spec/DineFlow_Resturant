import os, secrets
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient, ASCENDING
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'change-this-in-your-local-env')
client = MongoClient(os.getenv('MONGO_URI', 'mongodb://127.0.0.1:27017/'), serverSelectionTimeoutMS=3000)
db = client[os.getenv('MONGO_DB_NAME', 'dineflow')]
reservations = db.reservations
reservations.create_index([('booking_code', ASCENDING)], unique=True)

RESTAURANT = {
    'name': os.getenv('RESTAURANT_NAME', 'DineFlow Restaurant'),
    'location': os.getenv('RESTAURANT_LOCATION', 'Bengaluru, Karnataka'),
    'cuisine': 'Multi-Cuisine',
    # Replace these demo contact values with the restaurant's real details in .env.
    'phone': os.getenv('RESTAURANT_PHONE', '+91 80 4000 0000'),
    'email': os.getenv('RESTAURANT_EMAIL', 'hello@dineflow.example'),
    'support_phone': os.getenv('SUPPORT_PHONE', '+91 80 4000 0001'),
    'address': os.getenv('RESTAURANT_ADDRESS', 'Add your street address, Bengaluru, Karnataka'),
    'hours': os.getenv('RESTAURANT_HOURS', 'Daily, 11:00 AM – 11:00 PM'),
}

MENU_ITEMS = [
('Starters','Crispy Corn','Golden corn tossed with herbs and mild spices',219,'Veg'),('Starters','Paneer Tikka','Char-grilled paneer with peppers and mint chutney',289,'Veg'),('Starters','Hara Bhara Kebab','Spinach and green pea patties with chutney',239,'Veg'),('Starters','Chilli Paneer','Paneer tossed with peppers in a tangy chilli sauce',279,'Veg'),('Starters','Veg Spring Rolls','Crisp rolls filled with seasoned vegetables',229,'Veg'),('Starters','Mushroom Pepper Fry','Mushrooms sautéed with pepper and herbs',259,'Veg'),('Starters','Chicken 65','Spiced, crisp chicken bites with curry leaves',319,'Non-Veg'),('Starters','Chicken Tikka','Yogurt-marinated chicken grilled in the tandoor',349,'Non-Veg'),('Starters','Crispy Fish Fingers','Golden fish strips served with house dip',359,'Non-Veg'),('Starters','Prawn Pepper Fry','Prawns tossed with black pepper and aromatics',429,'Non-Veg'),
('Soups & Salads','Tomato Basil Soup','Slow-simmered tomato soup with fresh basil',169,'Veg'),('Soups & Salads','Cream of Mushroom Soup','Creamy mushroom soup with cracked pepper',189,'Veg'),('Soups & Salads','Sweet Corn Soup','Sweet corn, spring onion and vegetable broth',159,'Veg'),('Soups & Salads','Hot & Sour Chicken Soup','A warming Indo-Chinese soup with chicken',199,'Non-Veg'),('Soups & Salads','Garden Fresh Salad','Seasonal greens, cucumber, tomato and lemon dressing',199,'Veg'),('Soups & Salads','Grilled Chicken Salad','Grilled chicken with greens and light dressing',289,'Non-Veg'),
('Pizza','Margherita Pizza','Tomato, mozzarella and fragrant basil',329,'Veg'),('Pizza','Garden Veg Pizza','Garden vegetables, olives and mozzarella',379,'Veg'),('Pizza','Farmhouse Pizza','Peppers, onion, mushroom and sweet corn',399,'Veg'),('Pizza','Paneer Tikka Pizza','Tandoori paneer with onion and mint drizzle',429,'Veg'),('Pizza','Four Cheese Pizza','A rich blend of four cheeses',449,'Veg'),('Pizza','BBQ Chicken Pizza','Smoky chicken, onion and barbecue sauce',469,'Non-Veg'),('Pizza','Chicken Pepperoni Pizza','Chicken pepperoni and melted mozzarella',489,'Non-Veg'),('Pizza','Spicy Chicken Pizza','Spiced chicken, jalapeño and peppers',459,'Non-Veg'),
('Pasta & Asian','Alfredo Penne','Penne pasta in a creamy parmesan sauce',329,'Veg'),('Pasta & Asian','Arrabbiata Spaghetti','Spaghetti in a lively tomato and chilli sauce',309,'Veg'),('Pasta & Asian','Pesto Fusilli','Fusilli with basil pesto and parmesan',349,'Veg'),('Pasta & Asian','Mushroom Cream Pasta','Mushrooms and herbs in a silky cream sauce',359,'Veg'),('Pasta & Asian','Chicken Alfredo Pasta','Creamy pasta with grilled chicken',399,'Non-Veg'),('Pasta & Asian','Veg Hakka Noodles','Wok-tossed noodles with crisp vegetables',249,'Veg'),('Pasta & Asian','Schezwan Fried Rice','Spicy fried rice with vegetables',259,'Veg'),('Pasta & Asian','Chicken Fried Rice','Wok-fried rice with egg and chicken',299,'Non-Veg'),('Pasta & Asian','Veg Manchurian','Vegetable dumplings in a savoury sauce',279,'Veg'),('Pasta & Asian','Chilli Garlic Prawns','Prawns tossed with garlic and chilli',429,'Non-Veg'),
('Indian Mains','Paneer Butter Masala','Paneer in a rich tomato and butter gravy',319,'Veg'),('Indian Mains','Dal Makhani','Slow-cooked black lentils finished with cream',269,'Veg'),('Indian Mains','Kadai Vegetable','Seasonal vegetables in a fragrant kadai masala',279,'Veg'),('Indian Mains','Palak Paneer','Paneer cubes in a smooth spinach gravy',299,'Veg'),('Indian Mains','Chana Masala','Chickpeas simmered in North Indian spices',249,'Veg'),('Indian Mains','Butter Chicken','Tandoori chicken in a creamy tomato gravy',379,'Non-Veg'),('Indian Mains','Chicken Chettinad','Chicken in a bold South Indian spice blend',369,'Non-Veg'),('Indian Mains','Chicken Curry','Homestyle chicken curry with warming spices',349,'Non-Veg'),('Indian Mains','Mutton Rogan Josh','Slow-cooked mutton in aromatic Kashmiri gravy',469,'Non-Veg'),('Indian Mains','Fish Curry','Fish simmered in a coastal-style curry',399,'Non-Veg'),
('Rice & Biryani','Steamed Basmati Rice','Fluffy long-grain basmati rice',149,'Veg'),('Rice & Biryani','Jeera Rice','Basmati rice tempered with cumin',179,'Veg'),('Rice & Biryani','Veg Dum Biryani','Aromatic rice layered with vegetables and herbs',289,'Veg'),('Rice & Biryani','Paneer Biryani','Fragrant biryani with paneer and spices',319,'Veg'),('Rice & Biryani','Chicken Dum Biryani','Classic dum biryani with tender chicken',369,'Non-Veg'),('Rice & Biryani','Hyderabadi Chicken Biryani','Spiced rice, chicken and fresh herbs',389,'Non-Veg'),('Rice & Biryani','Mutton Biryani','Slow-cooked mutton layered with basmati rice',449,'Non-Veg'),('Rice & Biryani','Egg Biryani','Basmati rice with boiled egg and masala',299,'Non-Veg'),
('Breads & Sides','Butter Naan','Soft tandoor naan brushed with butter',69,'Veg'),('Breads & Sides','Garlic Naan','Tandoor naan with garlic and herbs',89,'Veg'),('Breads & Sides','Tandoori Roti','Whole-wheat roti from the tandoor',49,'Veg'),('Breads & Sides','Lachha Paratha','Layered flaky Indian flatbread',79,'Veg'),('Breads & Sides','Masala Papad','Crisp papad topped with onion and tomato',99,'Veg'),('Breads & Sides','Raita','Cooling yogurt with cucumber and spices',89,'Veg'),
('Desserts','Chocolate Brownie','Warm chocolate brownie',189,'Veg'),('Desserts','Gulab Jamun','Soft milk dumplings in rose-scented syrup',129,'Veg'),('Desserts','Classic Cheesecake','Creamy cheesecake with a biscuit base',229,'Veg'),('Desserts','Chocolate Lava Cake','Warm cake with a molten chocolate centre',219,'Veg'),('Desserts','Vanilla Ice Cream','Classic vanilla bean scoops',119,'Veg'),('Desserts','Gajar Halwa','Carrot pudding with nuts and cardamom',159,'Veg'),
('Beverages','Fresh Lime Soda','Fresh lime, soda and a hint of mint',99,'Veg'),('Beverages','Mango Lassi','Creamy yogurt drink blended with mango',139,'Veg'),('Beverages','Sweet Lassi','Chilled traditional sweet yogurt drink',119,'Veg'),('Beverages','Masala Chai','Indian tea brewed with warming spices',69,'Veg'),('Beverages','Cappuccino','Espresso topped with steamed milk foam',139,'Veg'),('Beverages','Cold Coffee','Chilled coffee blended until smooth',159,'Veg'),('Beverages','Fresh Watermelon Juice','Freshly prepared seasonal watermelon juice',129,'Veg'),('Beverages','Mineral Water','Packaged drinking water',49,'Veg'),
]
MENU = [{'category': c, 'name': n, 'description': d, 'price': p, 'diet': diet} for c,n,d,p,diet in MENU_ITEMS]
GALLERY = [
 {'url':'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=1200&q=85','alt':'Elegant restaurant dining room','label':'Our dining room'},
 {'url':'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1000&q=85','alt':'Warmly lit restaurant interior','label':'Warm ambience'},
 {'url':'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=1000&q=85','alt':'Restaurant tables prepared for guests','label':'Ready for you'},
 {'url':'https://images.unsplash.com/photo-1579751626657-72bc17010498?auto=format&fit=crop&w=1000&q=85','alt':'Freshly prepared pizza','label':'Fresh from the oven'},
 {'url':'https://images.unsplash.com/photo-1473093295043-cdd812d0e601?auto=format&fit=crop&w=1000&q=85','alt':'Pasta with herbs','label':'Made with care'},
 {'url':'https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1000&q=85','alt':'Grilled main course','label':'Chef favourites'},
 {'url':'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&w=1000&q=85','alt':'Pizza topped with fresh ingredients','label':'A crowd favourite'},
 {'url':'https://images.unsplash.com/photo-1606313564200-e75d5e30476c?auto=format&fit=crop&w=1000&q=85','alt':'Chocolate dessert','label':'Sweet endings'},
 {'url':'https://images.unsplash.com/photo-1559339352-11d035aa65de?auto=format&fit=crop&w=1000&q=85','alt':'Beautifully presented restaurant meal','label':'Beautifully plated'},
 {'url':'https://images.unsplash.com/photo-1515003197210-e0cd7184f8b5?auto=format&fit=crop&w=1000&q=85','alt':'Fresh colourful food','label':'Fresh ingredients'},
 {'url':'https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1000&q=85','alt':'Fresh salad bowl','label':'Fresh and vibrant'},
 {'url':'https://images.unsplash.com/photo-1498837167922-ddd27525d352?auto=format&fit=crop&w=1000&q=85','alt':'Fresh ingredients on a table','label':'Quality ingredients'},
]

def code(): return 'DF-' + secrets.token_hex(4).upper()

def page_context(): return {'restaurant': RESTAURANT, 'menu_count': len(MENU)}

@app.get('/')
def home(): return render_template('index.html', **page_context())

@app.get('/about')
def about(): return render_template('about.html', **page_context())

@app.get('/menu')
def menu(): return render_template('menu.html', menu=MENU, categories=list(dict.fromkeys(x['category'] for x in MENU)), **page_context())

@app.get('/gallery')
def gallery(): return render_template('gallery.html', gallery=GALLERY, **page_context())

@app.get('/contact')
def contact(): return render_template('contact.html', **page_context())

@app.post('/api/book')
def book():
    d=request.get_json(silent=True) or {}
    required=['name','phone','date','time','guests']
    if any(not str(d.get(x,'')).strip() for x in required): return jsonify(ok=False,message='Please complete all booking details.'),400
    try: guests=int(d['guests'])
    except (TypeError, ValueError): return jsonify(ok=False,message='Guests must be a number.'),400
    if not 1 <= guests <= 20: return jsonify(ok=False,message='Guests must be between 1 and 20.'),400
    active=list(reservations.find({'date':d['date'],'time':d['time'],'status':'confirmed'}))
    if sum(int(x.get('guests',0)) for x in active)+guests>20:
        return jsonify(ok=False,message='This time slot is full. Please choose another time.'),409
    b={'booking_code':code(),'restaurant':RESTAURANT['name'],'location':RESTAURANT['location'],'name':str(d['name']).strip(),'phone':str(d['phone']).strip(),'email':str(d.get('email','')).strip(),'date':d['date'],'time':d['time'],'guests':guests,'status':'confirmed','created_at':datetime.utcnow()}
    reservations.insert_one(b)
    return jsonify(ok=True,booking={k:b[k] for k in ['booking_code','restaurant','location','name','date','time','guests','status']})

@app.get('/api/reservation/<booking_code>')
def get_res(booking_code):
    b=reservations.find_one({'booking_code':booking_code.upper(),'status':'confirmed'})
    if not b:return jsonify(ok=False,message='Confirmed reservation not found.'),404
    return jsonify(ok=True,booking={k:b[k] for k in ['booking_code','restaurant','location','name','phone','date','time','guests','status']})

@app.post('/api/cancel')
def cancel():
    d=request.get_json(silent=True) or {}; q={'booking_code':str(d.get('booking_code','')).upper(),'status':'confirmed'}
    if d.get('phone'): q['phone']=str(d['phone']).strip()
    b=reservations.find_one(q)
    if not b:return jsonify(ok=False,message='Reservation not found. Check your booking code and phone number.'),404
    reservations.update_one({'_id':b['_id']},{'$set':{'status':'cancelled','cancelled_at':datetime.utcnow()}})
    return jsonify(ok=True,message='Your reservation has been cancelled successfully.',booking={'booking_code':b['booking_code'],'restaurant':b['restaurant'],'date':b['date'],'time':b['time'],'guests':b['guests']})

if __name__=='__main__': 
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT',5000)),
        debug=False
    )
