from flask import Flask,request,render_template,redirect,url_for,session
import pickle
from surprise import SVD,Reader,Dataset
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
movies=pd.read_csv(r"C:\Users\desai\OneDrive\Desktop\niti\Dataset\archive\movies.csv")
ratings=pd.read_csv(r"C:\Users\desai\OneDrive\Desktop\niti\Dataset\archive\ratings.csv")
tag=pd.read_csv(r"C:\Users\desai\OneDrive\Desktop\niti\Dataset\archive\tags.csv")
with open('svd_model.pkl','rb') as f:
    svd=pickle.load(f)
def recommend_svd(user_id,n=10):
    prediction=[]
    for movie in movies['movieId']:
        predict=svd.predict(user_id,movie).est
        prediction.append((movie,predict))
    top_n=sorted(prediction,key=lambda x: x[1],reverse=True)[:n]
    print(f"Top {n} recommendation for User {user_id}:")
    titles=[]
    for movie,score in top_n:
        title=movies[movies['movieId']==movie]['title'].values[0]
        titles.append(title)
        #print("-",title,f"(pred {score:.2f})")
    return titles
app=Flask(__name__)
app.secret_key='12345'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///recommendations.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db=SQLAlchemy(app)
class User(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(80),unique=True,nullable=False)

class User_recommendation_table(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,nullable=False)
    movie_titles=db.Column(db.Text,nullable=False)
#@app.route('/')
#def home_page():
#    return render_template('welcome.html')
@app.route('/')
def home():
    if request.method=='POST':
        username=request.form['username']
        user=User.query.filter_by(username=username).first()
        if user:
            session['user_id']=user.id
            recommendations=recommend_svd(user.id,n=10)
            return render_template('recommend.html',recommendations=recommendations,username=username)
        else:
            error="Username not found! Please Register first."
            return render_template('welcome.html',error=error)
    return render_template('welcome.html')
        
@app.route('/login',methods=['GET','POST'])
def login():
    #user_id=request.args.get('user_id')
    if request.method=='POST':
        username=request.form.get('username')
        user=User.query.filter_by(username=username).first()
        if user:
            session['user_id']=user.id
            print("Login Successful")
            return redirect(url_for('recommend'))
        else:
            print("Username not found! Kindly register first.")
    return render_template('login.html')
@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        username=request.form['username']
        existing_user=User.query.filter_by(username=username).first()
        if existing_user:
            print("Username already exists ! Please choose another username")
            return render_template('register.html')
        else:
            new_user=User(username=username)
            db.session.add(new_user)
            db.session.commit()
            user_id=new_user.id
            return redirect(url_for('login'))
    return render_template('register.html')
@app.route('/recommend',methods=['GET','POST'])
def recommend():
    user_id=session.get('user_id')
    recommendations=None
    if user_id :
        recommendations=recommend_svd(user_id,n=10)
    return render_template('recommend.html',recommendations=recommendations)
#        rec_db=",".join(recommendations)
#        existing=User_recommendation_table.query.filter_by(user_id=user_id).first()
#        if existing:
#            existing.movie_titles=rec_db
#        else:
#            new_db=User_recommendation_table(user_id=user_id,movie_titles=rec_db)
#            db.session.add(new_db)
#        db.session.commit()
#    return render_template('recommend.html',recommendations=recommendations,user_id=user_id)
if __name__=='__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)