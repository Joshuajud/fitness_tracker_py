async function handleLogin() {
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const messageElement = document.getElementById('message');

    try {
        console.log('Attempting login with:', email, password);
        const res = await fetch('http://localhost:8080/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        const data = await res.json();

        if (res.ok) {
            
            localStorage.setItem('token', data.token);
            messageElement.textContent = 'Login successful!';
            messageElement.style.color = 'green';
            setTimeout(() => {
                document.getElementById('login-container').style.display = 'none';
                document.getElementById('info-container').style.display = 'block';
            }, 1000);
        } else {
            messageElement.textContent = data.message;
            messageElement.style.color = 'red';
        }
    } catch (error) {
        console.error('Login error:', error);
        messageElement.textContent = 'Login failed! Check server connection.';
        messageElement.style.color = 'red';
    }
}

async function submitInfo() {
    const fullname = document.getElementById('fullname').value;
    const email = document.getElementById('user-email').value;
    const gender = document.getElementById('gender').value;
    const phone = document.getElementById('phone').value;
    const address = document.getElementById('address').value;

    try {
        const res = await fetch('http://localhost:8080/save-info', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ fullname, email, gender, phone, address })
        });
        if (res.ok) {
            alert('Information submitted successfully!');
            window.location.href = 'main.html';
        }
    } catch (error) {
        alert('Failed to submit information.');
    }
}

// Backend (server.js - Node.js with Express)
const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const app = express();
const PORT = 5000;

app.use(cors());
app.use(bodyParser.json());

const users = [
    { email: 'user@example.com', password: 'password123' }
];

app.post('/login', (req, res) => {
    const { email, password } = req.body;
    console.log('Login attempt:', email, password);
    const user = users.find(u => u.email === email && u.password === password);
    if (user) {
        console.log('Login successful for:', email);
        res.json({ token: 'dummy-token' });
    } else {
        console.log('Invalid login attempt:', email);
        res.status(401).json({ message: 'Invalid credentials' });
    }
});

app.post('/save-info', (req, res) => {
    console.log('Received Personal Info:', req.body);
    res.json({ message: 'Personal info saved successfully!' });
});

app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
});
