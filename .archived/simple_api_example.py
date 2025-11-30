from flask import Flask, request, jsonify
from datetime import datetime
import uuid

app = Flask(__name__)

# In-memory storage for tasks (in a real app, this would be a database)
tasks = []

# Helper function to find a task by ID
def find_task_by_id(task_id):
    for task in tasks:
        if task['id'] == task_id:
            return task
    return None

# GET /api/v1/tasks - Get all tasks
@app.route('/api/v1/tasks', methods=['GET'])
def get_tasks():
    status_filter = request.args.get('status')
    
    filtered_tasks = tasks
    if status_filter:
        filtered_tasks = [task for task in tasks if task['status'] == status_filter]
    
    return jsonify({'tasks': filtered_tasks}), 200

# GET /api/v1/tasks/<id> - Get a specific task
@app.route('/api/v1/tasks/<task_id>', methods=['GET'])
def get_task(task_id):
    task = find_task_by_id(task_id)
    if task is None:
        return jsonify({'error': {'code': 'TASK_NOT_FOUND', 'message': 'Task not found'}}), 404
    
    return jsonify(task), 200

# POST /api/v1/tasks - Create a new task
@app.route('/api/v1/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    
    # Validate required fields
    if not data or 'title' not in data:
        return jsonify({'error': {'code': 'INVALID_REQUEST', 'message': 'Title is required'}}), 400
    
    new_task = {
        'id': str(uuid.uuid4()),
        'title': data['title'],
        'description': data.get('description', ''),
        'status': data.get('status', 'pending'),
        'created_at': datetime.utcnow().isoformat(),
        'updated_at': datetime.utcnow().isoformat()
    }
    
    tasks.append(new_task)
    return jsonify(new_task), 201

# PUT /api/v1/tasks/<id> - Update a task
@app.route('/api/v1/tasks/<task_id>', methods=['PUT'])
def update_task(task_id):
    task = find_task_by_id(task_id)
    if task is None:
        return jsonify({'error': {'code': 'TASK_NOT_FOUND', 'message': 'Task not found'}}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'error': {'code': 'INVALID_REQUEST', 'message': 'Request body must be JSON'}}), 400
    
    # Update task fields
    if 'title' in data:
        task['title'] = data['title']
    if 'description' in data:
        task['description'] = data['description']
    if 'status' in data:
        if data['status'] in ['pending', 'completed']:
            task['status'] = data['status']
        else:
            return jsonify({'error': {'code': 'INVALID_STATUS', 'message': 'Status must be pending or completed'}}), 400
    
    task['updated_at'] = datetime.utcnow().isoformat()
    
    return jsonify(task), 200

# DELETE /api/v1/tasks/<id> - Delete a task
@app.route('/api/v1/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    global tasks
    initial_length = len(tasks)
    tasks = [task for task in tasks if task['id'] != task_id]
    
    if len(tasks) == initial_length:
        return jsonify({'error': {'code': 'TASK_NOT_FOUND', 'message': 'Task not found'}}), 404
    
    return '', 204

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)