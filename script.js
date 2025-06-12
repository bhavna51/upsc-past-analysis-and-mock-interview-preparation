// script.js - Complete JavaScript for UPSC Interview System

// Global variables
let currentInterview = null;
let studyPlanData = JSON.parse(localStorage.getItem('studyPlan')) || [];

// DOM Ready
document.addEventListener('DOMContentLoaded', function() {
    // Load any saved study plan
    if (studyPlanData.length > 0) {
        console.log('Loaded study plan from localStorage:', studyPlanData);
    }
    
    // Initialize any components
    initModal();
});

// Initialize modal functionality
function initModal() {
    const modal = document.getElementById('about-modal');
    const closeBtn = document.getElementById('close-about');
    
    // Close modal when clicking outside content
    window.addEventListener('click', function(event) {
        if (event.target === modal) {
            hideAbout();
        }
    });
    
    // Close modal with escape key
    document.addEventListener('keydown', function(event) {
        if (event.key === 'Escape' && modal.style.display === 'flex') {
            hideAbout();
        }
    });
}

// Interview Functions
function startMockInterview() {
    // In a real implementation, this would make an API call
    console.log('Starting mock interview...');
    
    fetch('/start-interview', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ interview_type: 'upsc' })
    })
    .then(response => {
        if (!response.ok) throw new Error('Network response was not ok');
        return response.json();
    })
    .then(data => {
        console.log('Interview started:', data);
        currentInterview = data.session_id;
        window.location.href = "mockinterview.html";
    })
    .catch(error => {
        console.error('Error starting interview:', error);
        // Fallback to direct navigation if API fails
        window.location.href = "mockinterview.html";
    });
}

function getNextQuestion() {
    if (!currentInterview) {
        console.error('No active interview session');
        return;
    }
    
    return fetch('/next-question', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ session_id: currentInterview })
    })
    .then(response => {
        if (!response.ok) throw new Error('Failed to get next question');
        return response.json();
    })
    .catch(error => {
        console.error('Error getting next question:', error);
        return { error: true, message: error.message };
    });
}

function evaluateResponse(question, response) {
    if (!currentInterview) {
        console.error('No active interview session');
        return Promise.reject('No active interview session');
    }
    
    return fetch('/evaluate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            session_id: currentInterview,
            question: question,
            response: response
        })
    })
    .then(response => {
        if (!response.ok) throw new Error('Evaluation failed');
        return response.json();
    })
    .catch(error => {
        console.error('Error evaluating response:', error);
        return { error: true, message: error.message };
    });
}

// Study Planner Functions
function generateStudyPlan() {
    const activities = document.getElementById('activities').value.trim();
    const studyTime = document.getElementById('studyTime').value;
    const startTime = document.getElementById('startTime').value;
    const endTime = document.getElementById('endTime').value;

    if (!startTime || !endTime) {
        alert("Please provide valid start and end times for study sessions!");
        return;
    }

    const totalHours = calculateStudyHours(startTime, endTime);
    if (totalHours <= 0) {
        alert("End time should be greater than start time!");
        return;
    }

    studyPlanData = createStudyTasks(totalHours, studyTime, activities);
    renderStudyTasks();
    document.getElementById('studyPlan').style.display = "block";
    
    // Save to localStorage immediately
    saveStudyPlanToLocal();
}

function calculateStudyHours(start, end) {
    const startTime = new Date(`2023-01-01T${start}`);
    const endTime = new Date(`2023-01-01T${end}`);
    const diff = (endTime - startTime) / (1000 * 60 * 60);
    return diff > 0 ? diff : 0;
}

function createStudyTasks(hours, studyTime, activities) {
    const subjects = [
        "Polity", "History", "Economy", 
        "Geography", "Current Affairs", 
        "Science & Technology", "Ethics"
    ];
    
    const tasks = [];
    const perTaskTime = Math.floor((hours * 60) / subjects.length);

    subjects.forEach((subject, index) => {
        tasks.push({
            id: Date.now() + index,
            name: `${subject} - Session ${index + 1} (${studyTime})`,
            completed: false,
            duration: perTaskTime,
            activities: activities,
            createdAt: new Date().toISOString()
        });
    });

    return tasks;
}

function renderStudyTasks() {
    const taskList = document.getElementById('taskList');
    taskList.innerHTML = "";

    studyPlanData.forEach((task) => {
        const taskElement = document.createElement('div');
        taskElement.className = 'task-item';
        taskElement.innerHTML = `
            <input type="checkbox" id="task-${task.id}" ${task.completed ? 'checked' : ''} 
                   onchange="updateStudyTask(${task.id})">
            <label for="task-${task.id}">
                ${task.name} (${task.duration} mins)
                <small>${new Date(task.createdAt).toLocaleDateString()}</small>
            </label>
        `;
        taskList.appendChild(taskElement);
    });

    updateStudyProgress();
}

function updateStudyTask(taskId) {
    const task = studyPlanData.find(t => t.id === taskId);
    if (task) {
        task.completed = document.getElementById(`task-${taskId}`).checked;
        updateStudyProgress();
        saveStudyPlanToLocal();
    }
}

function updateStudyProgress() {
    const completedTasks = studyPlanData.filter(task => task.completed).length;
    const totalTasks = studyPlanData.length;
    const percentage = totalTasks === 0 ? 0 : ((completedTasks / totalTasks) * 100).toFixed(2);
    
    const progressElement = document.getElementById('progress');
    progressElement.innerHTML = `
        <div class="progress-bar">
            <div class="progress-fill" style="width: ${percentage}%"></div>
        </div>
        <p>✅ ${percentage}% Complete (${completedTasks}/${totalTasks} tasks)</p>
    `;
}

function saveStudyPlanToLocal() {
    localStorage.setItem('studyPlan', JSON.stringify(studyPlanData));
}

function saveStudyPlanToServer() {
    fetch('/save-study-plan', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ tasks: studyPlanData })
    })
    .then(response => {
        if (!response.ok) throw new Error('Failed to save study plan');
        return response.json();
    })
    .then(data => {
        console.log('Study plan saved to server:', data);
        alert('Study plan saved successfully!');
    })
    .catch(error => {
        console.error('Error saving study plan:', error);
        // Fallback to localStorage
        saveStudyPlanToLocal();
        alert('Study plan saved locally (server unavailable)');
    });
}

// Utility Functions
function showAbout() {
    document.getElementById('about-modal').style.display = 'flex';
    document.body.style.overflow = 'hidden'; // Prevent scrolling
}

function hideAbout() {
    document.getElementById('about-modal').style.display = 'none';
    document.body.style.overflow = 'auto'; // Re-enable scrolling
}

function showMessage(message) {
    const messageBox = document.createElement('div');
    messageBox.className = 'message-box fade-in';
    messageBox.textContent = message;
    document.body.appendChild(messageBox);
    
    setTimeout(() => {
        messageBox.classList.add('fade-out');
        setTimeout(() => messageBox.remove(), 500);
    }, 3000);
}

// Export functions for use in other files (if using modules)
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        startMockInterview,
        getNextQuestion,
        evaluateResponse,
        generateStudyPlan,
        saveStudyPlanToServer
    };
}