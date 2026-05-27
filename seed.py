import sys
import os
sys.modules["google._upb._message"] = None
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

from app import create_app
from app.models.user import User
from app.models.finance import FinanceCategory, FinanceSubcategory
from app.models.health import HealthExercise
from sqlalchemy import select
import bcrypt

def seed_database():
    app = create_app()
    container = app.container
    
    print("Seeding database...")
    
    with container.db.session() as session:
        # 1. Seed default user
        admin = session.execute(
            select(User).where(User.username == "admin")
        ).scalar_one_or_none()
        
        if not admin:
            print("Creating default user 'admin' with password 'password123'...")
            password_bytes = "password123".encode('utf-8')
            salt = bcrypt.gensalt()
            password_hash = bcrypt.hashpw(password_bytes, salt).decode('utf-8')
            
            admin = User(username="admin", password_hash=password_hash)
            session.add(admin)
            session.flush() # get admin.id
        else:
            print("Default user 'admin' already exists.")
            
        # 2. Seed Finance Categories & Subcategories
        default_categories = {
            "Housing": {
                "type": "expense",
                "subcategories": ["Rent", "Electricity", "Water", "Internet", "Maintenance"]
            },
            "Food": {
                "type": "expense",
                "subcategories": ["Groceries", "Restaurants", "Coffee", "Delivery"]
            },
            "Transport": {
                "type": "expense",
                "subcategories": ["Fuel", "Public Transport", "Taxi/Uber", "Car Maintenance"]
            },
            "Entertainment": {
                "type": "expense",
                "subcategories": ["Movies", "Gym Membership", "Games", "Streaming Services"]
            },
            "Salary": {
                "type": "income",
                "subcategories": ["Primary Job", "Freelance", "Investment Returns"]
            }
        }
        
        for cat_name, details in default_categories.items():
            category = session.execute(
                select(FinanceCategory).where(
                    FinanceCategory.user_id == admin.id,
                    FinanceCategory.name == cat_name
                )
            ).scalar_one_or_none()
            
            if not category:
                print(f"Creating finance category: {cat_name}")
                category = FinanceCategory(
                    user_id=admin.id,
                    name=cat_name,
                    type=details["type"]
                )
                session.add(category)
                session.flush()
            
            for sub_name in details["subcategories"]:
                subcategory = session.execute(
                    select(FinanceSubcategory).where(
                        FinanceSubcategory.category_id == category.id,
                        FinanceSubcategory.name == sub_name
                    )
                ).scalar_one_or_none()
                
                if not subcategory:
                    print(f"  Creating subcategory: {sub_name} under {cat_name}")
                    subcategory = FinanceSubcategory(
                        category_id=category.id,
                        name=sub_name
                    )
                    session.add(subcategory)
        
        # 3. Seed Gym Exercises Catalog
        default_exercises = [
            # Chest
            {"name": "Flat Barbell Bench Press", "category": "chest", "machine_name": "Flat Bench Rack", "notes": "Target: Mid Chest"},
            {"name": "Incline Dumbbell Bench Press", "category": "chest", "machine_name": "Incline Adjustable Bench", "notes": "Target: Upper Chest"},
            {"name": "Cable Crossover Flys", "category": "chest", "machine_name": "Cable Crossover Tower", "notes": "Target: Inner/Lower Chest"},
            # Back
            {"name": "Weighted Pull-up", "category": "back", "machine_name": "Pull-up Bar", "notes": "Target: Lats"},
            {"name": "Lat Pulldown", "category": "back", "machine_name": "Lat Pulldown Machine", "notes": "Target: Lats & Upper Back"},
            {"name": "Bent Over Barbell Row", "category": "back", "machine_name": "Barbell", "notes": "Target: Upper Back & Rhomboids"},
            # Legs
            {"name": "Barbell Back Squat", "category": "legs", "machine_name": "Squat Rack", "notes": "Target: Quads & Glutes"},
            {"name": "Leg Press", "category": "legs", "machine_name": "45-Degree Leg Press", "notes": "Target: Quads"},
            {"name": "Romanian Deadlift", "category": "legs", "machine_name": "Barbell", "notes": "Target: Hamstrings & Glutes"},
            # Shoulders
            {"name": "Seated Dumbbell Shoulder Press", "category": "shoulders", "machine_name": "Seated Bench", "notes": "Target: Front/Side Delts"},
            {"name": "Dumbbell Lateral Raise", "category": "shoulders", "machine_name": "Dumbbells", "notes": "Target: Side Delts"},
            # Arms
            {"name": "Barbell Bicep Curl", "category": "arms", "machine_name": "EZ Bar", "notes": "Target: Biceps"},
            {"name": "Tricep Overhead Cable Extension", "category": "arms", "machine_name": "Cable Pulley", "notes": "Target: Triceps"}
        ]
        
        for ex in default_exercises:
            exercise = session.execute(
                select(HealthExercise).where(HealthExercise.name == ex["name"])
            ).scalar_one_or_none()
            
            if not exercise:
                print(f"Creating exercise: {ex['name']}")
                exercise = HealthExercise(
                    name=ex["name"],
                    category=ex["category"],
                    machine_name=ex["machine_name"],
                    notes=ex["notes"]
                )
                session.add(exercise)
                
        session.commit()
        print("Database seeded successfully!")

if __name__ == "__main__":
    seed_database()
