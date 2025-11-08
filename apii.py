#Imports
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal_with, abort
from sqlalchemy.exc import IntegrityError


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
api = Api(app)

#Db Model
class CatTypesModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    breed = db.Column(db.String(80), nullable=False)
    color = db.Column(db.String(80), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    
class AgeField(fields.Raw):
    def format(self, value):
        suffix = "year old" if value == 1 else "years old"
        return f"{value} {suffix}"
    
def __repr__(self):
        return f"CatTypes(name = {self.name}, breed = {self.breed}, color = {self.color}, age = {self.age})"
    
user_args = reqparse.RequestParser()
user_args.add_argument('name', type=str, required=True, help="Name cannot be blank and must be a text")
user_args.add_argument('breed', type=str, required=True, help="Breed cannot be blank and must be a text")
user_args.add_argument('color', type=str, required=True, help="Color cannot be blank and must be a text")
user_args.add_argument('age', type=int, required=True, help="Age cannot be blank and must be an integer")

#UserFields
userFields = {
    'id': fields.Integer,
    'name': fields.String,
    'breed': fields.String,
    'color': fields.String,
    'age': AgeField()
}

#GET & POST functions
class Cat(Resource):
    @marshal_with(userFields)
    def get(self):
        try:
            users = CatTypesModel.query.all()
            return users
        except Exception as e:
            abort(500, message=str(e))
  
    @marshal_with(userFields)
    def post(self):
        args = user_args.parse_args()
        user = CatTypesModel(name=args["name"], breed=args["breed"], color=args["color"], age=args["age"])
        try:
            db.session.add(user)
            db.session.commit()
            return user, 201, {'Location': f"/api/users/{user.id}"}
        except IntegrityError as ie:
            db.session.rollback()
            abort(400, message="A cat with that name already exists")
        except Exception as e:
            db.session.rollback()
            abort(500, message=str(e))

#Specific GET & PATCH & DELETE functions          
class Cats(Resource):
    @marshal_with(userFields)
    def get(self, id):
        user = CatTypesModel.query.filter_by(id=id).first()
        if not user:
            abort(404, "Cat not found")
        return user
    
    @marshal_with(userFields)
    def patch(self, id):
        args = user_args.parse_args()
        user = CatTypesModel.query.filter_by(id=id).first()
        if not user:
            abort(404, "Cat not found")
        user.name = args["name"]
        user.breed = args["breed"]
        user.color = args["color"]
        user.age = args["age"]
        db.session.commit()
        return user
    
    @marshal_with(userFields)
    def delete(self, id):
        user = CatTypesModel.query.filter_by(id=id).first()
        if not user:
            abort(404, "User not found")
        db.session.delete(user)
        db.session.commit()
        users = CatTypesModel.query.all()
        return users

#Endpoints found here
api.add_resource(Cat, '/api/cats/')
api.add_resource(Cats, '/api/cats/<int:id>')

@app.route('/')
def home():
    return  '<h1><center><bold>Welcome to the World of Cats!</bold></center></h1>' + \
            '<p><center>Explore the various cat breeds and their characteristics!</center></p>'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
