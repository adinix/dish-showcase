import psycopg2
from models import User, Dish, ImagePath
from werkzeug.security import generate_password_hash, check_password_hash


class Store:
    def __init__(self):
        pass
    
    def create_or_update_user(self, username, password):
        pass
    
    def get_user_by_email(self, email):
        pass
    
    def get_user_by_id(self, id):
        pass
    
    def create_dish(self, title, category, description, date):
        pass
    
    def query_dishes(self, rows_per_page, offset):
        pass
    
    def count_dishes(self):
        pass
    
    def get_dish_by_id(self, id):
        pass
    
    def update_dish(self, id, title, category, description):
        pass
    
    def delete_dish(self, id):
        pass
    
    def save_images_path(self, dish_id, file_path):
        pass
    
    def query_images(self, id):
        pass
    
    def get_dish_images(self, dish_id):
        pass
    
    def get_image_by_id(self, id):
        pass
    
    def delete_image_by_id(self, id):
        pass
        
        
class Postgres(Store):
    def __init__(self, dbname, db_user, db_password, db_host, db_port):
        self.conn = psycopg2.connect(
            dbname = dbname,
            user = db_user,
            password = db_password,
            host = db_host,
            port = db_port
        )
    def create_or_update_user(self, email, password):
        """Create a new admin user or update the password if user already exists."""
        hash_and_salted_pass = generate_password_hash(password, method="scrypt", salt_length=8)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO admins (username, password_hash) VALUES (%s, %s)"
                " ON CONFLICT (username) DO UPDATE SET password_hash=%s", 
                (email, hash_and_salted_pass, hash_and_salted_pass)
            )
            self.conn.commit()
    
    def get_user_by_email(self, email):
        """Retrieve an admin user by their email address."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id, username, password_hash FROM admins WHERE username=%s",
                (email,)
            )
            row = cur.fetchone()
            if row is None:
                return None
            user = User(row[0], row[1], row[2])
            return user
    
    def get_user_by_id(self, id):
        """Retrieve and admin user by their id."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id, username, password_hash FROM admins WHERE id=%s",
                (id,)
            )
            row = cur.fetchone()
            if row is None:
                return None
            user = User(row[0], row[1], row[2])
            return user
    
    def create_dish(self, title, category, description, date):
        """Create a new dish and return its id."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO dishes (title, category, description, created_at)" 
                " VALUES (%s, %s, %s, %s) RETURNING id",
                (title, category, description, date)
            )
            id_of_new_row = cur.fetchone()[0]
            self.conn.commit()
            cur.close()
            return id_of_new_row
            
    def query_dishes(self, rows_per_page, offset):
        """Retrieve a paginated list of dishes."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id, title, category, description, created_at FROM dishes"
                " LIMIT %s OFFSET %s",
                (rows_per_page, offset))
            rows = cur.fetchall()
            dishes_object_list = []
            for row in rows:
                dish = Dish(row[0], row[1], row[2], row[3], row[4])
                dishes_object_list.append(dish)
            return dishes_object_list
        
    def count_dishes(self):
        """Return the total number of dishes."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM dishes")
            count = cur.fetchone()[0]
            return count
        
    def get_dish_by_id(self, id):
        """Retrieve a dish by its id."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id, title, category, description, created_at"
                " FROM dishes WHERE id=%s",
                (id,)
            )
            row = cur.fetchone()
            if row is None:
                return None
            dish = Dish(row[0], row[1], row[2], row[3], row[4])
            return dish
                
    def update_dish(self, id, title, category, description):
        """Update an existing dish's details."""
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE dishes SET title=%s, category=%s, description=%s"
                " WHERE id=%s",
                (title, category, description, id)
                )
            self.conn.commit()
      
    def delete_dish(self, id):
        """Delete an existing dish by its id."""
        with self.conn.cursor() as cur:
            cur.execute('DELETE FROM dishes WHERE id=%s', (id,))
            self.conn.commit()
            cur.close()
            
    def save_images_path(self, dish_id, file_path):
        """Save an image file path for a dish."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO dish_images (dish_id, file_path) VALUES (%s, %s)",
                (dish_id, file_path)
            )
            self.conn.commit()
          
    def get_dish_images(self, dish_id):
        """Retrieve all image paths for a specific """
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id, dish_id, file_path FROM dish_images"
                " WHERE dish_id=%s",
                (dish_id,)
            )
            rows = cur.fetchall()
            image_path_list_object = []
            for row in rows:
                image_path = ImagePath(row[0], row[1], row[2])
                image_path_list_object.append(image_path)
            return image_path_list_object
        
    def get_image_by_id(self, id):
        """Retrieve an image path by its id"""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id, dish_id, file_path FROM dish_images"
                " WHERE id=%s",
                (id,)
            )
            row = cur.fetchone()
            if row is None:
                return None
            image_path = ImagePath(row[0], row[1], row[2])
            return image_path
    
    def delete_image_by_id(self, id):
        """Delete an image path by its id."""
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM dish_images WHERE id=%s", (id,))
            self.conn.commit()
            cur.close()
            