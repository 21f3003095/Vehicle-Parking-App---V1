from flask import render_template, request, redirect , url_for, flash, session
from app import app
from models import db, User, Parking_lot, Parking_spot, Booking_spot, Reservation
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
from datetime import datetime
from sqlalchemy import func

                                        # authorization 
def auth_required(function):
    @wraps(function)
    def inner(*args, **kwargs):
        if 'user_id' in session:
            return function(*args, **kwargs)
        else:
            flash('Please login to continue')
            return redirect(url_for('login'))
    return inner

                                        #admin authorization
def admin_required(function):
    @wraps(function)
    def inner(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue')
            return redirect(url_for('login'))
        user= User.query.get(session['user_id'])
        if not user.is_admin:
            flash('You are not authorized to access this page')
            return redirect(url_for('index'))
        return function(*args, **kwargs)
    return inner



                                                #index page
@app.route('/')
@auth_required
def index():
        user= User.query.get(session['user_id'])
        if user.is_admin:
            return redirect(url_for('admin'))
        parking_lots= Parking_lot.query.all()

                                        # for searchbar
        query = request.args.get('query', '').strip()
        parking_lots = []

        if query:
            try:
                price_limit = float(query)
                parking_lots = Parking_lot.query.filter(Parking_lot.price_per_hour <= price_limit).all()
            except ValueError:
                parking_lots = Parking_lot.query.filter(
                    (Parking_lot.name.ilike(f'%{query}%')) |
                    (Parking_lot.address.ilike(f'%{query}%'))).all()
        else:
            parking_lots = Parking_lot.query.all()

        parameters = {
            'location': 'Location Name',
            'addr': 'Address',
            'price': 'Price',
        }

        for lot in parking_lots:
            lot.parking_spots = Parking_spot.query.filter_by(parking_lot_id=lot.id).all()
        return render_template('index.html', parking_lots=parking_lots, parameters=parameters, query=query, action_url=url_for('index'))




@app.route('/book_parking/<int:spot_id>/<int:lot_id>', methods=['GET', 'POST'])
def book_parking(spot_id, lot_id):
    if 'user_id' not in session:
        flash('Please log in to book a spot.')
        return redirect(url_for('login'))

    user_id = session['user_id']
    spot = Parking_spot.query.get(spot_id)
    lot = Parking_lot.query.get(lot_id)

    return render_template('book_parking.html', spot=spot, lot=lot, user_id=user_id)
    
    
    


                                                #login page
@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login_post():
    username = request.form['username']
    password = request.form['password']

    if not username or not password:
        flash('Please fill in all fields')
        return redirect(url_for('login'))
    
    user = User.query.filter_by(username=username).first()

    if not user:
        flash('Username does not exist')
        return redirect(url_for('login'))
    if not check_password_hash(user.password, password):
        flash('Incorrect password')
        return redirect(url_for('login'))
    
    session['user_id'] = user.id
    flash('Login successful')
    return redirect(url_for('index'))



@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('You have been logged out')
    return redirect(url_for('login'))




                                            #register page
@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register_post():
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']
    confirm_password = request.form['confirm_password']
    name = request.form['name']
    address = request.form['address']
    pin_code = request.form['pin_code']

    if not username or not password or not confirm_password or not email:
        flash('Please fill in all required fields.')
        return redirect(url_for('register'))

    if password != confirm_password:
        flash('Passwords do not match.')
        return redirect(url_for('register'))

    user = User.query.filter_by(username=username).first()
    if user:
        flash('Username already exists.')
        return redirect(url_for('register'))

    password_hash = generate_password_hash(password)

    new_user = User(
        username=username,
        password=password_hash,
        email=email,
        name=name,
        address=address,
        pin_code=pin_code,
        is_admin=False
    )

    db.session.add(new_user)
    db.session.commit()

    flash('Registration successful! Please log in.')
    return redirect(url_for('login'))


                                                    # profile page
@app.route('/profile')
@auth_required
def profile():
    user = User.query.get(session['user_id'])
    return render_template('profile.html', user=user)

@app.route('/profile', methods=['POST'])
@auth_required
def profile_post():
    username = request.form.get('username')
    cpassword = request.form.get('cpassword')
    new_password = request.form.get('password')
    name = request.form.get('name')
    email = request.form.get('email')
    address = request.form.get('address')
    pin_code = request.form.get('pin_code')

    if not username or not cpassword or not new_password:
        flash('Please fill in all required fields.')
        return redirect(url_for('profile'))

    user = User.query.get(session['user_id'])

    if not check_password_hash(user.password, cpassword):
        flash('Current password is incorrect.')
        return redirect(url_for('profile'))

    if username != user.username:
        if User.query.filter_by(username=username).first():
            flash('Username already exists.')
            return redirect(url_for('profile'))

    user.username = username
    user.password = generate_password_hash(new_password)
    user.name = name
    user.email = email
    user.address = address
    user.pin_code = pin_code

    db.session.commit()
    flash('Profile updated successfully.')
    return redirect(url_for('profile'))


                                                # admin page
                                                # parking_lot
@app.route('/admin')
@admin_required
def admin():
    parking_lots= Parking_lot.query.all()
    query = request.args.get('query', '').strip()
    if query:
        try:
            price_limit = float(query)
            parking_lots = Parking_lot.query.filter(Parking_lot.price_per_hour <= price_limit).all()
        except ValueError:
            parking_lots = Parking_lot.query.filter(
                (Parking_lot.name.ilike(f'%{query}%')) |
                (Parking_lot.address.ilike(f'%{query}%'))).all()
    else:
        parking_lots = Parking_lot.query.all()
    return render_template('admin.html', parking_lots=parking_lots, query=query, action_url=url_for('admin'))    


@app.route('/parking_lots/add')
@admin_required
def add_parking_lot():
    return render_template('parking_lot/add.html')

@app.route('/parking_lots/add', methods=['POST'])
@admin_required
def add_parking_lot_post():
    name= request.form.get('name')
    address = request.form.get('address')
    pin_code = request.form.get('pin_code')
    price_per_hour = request.form.get('price_per_hour')
    max_no_spot = request.form.get('max_no_spot')

    if not all([name, address, pin_code, price_per_hour, max_no_spot]):
        flash('Please fill out all fields')
        return render_template('parking_lot/add.html')

    parking_lot = Parking_lot(name=name,address=address, pin_code=pin_code, price_per_hour=price_per_hour, max_no_spot=max_no_spot)
    db.session.add(parking_lot)
    db.session.commit()

        # Auto-create ParkingSpots
    try:
        spot_count = int(max_no_spot)
    except ValueError:
        spot_count = 0

    if spot_count > 0:
        for _ in range(spot_count):
            parking_spot = Parking_spot(parking_lot_id=parking_lot.id, status='available')
            db.session.add(parking_spot)
    db.session.commit()
    flash('parking lot added successfully')
    return redirect(url_for('show_parking_lot', id=parking_lot.id))



@app.route('/parking_lots/<int:id>/show')
@admin_required
def show_parking_lot(id):
    parking_lot= Parking_lot.query.get(id)
    return render_template('parking_lot/show.html', parking_lot=parking_lot)



@app.route('/parking_lots/<int:id>/edit')
@admin_required
def edit_parking_lot(id):
    parking_lot= Parking_lot.query.get(id)
    if not parking_lot:
        flash('parking_lot does not exist')
        return redirect(url_for('admin'))
    return render_template('parking_lot/edit.html', parking_lot=parking_lot)

@app.route('/parking_lots/<int:id>/edit', methods=['POST'])
@admin_required
def edit_parking_lot_post(id):
    parking_lot= Parking_lot.query.get(id)
    if not parking_lot:
        flash('parking lot does not exist')
        return redirect(url_for('admin'))
    
    name= request.form.get('name')
    address = request.form.get('address')
    pin_code = request.form.get('pin_code')
    price_per_hour = request.form.get('price_per_hour')
    max_no_spot_raw = request.form.get('max_no_spot')

    if not all([name, address, pin_code, price_per_hour, max_no_spot_raw]):
        flash('Please fill out all fields')
        return render_template(url_for('edit_parking_lot', id=id))          
             # Convert max_no_spot to integer
    try:
        new_count = int(max_no_spot_raw)
    except ValueError:
        flash('Invalid number for maximum spots')
        return redirect(url_for('edit_parking_lot', id=id))
    
    old_count = parking_lot.max_no_spot
    parking_lot.name=name
    parking_lot.address=address
    parking_lot.pin_code=pin_code
    parking_lot.price_per_hour=price_per_hour
    parking_lot.max_no_spot=new_count
    db.session.commit()         
        #update  parkingspots
    if new_count > old_count:
        for _ in range(new_count - old_count):
            new_spot = Parking_spot(parking_lot_id=parking_lot.id, status='available')
            db.session.add(new_spot)

    elif new_count < old_count:
        excess = old_count - new_count
        available_spots = Parking_spot.query.filter_by(
            parking_lot_id=parking_lot.id, status='available').limit(excess).all()

        if len(available_spots) < excess:
            flash('Cannot reduce spots below number of currently occupied ones')
            return redirect(url_for('edit_parking_lot', id=id))

        for spot in available_spots:
            db.session.delete(spot)

    db.session.commit()
    flash('parking lot updated successfully')
    return redirect(url_for('admin'))



@app.route('/parking_lots/<int:id>/delete')
@admin_required
def delete_parking_lot(id):
    parking_lot= Parking_lot.query.get(id)
    return render_template('parking_lot/delete.html', parking_lot=parking_lot)

@app.route('/parking_lots/<int:id>/delete', methods=['POST'])
@admin_required
def delete_parking_lot_post(id):
    parking_lot= Parking_lot.query.get(id)
    occupied_spots = [spot for spot in parking_lot.parking_spots if spot.status == 'occupied']

    if occupied_spots:
        flash('Cannot delete parking lot. Some spots are still occupied.')
        return redirect(url_for('admin'))
    db.session.delete(parking_lot)
    db.session.commit()
    flash('parking lot deleted successfully')
    return redirect(url_for('admin'))

                                            # parking_spot

@app.route('/parking_spot/<int:id>/detail')
@admin_required
def detail_parking_spot(id):
    parking_lots= Parking_lot.query.all()
    parking_spot= Parking_spot.query.get(id)
    return render_template('parking_spot/detail.html', parking_lots=parking_lots, parking_spot=parking_spot)


@app.route('/parking_spot/<int:id>/delete')
@admin_required
def delete_parking_spot(id):
    parking_spot=Parking_spot.query.get(id)
    if not parking_spot:
        flash('Parking spot does not exist')
        return redirect(url_for('admin'))
    return render_template('parking_spot/delete.html', parking_spot=parking_spot)

@app.route('/parking_spot/<int:id>/delete', methods=['POST'])
@admin_required
def delete_parking_spot_post(id):
    parking_spot=Parking_spot.query.get(id)
    if not parking_spot:
        flash('Parking spot does not exist')
        return redirect(url_for('admin'))
    parking_lot_id = parking_spot.parking_lot_id
    if parking_spot.status.lower() == 'a': 
        db.session.delete(parking_spot)
        parking_lot = Parking_lot.query.get(parking_spot.parking_lot_id)
        parking_lot.max_no_spot -= 1
        db.session.commit()
        flash('Parking spot deleted successfully.')
    else:
        flash('Cannot delete. Parking spot is currently occupied.')

    

    return redirect(url_for('show_parking_lot', id=parking_lot_id))



                                # booking_spot
@app.route('/booking_spot')
def booking_spot_page():
    if 'user_id' not in session:
        flash("Please log in to view your bookings.")
        return redirect(url_for('login'))

    user_id = session['user_id']
    reservations = Reservation.query.filter_by(user_id=user_id, leaving_tstamp=None).all()
    booking_history = Reservation.query.filter(Reservation.user_id == user_id, Reservation.leaving_tstamp != None).order_by(Reservation.leaving_tstamp.desc()).all()

    return render_template('booking_spot.html', reservations=reservations, booking_history=booking_history)

@app.route('/booking_spot', methods=['POST'])
def booking_spot():
    if 'user_id' not in session:
        flash('You must be logged in to make a booking.')
        return redirect(url_for('login'))

    user_id = request.form.get('user_id')
    parking_spot_id = request.form.get('parking_spot_id')
    parking_lot_id = request.form.get('parking_lot_id')
    vehicle_number = request.form.get('vehicle_number')

    spot = Parking_spot.query.get(parking_spot_id)
    lot = Parking_lot.query.get(parking_lot_id)
    if spot and lot and spot.status != 'occupied':
        spot.status = 'occupied'
        cost_per_time = lot.price_per_hour
        db.session.add(Booking_spot(user_id=user_id, parking_spot_id=parking_spot_id))

        reservation = Reservation(
            user_id=user_id,
            parking_spot_id=parking_spot_id,
            vehicle_number=vehicle_number,
            cost_per_time=cost_per_time
        )
        db.session.add(reservation)
        db.session.commit()
        flash('Spot reserved successfully!')
    else:
        flash('Spot is already occupied.',)

    return redirect(url_for('booking_spot_page'))





@app.route('/release/<int:reservation_id>', methods=['POST'])
def release_spot(reservation_id):
    reservation = Reservation.query.get(reservation_id)
    spot = Parking_spot.query.get(reservation.parking_spot_id)
    if spot:
        spot.status = 'available'

    if reservation.leaving_tstamp is not None:
        flash("This spot has already been released.")
        return redirect(url_for('booking_spot_page'))

    reservation.leaving_tstamp = datetime.utcnow()

    db.session.commit()
    flash("Parking spot released successfully.")
    return redirect(url_for('booking_spot_page'))



@app.route('/summery')
@auth_required
def summery():
    return render_template('summery.html')

@app.route('/search')
@auth_required
def search():
    return render_template('searchbar.html')


@app.route('/users')
def users():
    if 'user_id' not in session:
        flash("Please log in first.")
        return redirect(url_for('login'))

    current_user = User.query.get(session['user_id'])

    if not current_user or not current_user.is_admin:
        flash("Access denied. Only admin can view this page.")
        return redirect(url_for('index'))
    users = User.query.all()
    return render_template('users.html', users=users)


@app.route('/summary')
def summary():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    user = User.query.get(user_id)
    is_admin = user.is_admin

    if is_admin:
        revenue_data = db.session.query(
            Parking_lot.name,
            func.sum(Reservation.cost_per_time).label('revenue')
        ).select_from(Parking_lot)\
         .join(Parking_spot, Parking_spot.parking_lot_id == Parking_lot.id)\
         .join(Reservation, Reservation.parking_spot_id == Parking_spot.id)\
         .group_by(Parking_lot.name).all()

        revenue_labels = [lot for lot, _ in revenue_data]
        revenue_values = [revenue or 0 for _, revenue in revenue_data]

        occupancy_data = db.session.query(
            Parking_lot.name,
            func.count(func.nullif(Parking_spot.status != 'available', True)).label('available'),
            func.count(func.nullif(Parking_spot.status != 'occupied', True)).label('occupied')
        ).select_from(Parking_lot)\
         .join(Parking_spot, Parking_spot.parking_lot_id == Parking_lot.id)\
         .group_by(Parking_lot.name).all()

        lot_labels = [lot for lot, _, _ in occupancy_data]
        available_counts = [available for _, available, _ in occupancy_data]
        occupied_counts = [occupied for _, _, occupied in occupancy_data]

        return render_template('summary.html',
                               is_admin=True,
                               revenue_labels=revenue_labels,
                               revenue_values=revenue_values,
                               lot_labels=lot_labels,
                               available_counts=available_counts,
                               occupied_counts=occupied_counts)

    else:
        user_usage = db.session.query(
            Parking_lot.name,
            func.count(Reservation.id)
        ).select_from(Reservation)\
         .join(Parking_spot, Reservation.parking_spot_id == Parking_spot.id)\
         .join(Parking_lot, Parking_spot.parking_lot_id == Parking_lot.id)\
         .filter(Reservation.user_id == user_id)\
         .group_by(Parking_lot.name).all()

        used_lot_labels = [lot for lot, _ in user_usage]
        usage_hours = [count for _, count in user_usage]

        return render_template('summary.html',
                               is_admin=False,
                               used_lot_labels=used_lot_labels,
                               usage_hours=usage_hours)

