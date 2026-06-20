from app import create_app
from app.models import db, User, Task
from datetime import date, timedelta

app = create_app()

def seed_database():
    with app.app_context():
        print("Resetting database...")
        db.drop_all()
        db.create_all()
        
        print("Creating demo user...")
        demo_user = User(username="demo", email="demo@example.com")
        demo_user.set_password("password123")
        db.session.add(demo_user)
        db.session.commit()
        
        user_id = demo_user.id
        today = date.today()
        
        print("Seeding sample tasks...")
        tasks = [
            Task(
                title="Complete Flask MVC architecture",
                description="Finalize blueprints, routes structure, templates layout, and verify database connections.",
                priority="High",
                category="Work",
                due_date=today + timedelta(days=1),
                status="Pending",
                user_id=user_id
            ),
            Task(
                title="Review computer science chapter 4",
                description="Study algorithms complexity analysis and solve end-of-chapter problems.",
                priority="Medium",
                category="Study",
                due_date=today + timedelta(days=3),
                status="Pending",
                user_id=user_id
            ),
            Task(
                title="Weekly groceries list",
                description="Buy milk, eggs, green veggies, fruits, chicken breast, and whole grains.",
                priority="Low",
                category="Personal",
                due_date=today - timedelta(days=1),
                status="Completed",
                user_id=user_id
            ),
            Task(
                title="Submit math assignment",
                description="Finish calculus problems sheet and upload the scanned PDF on university portal.",
                priority="High",
                category="Study",
                due_date=today - timedelta(days=2),
                status="Pending",
                user_id=user_id
            ), # Overdue
            Task(
                title="Gym workout routine",
                description="Follow leg day workout routine, including squats, lunges, and calf raises.",
                priority="Medium",
                category="Personal",
                due_date=today + timedelta(days=5),
                status="Pending",
                user_id=user_id
            ),
            Task(
                title="Clean room and organize desk",
                description="Dust off screens, arrange textbooks, and clean drawers.",
                priority="Low",
                category="Personal",
                due_date=today,
                status="Pending",
                user_id=user_id
            ),
            Task(
                title="Read self-improvement book",
                description="Read chapter 5 of Atomic Habits by James Clear.",
                priority="Low",
                category="Other",
                due_date=None,
                status="Completed",
                user_id=user_id
            ),
            Task(
                title="Prepare presentation slides",
                description="Design slide deck for next Monday's sprint review meeting.",
                priority="High",
                category="Work",
                due_date=today + timedelta(days=2),
                status="Pending",
                user_id=user_id
            ),
            Task(
                title="Update personal portfolio website",
                description="Refactor codebase, add recent projects, and optimize performance.",
                priority="Medium",
                category="Work",
                due_date=today - timedelta(days=3),
                status="Completed",
                user_id=user_id
            )
        ]
        
        db.session.bulk_save_objects(tasks)
        db.session.commit()
        print("Database successfully seeded!")

if __name__ == '__main__':
    seed_database()
