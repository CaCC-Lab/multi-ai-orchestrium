document.addEventListener('DOMContentLoaded', function() {
    const todoInput = document.getElementById('todoInput');
    const addBtn = document.getElementById('addBtn');
    const todoList = document.getElementById('todoList');
    
    // Load tasks from localStorage if available
    let tasks = JSON.parse(localStorage.getItem('tasks')) || [];
    
    // Function to save tasks to localStorage
    function saveTasks() {
        localStorage.setItem('tasks', JSON.stringify(tasks));
    }
    
    // Function to render tasks
    function renderTasks() {
        todoList.innerHTML = '';
        
        tasks.forEach((task, index) => {
            const li = document.createElement('li');
            
            const taskText = document.createElement('span');
            taskText.className = 'task-text';
            taskText.textContent = task.text;
            if (task.completed) {
                taskText.classList.add('task-completed');
            }
            
            const buttonDiv = document.createElement('div');
            
            const completedBtn = document.createElement('button');
            completedBtn.className = 'completed-btn';
            completedBtn.textContent = task.completed ? 'Undo' : 'Complete';
            completedBtn.addEventListener('click', function() {
                tasks[index].completed = !tasks[index].completed;
                saveTasks();
                renderTasks();
            });
            
            const deleteBtn = document.createElement('button');
            deleteBtn.className = 'delete-btn';
            deleteBtn.textContent = 'Delete';
            deleteBtn.addEventListener('click', function() {
                tasks.splice(index, 1);
                saveTasks();
                renderTasks();
            });
            
            buttonDiv.appendChild(completedBtn);
            buttonDiv.appendChild(deleteBtn);
            
            li.appendChild(taskText);
            li.appendChild(buttonDiv);
            
            todoList.appendChild(li);
        });
    }
    
    // Add task function
    function addTask() {
        const text = todoInput.value.trim();
        if (text) {
            tasks.push({
                text: text,
                completed: false
            });
            saveTasks();
            renderTasks();
            todoInput.value = '';
            todoInput.focus();
        }
    }
    
    // Event listeners
    addBtn.addEventListener('click', addTask);
    
    todoInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            addTask();
        }
    });
    
    // Initial render
    renderTasks();
});