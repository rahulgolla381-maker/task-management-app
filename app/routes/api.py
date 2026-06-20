import functools
from datetime import datetime
from flask import Blueprint, jsonify, request, session
from app.models import db, Task

api_bp = Blueprint('api', __name__, url_prefix='/api')

def api_login_required(view):
    @functools.wraps(view)
    def wrapped_view(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized. Please log in.'}), 401
        return view(*args, **kwargs)
    return wrapped_view

@api_bp.route('/tasks', methods=['GET'])
@api_login_required
def get_tasks():
    user_id = session['user_id']
    tasks = Task.query.filter_by(user_id=user_id).all()
    return jsonify([task.to_dict() for task in tasks])

@api_bp.route('/tasks/<int:id>', methods=['GET'])
@api_login_required
def get_task(id):
    user_id = session['user_id']
    task = Task.query.filter_by(id=id, user_id=user_id).first()
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify(task.to_dict())

@api_bp.route('/tasks', methods=['POST'])
@api_login_required
def create_task():
    user_id = session['user_id']
    data = request.get_json() or {}
    
    title = data.get('title', '').strip()
    if not title:
        return jsonify({'error': 'Title is required'}), 400
        
    description = data.get('description', '')
    priority = data.get('priority', 'Medium')
    category = data.get('category', 'Personal')
    due_date_str = data.get('due_date', '')
    
    # Priority and Category validation
    if priority not in ['Low', 'Medium', 'High']:
        return jsonify({'error': 'Priority must be Low, Medium, or High'}), 400
    if category not in ['Personal', 'Work', 'Study', 'Other']:
        return jsonify({'error': 'Category must be Personal, Work, Study, or Other'}), 400
        
    due_date = None
    if due_date_str:
        try:
            due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid due_date format. Use YYYY-MM-DD.'}), 400
            
    task = Task(
        title=title,
        description=description,
        priority=priority,
        category=category,
        due_date=due_date,
        status='Pending',
        user_id=user_id
    )
    
    try:
        db.session.add(task)
        db.session.commit()
        return jsonify(task.to_dict()), 201
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Failed to create task'}), 500

@api_bp.route('/tasks/<int:id>', methods=['PUT'])
@api_login_required
def update_task(id):
    user_id = session['user_id']
    task = Task.query.filter_by(id=id, user_id=user_id).first()
    if not task:
        return jsonify({'error': 'Task not found'}), 404
        
    data = request.get_json() or {}
    
    title = data.get('title', task.title).strip()
    if not title:
        return jsonify({'error': 'Title cannot be empty'}), 400
        
    description = data.get('description', task.description)
    priority = data.get('priority', task.priority)
    category = data.get('category', task.category)
    due_date_str = data.get('due_date', '')
    status = data.get('status', task.status)
    
    if priority not in ['Low', 'Medium', 'High']:
        return jsonify({'error': 'Priority must be Low, Medium, or High'}), 400
    if category not in ['Personal', 'Work', 'Study', 'Other']:
        return jsonify({'error': 'Category must be Personal, Work, Study, or Other'}), 400
    if status not in ['Pending', 'Completed']:
        return jsonify({'error': 'Status must be Pending or Completed'}), 400
        
    if 'due_date' in data:
        if data['due_date']:
            try:
                task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid due_date format. Use YYYY-MM-DD.'}), 400
        else:
            task.due_date = None
            
    task.title = title
    task.description = description
    task.priority = priority
    task.category = category
    task.status = status
    
    try:
        db.session.commit()
        return jsonify(task.to_dict())
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Failed to update task'}), 500

@api_bp.route('/tasks/<int:id>', methods=['DELETE'])
@api_login_required
def delete_task(id):
    user_id = session['user_id']
    task = Task.query.filter_by(id=id, user_id=user_id).first()
    if not task:
        return jsonify({'error': 'Task not found'}), 404
        
    try:
        db.session.delete(task)
        db.session.commit()
        return jsonify({'message': 'Task deleted successfully'})
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete task'}), 500
