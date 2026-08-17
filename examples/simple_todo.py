import json
import os
import click

# Store todo.json in the same directory as this script
TODO_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'todo.json')

def load_todos():
    if not os.path.exists(TODO_FILE):
        return []
    try:
        with open(TODO_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []

def save_todos(todos):
    with open(TODO_FILE, 'w', encoding='utf-8') as f:
        json.dump(todos, f, indent=2, ensure_ascii=False)

@click.group()
def cli():
    """Simple Todo List Manager (Add, List, Delete)"""
    pass

@cli.command()
@click.argument('task')
def add(task):
    """Add a new task to the list."""
    todos = load_todos()
    # Calculate new ID
    new_id = 1
    if todos:
        new_id = max(t['id'] for t in todos) + 1
    
    todos.append({
        'id': new_id,
        'task': task
    })
    save_todos(todos)
    click.echo(f"✅ Added task #{new_id}: {task}")

@cli.command(name='list')
def list_tasks():
    """List all tasks."""
    todos = load_todos()
    if not todos:
        click.echo("No tasks found.")
        return
    
    click.echo("📋 Todo List:")
    click.echo("-" * 20)
    for t in todos:
        click.echo(f"{t['id']}: {t['task']}")
    click.echo("-" * 20)

@cli.command()
@click.argument('task_id', type=int)
def delete(task_id):
    """Delete a task by ID."""
    todos = load_todos()
    
    # Find if task exists
    task_exists = False
    new_todos = []
    for t in todos:
        if t['id'] == task_id:
            task_exists = True
            click.echo(f"🗑️  Deleted task #{task_id}: {t['task']}")
        else:
            new_todos.append(t)
            
    if not task_exists:
        click.echo(f"❌ Task #{task_id} not found.")
    else:
        save_todos(new_todos)

if __name__ == '__main__':
    cli()
