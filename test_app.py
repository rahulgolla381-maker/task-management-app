import unittest
from app import create_app
from app.models import db, User, Task
from datetime import date

class TaskManagerTestCase(unittest.TestCase):
    def setUp(self):
        # Configure app for testing in-memory SQLite database
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['WTF_CSRF_ENABLED'] = False
        
        self.client = self.app.test_client()
        
        self.app_context = self.app.app_context()
        self.app_context.push()
        
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def register(self, username, email, password, confirm_password):
        return self.client.post('/register', data={
            'username': username,
            'email': email,
            'password': password,
            'confirm_password': confirm_password
        }, follow_redirects=True)

    def login(self, username_or_email, password):
        return self.client.post('/login', data={
            'username_or_email': username_or_email,
            'password': password
        }, follow_redirects=True)

    def logout(self):
        return self.client.get('/logout', follow_redirects=True)

    def test_auth_pages_redirect_unauthenticated(self):
        # Visiting protected dashboard without logging in should redirect
        response = self.client.get('/dashboard', follow_redirects=True)
        self.assertIn(b'Please log in to access this page.', response.data)
        
        # Visiting protected tasks page without logging in should redirect
        response = self.client.get('/tasks', follow_redirects=True)
        self.assertIn(b'Please log in to access this page.', response.data)

    def test_registration_and_login(self):
        # Register a new user
        response = self.register('tester', 'tester@example.com', 'password123', 'password123')
        self.assertIn(b'Registration successful! Please log in.', response.data)
        
        # Try registering an existing username
        response = self.register('tester', 'tester2@example.com', 'password123', 'password123')
        self.assertIn(b'Username already exists.', response.data)

        # Login successfully
        response = self.login('tester', 'password123')
        self.assertIn(b'Welcome back, tester!', response.data)
        
        # Test dashboard page loads successfully
        response = self.client.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Dashboard', response.data)

    def test_task_crud_operations(self):
        # Register and login
        self.register('tester', 'tester@example.com', 'password123', 'password123')
        self.login('tester', 'password123')
        
        # 1. Create Task
        response = self.client.post('/tasks/create', data={
            'title': 'Test CRUD Task',
            'description': 'Description here',
            'priority': 'High',
            'category': 'Work',
            'due_date': '2026-06-20'
        }, follow_redirects=True)
        self.assertIn(b'Task created successfully!', response.data)
        
        # Verify it exists in database
        task = Task.query.filter_by(title='Test CRUD Task').first()
        self.assertIsNotNone(task)
        self.assertEqual(task.priority, 'High')
        self.assertEqual(task.category, 'Work')
        
        # 2. Update Task
        response = self.client.post(f'/tasks/update/{task.id}', data={
            'title': 'Updated CRUD Task',
            'description': 'Updated description',
            'priority': 'Low',
            'category': 'Study',
            'due_date': '2026-06-21',
            'status': 'Completed'
        }, follow_redirects=True)
        self.assertIn(b'Task updated successfully!', response.data)
        
        # Verify updates
        task = db.session.get(Task, task.id)
        self.assertEqual(task.title, 'Updated CRUD Task')
        self.assertEqual(task.priority, 'Low')
        self.assertEqual(task.category, 'Study')
        self.assertEqual(task.status, 'Completed')

        # 3. Toggle Task Status
        response = self.client.post(f'/tasks/toggle/{task.id}', follow_redirects=True)
        task = db.session.get(Task, task.id)
        self.assertEqual(task.status, 'Pending')

        # 4. Delete Task
        response = self.client.post(f'/tasks/delete/{task.id}', follow_redirects=True)
        self.assertIn(b'Task deleted successfully!', response.data)
        self.assertIsNone(db.session.get(Task, task.id))

    def test_rest_api_endpoints(self):
        # Register user
        self.register('tester', 'tester@example.com', 'password123', 'password123')
        
        # Verify unauthorized block for APIs without session
        api_response = self.client.get('/api/tasks')
        self.assertEqual(api_response.status_code, 401)
        
        # Authenticate
        self.login('tester', 'password123')
        
        # 1. POST API - Create task
        post_data = {
            'title': 'API Task',
            'description': 'API Test Description',
            'priority': 'Medium',
            'category': 'Personal',
            'due_date': '2026-06-25'
        }
        api_response = self.client.post('/api/tasks', json=post_data)
        self.assertEqual(api_response.status_code, 201)
        task_json = api_response.get_json()
        self.assertEqual(task_json['title'], 'API Task')
        self.assertEqual(task_json['priority'], 'Medium')
        task_id = task_json['id']
        
        # 2. GET API - Retrieve all tasks
        api_response = self.client.get('/api/tasks')
        self.assertEqual(api_response.status_code, 200)
        tasks_list = api_response.get_json()
        self.assertEqual(len(tasks_list), 1)
        self.assertEqual(tasks_list[0]['id'], task_id)
        
        # 3. GET API - Retrieve single task
        api_response = self.client.get(f'/api/tasks/{task_id}')
        self.assertEqual(api_response.status_code, 200)
        self.assertEqual(api_response.get_json()['title'], 'API Task')
        
        # 4. PUT API - Update task details
        put_data = {
            'title': 'API Task Updated',
            'status': 'Completed'
        }
        api_response = self.client.put(f'/api/tasks/{task_id}', json=put_data)
        self.assertEqual(api_response.status_code, 200)
        self.assertEqual(api_response.get_json()['title'], 'API Task Updated')
        self.assertEqual(api_response.get_json()['status'], 'Completed')
        
        # 5. DELETE API - Delete task
        api_response = self.client.delete(f'/api/tasks/{task_id}')
        self.assertEqual(api_response.status_code, 200)
        self.assertIn('message', api_response.get_json())
        
        # Confirm deleted task returns 404
        api_response = self.client.get(f'/api/tasks/{task_id}')
        self.assertEqual(api_response.status_code, 404)

if __name__ == '__main__':
    unittest.main()
