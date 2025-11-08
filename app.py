from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Replace with a more secure secret key in production

# Database setup (path to your SQLite database file)
DATABASE = 'app.db'

# Utility function to get the DB connection
def get_db():
    if not hasattr(g, 'db'):
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row  # Allows us to access columns by name
    return g.db

# Function to close the database connection
@app.teardown_appcontext
def close_db(error):
    if hasattr(g, 'db'):
        g.db.close()

# Function to create tables if they don't exist
def init_db():
    db = get_db()
    with app.open_resource('schema.sql', mode='r') as f:
        db.cursor().executescript(f.read())
    db.commit()

# Run init_db on startup if needed
with app.app_context():
    init_db()


@app.route('/login', methods=['GET', 'POST'])
def login():
    # If the user is already logged in, redirect to homepage
    if 'user_id' in session:
        return redirect(url_for('homepage'))
    
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        # Fetch user from database
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE email = ?', [email]).fetchone()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['full_name']
            flash("Login successful!", "success")
            return redirect(url_for('homepage'))
        else:
            flash("Invalid email or password. Please try again.", "danger")
            return render_template('login.html')

    return render_template('login.html')


@app.route('/homepage')
def homepage():
    # Check if the user is logged in
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Redirect to login if not logged in
    
    return render_template('homepage.html')


@app.route('/')
def index():
    # Display the signup page
    return render_template('signup.html')


@app.route('/submit-signup', methods=['POST'])
def submit_signup():
    # Extracting form data
    full_name = request.form.get('full-name')
    email = request.form.get('email')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm-password')

    # Basic validation checks
    if password != confirm_password:
        flash("Passwords do not match. Please try again.")
        return redirect(url_for('index'))

    # Hash the password before saving it (for security)
    hashed_password = generate_password_hash(password)

    # Save the user to the database
    db = get_db()
    db.execute('INSERT INTO users (full_name, email, password) VALUES (?, ?, ?)', 
               [full_name, email, hashed_password])
    db.commit()

    flash("Signup successful. Please log in.", "success")

    # Redirect to login page after successful signup
    return redirect(url_for('login'))


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Handle profile update (e.g., password change)
        new_password = request.form.get('new_password')
        
        # Update the user's password
        if new_password:
            hashed_password = generate_password_hash(new_password)
            db = get_db()
            db.execute('UPDATE users SET password = ? WHERE id = ?', 
                       [hashed_password, session['user_id']])
            db.commit()
            flash("Password updated successfully!", "success")
        else:
            flash("No changes made.", "info")
        return redirect(url_for('profile'))
    
    db = get_db()
    user_info = db.execute('SELECT * FROM users WHERE id = ?', [session['user_id']]).fetchone()
    return render_template('profile.html', user_info=user_info)


@app.route('/goals', methods=['GET', 'POST'])
def goals():
    
    
    return render_template('goals.html', )


@app.route('/log_activity', methods=['GET','POST'])
def log_activity():
    # Ensure the user is logged in
    if 'user_id' not in session:
        flash("You must be logged in to log activities.", "danger")
        return redirect(url_for('login'))

    # Get the activity details from the form submission
    activity = request.form.get('activity')
    duration = request.form.get('duration')
    # calories = request.form.get('calories')
    calories=(calculate_calories(activity,int(duration),60))

    # Validate form input
    if not activity or not duration or not calories:
        flash("All fields are required to log an activity.", "danger")
        return redirect(url_for('goals'))  # Redirect to the goals page

    try:
        # Ensure that the duration and calories are numeric
        duration = float(duration)
        calories = float(calories)
    except ValueError:
        flash("Duration and calories must be numeric values.", "danger")
        return redirect(url_for('goals'))  # Redirect to the goals page

    # Log the activity
    db = get_db()
    db.execute('INSERT INTO activities (user_id, activity, duration, calories) VALUES (?, ?, ?, ?)', 
               [session['user_id'], activity, duration, calories])
    db.commit()

    flash("Activity logged successfully!", "success")
    return redirect(url_for('logs'))  # Redirect back to the goals page


@app.route('/logs')
def logs():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    db = get_db()
    activities = db.execute('SELECT * FROM activities WHERE user_id = ?', [session['user_id']]).fetchall()
    
    return render_template('logs.html', activities=activities)


@app.route('/logout')
def logout():
    # Remove user_id from session to log out
    session.pop('user_id', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

def calculate_calories(activity, minutes, weight_kg):
    met_values = {
        "walking": 3.5,
        "running": 9.8,
        "biking": 4.0,
        "swimming": 6.0,
        "yoga": 2.5,
        "weight_lifting": 3.0
    }
    
    met = met_values.get(activity.lower())
    if not met:
        # raise ValueError("Activity not found.")
        met=5
    
    hours = minutes / 60
    calories = met * weight_kg * hours
    return round(calories, 2)


if __name__ == '__main__':
    # app.run(host='0.0.0.0',debug=True)
    app.run(debug=True)
