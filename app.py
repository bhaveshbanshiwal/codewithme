
from flask import Flask, render_template, request, send_from_directory, redirect, session
from flask_sqlalchemy import SQLAlchemy
import random
import smtplib

# Making Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///database.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Setting up Sessions Property
app.config['SECRET_KEY'] = 'codewithmesecretkey' # Some random key


# configuration of mail
'''
app.config['MAIL_SERVER']='smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = 'email@gmail.com'
app.config['MAIL_PASSWORD'] = '876494@b'
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True
'''

# Setting up Email Support
# mail = Mail(app) # instantiate the mail class

"""Server may not start before adding access to a low device SMTP service access"""
#Setting up Email Support
mail_session = smtplib.SMTP('smtp.gmail.com', 587)
mail_session.starttls()
mail_session.login('email@gmail.com', '876494@b') # Just Dummy Emails 


# Making DataBase Instance 
db = SQLAlchemy(app)


# Contacting Class
class Contact(db.Model):
    srl = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(200), nullable=False)
    content = db.Column(db.String(1000), nullable=False)

    def __repr__(self):
        return f"My Name is {self.full_name} and my mail is {self.email} and My Topic is Related to {self.category} and at Last I want to Tell/Ask That {self.content}"

# Class Handling Posts
class AddPost(db.Model):
    url = db.Column(db.String, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    content = db.Column(db.String(200000), nullable=False)
    
    def __repr__(self):
        return f"Url : {self.url}\nTitle : {self.title}\nContent :  {self.content}"

# Contact page Render HTML
@app.route('/contact')
def contact():
    return render_template('webpages/header/contact.html')
# Contact data to get saved 
@app.route('/contact_data_save', methods=['POST'])
def contact_data_save():
    full_name=request.form.get('full_name')
    email = request.form.get('email')
    category = request.form.get('category')
    content = request.form.get('content')
    contact_data = Contact(full_name=full_name, email=email, category=category, content=content)
    db.session.add(contact_data)
    db.session.commit()
    return render_template('index.html')


# making a function which generates otp
def generateOTP():
    otp = ''
    for i in range(6):
        otp += str(random.randint(0, 9))
    return otp
    

# Class to Make Sign up Data of a User
class User(db.Model):
    full_name = db.Column(db.String, nullable=False)
    email = db.Column(db.String, primary_key=True)
    password = db.Column(db.String, nullable=False)

    def __repr__(self):
        return f"\nName : {self.full_name}\nEmail : {self.email}\nPassword : {self.password}\n"

# contact_data = Contact.query.all()
# user_data = User.query.all()
# post_data = AddPost.query.all()


# SIGN UP Page
# Sign up function when Submit CLicked
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if (request.method == 'POST'):
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        password = request.form.get('password')
        user_data = User.query.all()
        for user in user_data:
            if (email == user.email):
                return render_template('user/signup.html', user_exist=['User Already Exists - Try Logging in'])
        otp = generateOTP()
        
        message = f'Your OTP for Registering at codewithme-code.herokuapp.com\nWith Email : {email}\nOTP : {otp}\n\nBy codewithme'
        mail_session.sendmail(from_addr='bansiwalbhavesh2006@gmail.com', to_addrs=email, msg=message)

        # Adding Data to Cookies
        session['otp_signup'] = int(otp)*17
        session['full_name_signup'] = full_name
        session['email_signup'] = email
        session['password_signup'] = password
        return redirect('verify')
    return render_template('user/signup.html')

@app.route('/verify', methods=['POST', 'GET'])
def verify():
    if (request.method == 'POST'):
        otp = str(int(session.get('otp_signup')/17))
        if (request.form.get('otp') == otp):
            full_name = session.get('full_name_signup')
            email = session.get('email_signup')
            password = session.get('password_signup')
            session.clear()
            sign_up_data = User(full_name=full_name, email=email, password=password)
            db.session.add(sign_up_data)
            db.session.commit()
            return render_template('user/login.html', signup_success=['You have Been Successfully Registered now Login'], incorrect_password=[''], invalid_email=[''])
        else:
            return render_template('user/verify.html', incorrect_otp=['Incorrect OTP Entered'], signup_success=[''])
    return render_template('user/verify.html', otp_message=['OTP has been sent to your Entered E-mail'], signup_success=[''])

# LOGIN page
# login function when data entered and Clicked
@app.route('/login', methods=['GET', 'POST'])
def login():
    if (request.method=='POST'):
        email = request.form.get('email')
        password = request.form.get('password')
        user_data = User.query.all()
        for user in user_data:
            if (email == user.email):
                if (password == user.password):
                    session['email'] = email
                    session['password'] = password
                    return render_template("index.html", login_success=['You Have Successfully Logged in, Enjoy Your Stay'])
                else:
                    return render_template('user/login.html', incorrect_password=['Incorrect Password - Try Again'])
        return render_template('user/login.html', invalid_email=['User not Registered - Try Signing Up First'])
    return render_template('user/login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/forgot-password', methods=['POST', 'GET'])
def forgot_password():
    if (request.method == 'POST'):
        email = request.form.get('email')
        otp = generateOTP()
        message = f'Your OTP for Password Rest Attempt at codewithme-code.herokuapp.com\nWith Email : {email}\nOTP : {otp}\n\nBy codewithme'
        mail_session.send_message('bansiwalbhavesh2006@gmail.com', email, message)
        
        session['otp_forgot_password'] = otp
        session['email_forgot_password'] = email
        return redirect('/confirmation')
    return render_template('user/forgot-password.html')


@app.route('/confirmation', methods=['POST', 'GET'])
def confirmation():
    if (request.method == 'POST'):
        otp = session.get('otp_forgot_password')
        email = session.get('email_forgot_password')
        if (otp == request.form.get('otp')):
            password = request.form.get('new-password')
            user_data = User.query.all()
            for user in user_data:
                if user.email == email:
                    user.password = password
                    return render_template('user/login.html',signup_success=['Your Password has been Successfully Changed'])
            return render_template('user/forgot-password.html', otp_message=['User Does not Exist'])
        else:
            return render_template('user/password-otp.html', incorrect_otp=['Incorrect OTP Entered'], otp_message=[''])
    return render_template('user/password-otp.html', otp_message=['Password Reset OTP has been sent to your Email Address'])


@app.before_request
def before_request():
    if request.endpoint != 'login' and request.endpoint != 'signup' and request.endpoint != 'verify' and request.endpoint != 'forgot_password' and request.endpoint != 'confirmation':
        email, password = session.get('email'), session.get('password')
        user_data = User.query.all()
        for user in user_data:
            if (email == user.email):
                if (password == user.password):
                    return
                else:
                    return redirect('/login') 
        return redirect('/login')
        
@app.route('/post/<end_url>')
def getpost(end_url):
    if request.endpoint != '/':
        post_data = AddPost.query.all()
        for post in post_data:
            if post.url == end_url:
                return render_template('post.html', title=post.title, content=post.content)
    else:
        return redirect('/')


@app.route('/addpost', methods=['POST', 'GET'])
def addpost():
    if request.method == 'POST':
        url = request.form.get('url')
        title = request.form.get('title')
        content = request.form.get('content')
        post = AddPost(url=url, title=title, content=content)
        db.session.add(post)
        db.session.commit()

    if session['email'] == 'xavom43804@plexfirm.com' and session['password'] == '0df':
        return render_template('addpost.html')
    else:
        return redirect('/')

# URLS
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/home')
def home():
    index()

# # @app.route('/python')
# def python():
#     title = Markup('Python')
#     content = Markup('''
#     ''')
#     return render_template('post.html', content=content, title=title)

@app.route('/html')
def html():
    return render_template('webpages/header/html_tutorials.html')

@app.route('/gui')
def gui():
    return render_template('webpages/header/gui.html')

@app.route('/about')
def about():
    return render_template('webpages/header/about.html')

# When User Attempts to view user contact and data
@app.route('/get-contact-info')
def get_contact_info():
    cts = Contact.query.all()
    for i in cts:
        print('\n')
        print('Full Name -', i.full_name)
        print('E-mail -', i.email)
        print('Category -', i.category)
        print('-->', i.content)
        print('\n')
    return "<h1 style='font-family:consolas; font-size:20px;'>Data is to be Shown in Console</h1>"

@app.route('/allusers/admin')
def allusers():
    email = session.get('email')
    password = session.get('password')
    if (email == 'xavom43804@plexfirm.com'):
        if (password == '0df'):
            allusers = User.query.all()
            db.session.commit()
            return render_template('user/allusers.html', allusers=allusers)
        else:
            return render_template('user/login.html')
    return render_template('user/login.html')

# Command to run WebServer with Desired Attributes
if __name__ == '__main__':
    app.run(debug=True, port=5000, threaded=True)