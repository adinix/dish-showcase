from flask import Flask, render_template, redirect, url_for, request, flash, abort
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField, TextAreaField, MultipleFileField, DateField
from wtforms.validators import DataRequired
from flask_wtf.file import FileAllowed
from werkzeug.utils import secure_filename
from database import Postgres
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user,logout_user,LoginManager, login_required, current_user
from datetime import date
from dotenv import load_dotenv
import os


load_dotenv()

db = Postgres(
    dbname=os.getenv("DB_NAME"),
    db_user=os.getenv("DB_USER"),
    db_password=os.getenv("DB_PASSWORD"),
    db_host=os.getenv("DB_HOST"),
    db_port=os.getenv("DB_PORT")
)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY") 

db.create_or_update_user(email=os.getenv("ADMIN_EMAIL"), password=os.getenv("ADMIN_PASSWORD"))


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")


class CreateDishForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    category = StringField("Category", validators=[DataRequired()])
    description = TextAreaField("Description", validators=[DataRequired()])
    submit = SubmitField("Add")


class DishImageForm(FlaskForm):
    images = MultipleFileField(
        "Images",
        validators=[
            FileAllowed(
                ["jpg", "png", "jpeg", "webp"],
                "Images only!"
            )
        ],
        render_kw={"accept": "image/*"}
    )
    submit = SubmitField("submit")


class EditForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired()])
    category = StringField("Category", validators=[DataRequired()])
    description = TextAreaField("Description", validators=[DataRequired()])
    images = MultipleFileField(
        "Images",
        validators=[
            FileAllowed(
                ["jpg", "png", "jpeg", "webp"],
                "Images only!"
            )
        ],
        render_kw={"accept": "image/*"}
    )
    submit = SubmitField("Submit")

login_manager = LoginManager()
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    """Load a user by their id for flask-login session management."""
    user = db.get_user_by_id(user_id)
    return user


@app.route("/login", methods=["POST", "GET"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data
        password = form.password.data
        user = db.get_user_by_email(email)
        if not user:
            flash("That email does not exist!")
            return redirect(url_for("login"))
        elif not check_password_hash(user.password_hash, password):
            flash("Incorrect password, please try again!")
            return redirect(url_for("login"))
        else:
            login_user(user)
            return redirect(url_for("dish_management"))
            
    return render_template("login.html", form=form)


@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("home"))


@app.route("/")
def home():
    current_page = 1
    req_page = request.args.get("page")
    if req_page != None:
        current_page = int(req_page)
    if current_page < 1:
        current_page = 1
        
    rows_per_page = 3
    offset = (int(current_page) - 1) * rows_per_page
    total_dishes_count = db.count_dishes()
    remainder = total_dishes_count % rows_per_page
    total_pages = (total_dishes_count // rows_per_page) + (1 if remainder > 0 else 0)
    total_dishes_list = db.query_dishes(rows_per_page, offset)
    
    for dish in total_dishes_list:
        images = db.get_dish_images(dish.id)
        dish.images = images
        
    return render_template(
        "index.html",
        dishes=total_dishes_list,
        current_page=current_page,
        total_pages=total_pages,
    )


@app.route("/admin")
@login_required
def dish_management():
    current_page = 1
    req_page = request.args.get("page")
    if req_page != None:
        current_page = int(req_page)    
    if current_page < 1:
        current_page = 1
    
    rows_per_page = 3
    total_dishes_count = db.count_dishes()
    remainder = total_dishes_count % rows_per_page
    total_pages = (total_dishes_count // rows_per_page) + (1 if remainder > 0 else 0)
    offset = (int(current_page) - 1) * rows_per_page
    total_dishes_list = db.query_dishes(rows_per_page, offset)
    return render_template(
        "admin.html",
        dishes=total_dishes_list,
        total_pages=total_pages,
        current_page=current_page,
        total_dishes_count=total_dishes_count
    )


@app.route("/dish/<id>/detail")
def dish_detail(id):
    dish = db.get_dish_by_id(id)
    images = db.get_dish_images(id)
    return render_template("detail.html", dish=dish, images=images)


@app.route("/admin/dish/new", methods=["POST", "GET"])
@login_required
def create_dish():
    dish_form = CreateDishForm()
    if dish_form.validate_on_submit():
        title = dish_form.title.data
        category = dish_form.category.data
        description = dish_form.description.data
        
        row_id = db.create_dish(
            title=title,
            category=category,
            description=description,
            date=date.today()
        )
        
        return redirect(url_for("upload_images", id=row_id))
       
    return render_template("create_dish.html",form=dish_form)


@app.route("/admin/dish/images/<id>", methods=["GET", "POST"])
@login_required
def upload_images(id):
    dish_image_form = DishImageForm()
    
    if dish_image_form.validate_on_submit():
        upload_path = os.path.join(app.root_path, "static", "images", str(id))
        if not os.path.exists(upload_path):
            os.makedirs(upload_path)
            
        images = dish_image_form.images.data
        if images:
            for file in images:
                if file.filename:
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(upload_path, filename))
                    
                    relative_path = f"images/{id}/{filename}"
                    db.save_images_path(dish_id=id, file_path=relative_path)
        
            return redirect(url_for("home"))
        
    return render_template("upload_image.html", image_form=dish_image_form)


@app.route("/admin/dish/<int:id>", methods=["POST"])
@login_required
def delete_dish(id):
    db.delete_dish(id)
    return redirect(url_for("dish_management"))


@app.route("/admin/dish/edit/<id>", methods=["POST", "GET"])
@login_required
def update_dish(id):
    edit_form = EditForm()
    dish_image_form = DishImageForm()
    
    dish = db.get_dish_by_id(id)
    edit_form.title.data = dish.title
    edit_form.category.data = dish.category
    edit_form.description.data = dish.description
    image_paths = db.get_dish_images(id)
   
    if request.method == "POST":
        upload_path = os.path.join(app.root_path, "static", "images", str(id))
        if not os.path.exists(upload_path):
            os.makedirs(upload_path)
            
        images = dish_image_form.images.data
        if images:
            for file in images:
                if file.filename:
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(upload_path, filename))
                    relative_path = f"images/{id}/{filename}"
                    db.save_images_path(dish_id=id, file_path=relative_path)
          
        db.update_dish(
            title=request.form.get("title"),
            category=request.form.get("category"),
            description=request.form.get("description"),
            id=id
        )
        
        return redirect(url_for("home"))
    
    return render_template(
        "edit.html",
        form=edit_form,
        images=image_paths,
        dish_id=id
    )


@app.route("/admin/dish/image/<id>", methods=["POST", "GET"])  
@login_required
def delete_image(id):
    result = db.get_image_by_id(id)
    relative_path = result.file_path
    full_path = os.path.join(app.root_path, "static", relative_path)
    if os.path.exists(full_path):
        os.remove(full_path)
    
    db.delete_image_by_id(id)
    
    return redirect(url_for("update_dish", id=result.dish_id))
    
    
if __name__ == "__main__":
    app.run(debug=True, port=8000, host="0.0.0.0")
