// Function to update the live clock in the header
function updateClock() {
    const now = new Date();
    const timeString = now.toLocaleTimeString('en-GB', { hour12: false });
    const dateString = now.toLocaleDateString('en-GB', {
        weekday: 'long',
        day: 'numeric',
        month: 'long',
        year: 'numeric'
    });

    if (document.getElementById('liveTime')) {
        document.getElementById('liveTime').textContent = timeString;
    }
    if (document.getElementById('liveDate')) {
        document.getElementById('liveDate').textContent = dateString;
    }
}

// Function to fetch and display tasks for the logged-in user
function loadTasks() {
    fetch('/tasks')
        .then(response => {
            if (response.status === 401) {
                // If unauthorized, the session might have expired
                window.location.href = '/login';
                return [];
            }
            return response.json();
        })
        .then(tasks => {
            const taskList = document.getElementById('taskList');
            const emptyState = document.getElementById('emptyState');
            const taskCount = document.getElementById('taskCount');

            taskList.innerHTML = '';
            taskCount.textContent = `${tasks.length} task${tasks.length !== 1 ? 's' : ''}`;

            if (tasks.length === 0) {
                emptyState.style.display = 'flex';
                return;
            }

            emptyState.style.display = 'none';

            tasks.forEach(task => {
                const li = document.createElement('li');
                li.className = `task-item priority-${task.priority.toLowerCase()}`;

                li.innerHTML = `
                    <div class="task-info">
                        <span class="priority-dot"></span>
                        <div class="task-details">
                            <h3>${task.task_name}</h3>
                            <p><i class="fa-regular fa-calendar"></i> ${task.due_date} | <i class="fa-regular fa-clock"></i> ${task.due_time}</p>
                            <p class="task-email-tag"><i class="fa-solid fa-envelope"></i> ${task.email}</p>
                        </div>
                    </div>
                    <div class="task-actions">
                        <button class="btn-icon delete-btn" onclick="deleteTask(${task.id})">
                            <i class="fa-solid fa-trash"></i>
                        </button>
                    </div>
                `;
                taskList.appendChild(li);
            });
        })
        .catch(error => console.error('Error loading tasks:', error));
}

// Function to add a new task
function addTask() {
    const taskInput = document.getElementById('taskInput');
    const taskDate = document.getElementById('taskDate');
    const taskTime = document.getElementById('taskTime');
    const taskEmail = document.getElementById('taskEmail'); // Required for updated app.py
    const taskPriority = document.getElementById('taskPriority');

    // Validation
    if (!taskInput.value || !taskDate.value || !taskTime.value || !taskEmail.value) {
        alert("Please fill in all fields, including the notification email!");
        return;
    }

    const taskData = {
        task_name: taskInput.value,
        due_date: taskDate.value,
        due_time: taskTime.value,
        email: taskEmail.value, // Make sure this variable actually has the email
        priority: taskPriority.value
    };

    fetch('/tasks', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(taskData)
        })
        .then(response => {
            if (response.ok) {
                // Clear inputs
                taskInput.value = '';
                taskDate.value = '';
                taskTime.value = '';
                taskEmail.value = '';
                // Refresh list
                loadTasks();
            } else {
                alert("Failed to add task. Please make sure you are logged in.");
            }
        })
        .catch(error => console.error('Error adding task:', error));
}

// Function to delete a specific task
function deleteTask(taskId) {
    if (!confirm("Are you sure you want to delete this task?")) return;

    fetch(`/tasks/${taskId}`, { method: 'DELETE' })
        .then(response => {
            if (response.ok) {
                loadTasks();
            }
        })
        .catch(error => console.error('Error deleting task:', error));
}

// Initialize the dashboard
document.addEventListener('DOMContentLoaded', () => {
    // Start Clock
    setInterval(updateClock, 1000);
    updateClock();

    // Attach click event to Add Button
    const addBtn = document.getElementById('addBtn');
    if (addBtn) {
        addBtn.addEventListener('click', addTask);
    }

    // Load initial tasks
    loadTasks();
});