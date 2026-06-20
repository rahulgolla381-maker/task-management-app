from datetime import date, datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import db, Task
from app.routes.auth import login_required

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@main_bp.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    today = date.today()

    # Base query for user's tasks
    user_tasks_query = Task.query.filter_by(user_id=user_id)
    
    total_tasks = user_tasks_query.count()
    completed_tasks = user_tasks_query.filter_by(status='Completed').count()
    pending_tasks = user_tasks_query.filter_by(status='Pending').count()
    
    # Overdue tasks are Pending and due date is in the past
    overdue_tasks = user_tasks_query.filter(
        Task.status == 'Pending',
        Task.due_date < today
    ).count()

    # Completion percentage
    completion_percentage = round((completed_tasks / total_tasks * 100), 1) if total_tasks > 0 else 0

    # Chart data - Priority
    low_priority = user_tasks_query.filter_by(priority='Low').count()
    medium_priority = user_tasks_query.filter_by(priority='Medium').count()
    high_priority = user_tasks_query.filter_by(priority='High').count()

    # Chart data - Category
    personal_cat = user_tasks_query.filter_by(category='Personal').count()
    work_cat = user_tasks_query.filter_by(category='Work').count()
    study_cat = user_tasks_query.filter_by(category='Study').count()
    other_cat = user_tasks_query.filter_by(category='Other').count()

    # Quick list of upcoming pending tasks (sorted in Python to keep None/null due dates last)
    all_pending = user_tasks_query.filter_by(status='Pending').all()
    upcoming_tasks = sorted(
        all_pending,
        key=lambda t: (t.due_date is None, t.due_date)
    )[:5]

    return render_template(
    'dashboard.html',
    total_tasks=total_tasks,
    completed_tasks=completed_tasks,
    pending_tasks=pending_tasks,
    overdue_tasks=overdue_tasks,
    completion_percentage=completion_percentage,
    chart_priority={
        'Low': low_priority,
        'Medium': medium_priority,
        'High': high_priority
    },
    chart_status={
        'Completed': completed_tasks,
        'Pending': pending_tasks
    },
    chart_category={
        'Personal': personal_cat,
        'Work': work_cat,
        'Study': study_cat,
        'Other': other_cat
    },
    upcoming_tasks=upcoming_tasks,
    today=today
)

@main_bp.route('/tasks')
@login_required
def tasks():
    user_id = session['user_id']
    
    # Get filters
    search_query = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()
    priority_filter = request.args.get('priority', '').strip()
    category_filter = request.args.get('category', '').strip()
    
    page = request.args.get('page', 1, type=int)
    per_page = 6  # Fits responsive grids nicely
    
    query = Task.query.filter_by(user_id=user_id)
    
    # Apply filters
    if search_query:
        query = query.filter(Task.title.like(f'%{search_query}%'))
        
    if status_filter:
        query = query.filter(Task.status == status_filter)
        
    if priority_filter:
        query = query.filter(Task.priority == priority_filter)
        
    if category_filter:
        query = query.filter(Task.category == category_filter)
        
    # Sort: pending tasks first, then by due date asc, then by created_at desc
    query = query.order_by(
        Task.status.desc(),  # 'Pending' > 'Completed' alphabetically/sorting
        Task.due_date.asc(),
        Task.created_at.desc()
    )
    
    # Pagination
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    tasks_list = pagination.items
    
    return render_template(
        'tasks.html',
        tasks=tasks_list,
        pagination=pagination,
        search_query=search_query,
        status_filter=status_filter,
        priority_filter=priority_filter,
        category_filter=category_filter
    )

@main_bp.route('/tasks/create', methods=['POST'])
@login_required
def create_task():
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    priority = request.form.get('priority', 'Medium')
    category = request.form.get('category', 'Personal')
    due_date_str = request.form.get('due_date', '')
    
    if not title:
        flash('Task title is required.', 'danger')
        return redirect(url_for('main.tasks'))
        
    due_date = None
    if due_date_str:
        try:
            due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid due date format.', 'danger')
            return redirect(url_for('main.tasks'))
            
    new_task = Task(
        title=title,
        description=description,
        priority=priority,
        category=category,
        due_date=due_date,
        status='Pending',
        user_id=session['user_id']
    )
    
    try:
        db.session.add(new_task)
        db.session.commit()
        flash('Task created successfully!', 'success')
    except Exception:
        db.session.rollback()
        flash('An error occurred while creating the task.', 'danger')
        
    return redirect(url_for('main.tasks'))

@main_bp.route('/tasks/update/<int:id>', methods=['POST'])
@login_required
def update_task(id):
    task = Task.query.filter_by(id=id, user_id=session['user_id']).first_or_404()
    
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    priority = request.form.get('priority', 'Medium')
    category = request.form.get('category', 'Personal')
    due_date_str = request.form.get('due_date', '')
    status = request.form.get('status', 'Pending')
    
    if not title:
        flash('Task title is required.', 'danger')
        return redirect(url_for('main.tasks'))
        
    due_date = None
    if due_date_str:
        try:
            due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid due date format.', 'danger')
            return redirect(url_for('main.tasks'))
            
    task.title = title
    task.description = description
    task.priority = priority
    task.category = category
    task.due_date = due_date
    task.status = status
    
    try:
        db.session.commit()
        flash('Task updated successfully!', 'success')
    except Exception:
        db.session.rollback()
        flash('An error occurred while updating the task.', 'danger')
        
    return redirect(url_for('main.tasks'))

@main_bp.route('/tasks/delete/<int:id>', methods=['POST'])
@login_required
def delete_task(id):
    task = Task.query.filter_by(id=id, user_id=session['user_id']).first_or_404()
    try:
        db.session.delete(task)
        db.session.commit()
        flash('Task deleted successfully!', 'success')
    except Exception:
        db.session.rollback()
        flash('An error occurred while deleting the task.', 'danger')
    return redirect(url_for('main.tasks'))

@main_bp.route('/tasks/toggle/<int:id>', methods=['POST'])
@login_required
def toggle_task(id):
    task = Task.query.filter_by(id=id, user_id=session['user_id']).first_or_404()
    task.status = 'Completed' if task.status == 'Pending' else 'Pending'
    try:
        db.session.commit()
        flash(f'Task marked as {task.status.lower()}.', 'success')
    except Exception:
        db.session.rollback()
        flash('An error occurred while modifying task status.', 'danger')
    return redirect(request.referrer or url_for('main.tasks'))
