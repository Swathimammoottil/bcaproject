import numpy as np
import pandas as pd
from flask import Flask, request, jsonify, render_template
import pickle

app = Flask(__name__)

from flaskext.mysql import MySQL
from flask import (Flask, request, session, g, redirect, url_for, abort, render_template, flash, Response)
mysql = MySQL()
app = Flask(__name__,static_folder='static')
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = ''
app.config['MYSQL_DATABASE_DB'] = 'diabetis'
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
mysql.init_app(app)
app = Flask(__name__)

@app.route('/register',methods = ["GET","POST"])
def register():
    if request.method == 'POST':
        User_name = request.form['username']
        email = request.form['email']
        Password = request.form['password']
        cpass = request.form['confirm_password']
        if User_name=="" or email=="" or Password=="" or cpass=="":
            return "Please Fill all fileds"
        if cpass!=Password:
            return "Passoword missmatch"
        qry = " INSERT INTO `user_details` ( user_name,email, password ) values " 
        qry += "('"+User_name +"','"+email +"','"+Password +"')"
        conn = mysql.connect()
        cursor = conn.cursor()
        cursor.execute(qry)
        conn.commit()
        return redirect(url_for('home'))
    return render_template('registration.html')

@app.route('/',methods = ["GET","POST"])
def index():
    if request.method =="POST":
        email = request.form["username"]
        password = request.form["password"]
        cursor = mysql.connect().cursor()
        cursor.execute("SELECT * from user_details where email='" + email + "' and password='" + password + "'")
        print("SELECT * from user_details where email='" + email + "' and password='" + password + "'")
        data = cursor.fetchone()
        if data is None:
            return "Username or Password is wrong"
        else:
            return redirect(url_for('home'))
       
        
    else:
        return render_template('logIn.html')


@app.route('/login',methods = ["GET","POST"])
def login():
    if request.method =="POST":
        email = request.form["username"]
        password = request.form["password"]
        cursor = mysql.connect().cursor()
        cursor.execute("SELECT * from user_details where email='" + email + "' and password='" + password + "'")
        print("SELECT * from user_details where email='" + email + "' and password='" + password + "'")
        data = cursor.fetchone()
        if data is None:
            return "Username or Password is wrong"
        else:
            return redirect(url_for('home'))
       
        
    else:
        return render_template('logIn.html')

model = pickle.load(open('model.pkl', 'rb'))

dataset = pd.read_csv('diabetes.csv')

dataset_X = dataset.iloc[:,[1, 2, 5, 7]].values

from sklearn.preprocessing import MinMaxScaler
sc = MinMaxScaler(feature_range = (0,1))
dataset_scaled = sc.fit_transform(dataset_X)


@app.route('/home')
def home():
    return render_template('index.html')

@app.route('/predict',methods=['POST'])
def predict():
    '''
    For rendering results on HTML GUI
    '''
    float_features = [float(x) for x in request.form.values()]
    final_features = [np.array(float_features)]
    prediction = model.predict( sc.transform(final_features) )

    if prediction == 1:
        pred = "You have Diabetes, please consult a Doctor."
    elif prediction == 0:
        pred = "You don't have Diabetes."
    output = pred

    return render_template('index.html', prediction_text='{}'.format(output))

if __name__ == "__main__":
    app.run(debug=True)
