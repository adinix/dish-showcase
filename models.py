from flask_login import UserMixin


class User(UserMixin):
    """Represents an admin user."""
    def __init__(self, id, username, password):
        self.id = id
        self.username = username
        self.password_hash = password
        

class Dish():
    """Represent a dish with its details and list image paths."""
    def __init__(self,id, title, category, description, date, images=[]):
        self.id = id
        self.title = title
        self.category = category
        self.description = description
        self.date = date
        self.images = []
    
        
class ImagePath():
    """Represent a file path for dish image."""
    def __init__(self,id, dish_id, file_path):
        self.id = id
        self.dish_id = dish_id
        self.file_path = file_path