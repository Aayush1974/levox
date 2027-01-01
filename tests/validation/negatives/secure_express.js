/**
 * Test file with secure Express.js code (no security issues).
 * Based on OWASP secure coding practices.
 * Expected: Should NOT detect any security vulnerabilities.
 */

const express = require('express');
const helmet = require('helmet');
const rateLimit = require('express-rate-limit');
const cors = require('cors');
const validator = require('validator');
const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');
const sqlite3 = require('sqlite3').verbose();

const app = express();

// Security middleware
app.use(helmet());
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true, limit: '10mb' }));

// CORS configuration
const corsOptions = {
    origin: process.env.ALLOWED_ORIGINS?.split(',') || ['http://localhost:3000'],
    credentials: true,
    optionsSuccessStatus: 200
};
app.use(cors(corsOptions));

// Rate limiting
const limiter = rateLimit({
    windowMs: 15 * 60 * 1000, // 15 minutes
    max: 100, // limit each IP to 100 requests per windowMs
    message: 'Too many requests from this IP'
});
app.use('/api/', limiter);

// Database connection
const db = new sqlite3.Database('./secure.db');

// Input validation middleware
function validateInput(req, res, next) {
    const { username, email, password } = req.body;
    
    if (!username || !email || !password) {
        return res.status(400).json({ error: 'Missing required fields' });
    }
    
    if (!validator.isEmail(email)) {
        return res.status(400).json({ error: 'Invalid email format' });
    }
    
    if (!validator.isLength(password, { min: 8, max: 128 })) {
        return res.status(400).json({ error: 'Password must be 8-128 characters' });
    }
    
    if (!validator.matches(username, /^[a-zA-Z0-9_]{3,20}$/)) {
        return res.status(400).json({ error: 'Invalid username format' });
    }
    
    next();
}

// SQL injection prevention with parameterized queries
function createUser(req, res) {
    const { username, email, password } = req.body;
    
    // Hash password securely
    bcrypt.hash(password, 12, (err, hash) => {
        if (err) {
            return res.status(500).json({ error: 'Password hashing failed' });
        }
        
        // Use parameterized query to prevent SQL injection
        const stmt = db.prepare('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)');
        stmt.run([username, email, hash], function(err) {
            if (err) {
                return res.status(500).json({ error: 'User creation failed' });
            }
            
            res.status(201).json({ 
                message: 'User created successfully',
                userId: this.lastID 
            });
        });
        stmt.finalize();
    });
}

// Secure authentication
function authenticateUser(req, res) {
    const { email, password } = req.body;
    
    // Use parameterized query
    const stmt = db.prepare('SELECT * FROM users WHERE email = ?');
    stmt.get([email], (err, user) => {
        if (err || !user) {
            return res.status(401).json({ error: 'Invalid credentials' });
        }
        
        // Compare password securely
        bcrypt.compare(password, user.password_hash, (err, isMatch) => {
            if (err || !isMatch) {
                return res.status(401).json({ error: 'Invalid credentials' });
            }
            
            // Generate JWT token
            const token = jwt.sign(
                { userId: user.id, email: user.email },
                process.env.JWT_SECRET,
                { expiresIn: '1h' }
            );
            
            res.json({ token, userId: user.id });
        });
    });
    stmt.finalize();
}

// JWT verification middleware
function verifyToken(req, res, next) {
    const token = req.headers.authorization?.split(' ')[1];
    
    if (!token) {
        return res.status(401).json({ error: 'Access token required' });
    }
    
    try {
        const decoded = jwt.verify(token, process.env.JWT_SECRET);
        req.user = decoded;
        next();
    } catch (err) {
        return res.status(401).json({ error: 'Invalid token' });
    }
}

// Secure file upload
const multer = require('multer');
const path = require('path');

const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        cb(null, './uploads/');
    },
    filename: (req, file, cb) => {
        // Generate secure filename
        const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
        cb(null, file.fieldname + '-' + uniqueSuffix + path.extname(file.originalname));
    }
});

const fileFilter = (req, file, cb) => {
    // Allow only specific file types
    const allowedTypes = ['image/jpeg', 'image/png', 'image/gif'];
    
    if (allowedTypes.includes(file.mimetype)) {
        cb(null, true);
    } else {
        cb(new Error('Invalid file type'), false);
    }
};

const upload = multer({
    storage: storage,
    limits: {
        fileSize: 5 * 1024 * 1024 // 5MB limit
    },
    fileFilter: fileFilter
});

// Secure file upload endpoint
function uploadFile(req, res) {
    upload.single('file')(req, res, (err) => {
        if (err) {
            return res.status(400).json({ error: err.message });
        }
        
        if (!req.file) {
            return res.status(400).json({ error: 'No file uploaded' });
        }
        
        res.json({ 
            message: 'File uploaded successfully',
            filename: req.file.filename,
            size: req.file.size
        });
    });
}

// Secure logging without PII
function logActivity(req, res, next) {
    const logData = {
        timestamp: new Date().toISOString(),
        method: req.method,
        path: req.path,
        ip: req.ip,
        userAgent: req.get('User-Agent'),
        userId: req.user?.userId || 'anonymous'
    };
    
    // Log without sensitive information
    console.log('Activity:', JSON.stringify(logData));
    next();
}

// XSS prevention
function sanitizeInput(input) {
    if (typeof input !== 'string') {
        return input;
    }
    
    // Remove potentially dangerous characters
    return input
        .replace(/[<>]/g, '')
        .replace(/javascript:/gi, '')
        .replace(/on\w+=/gi, '')
        .trim();
}

// Secure response headers
app.use((req, res, next) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('X-Frame-Options', 'DENY');
    res.setHeader('X-XSS-Protection', '1; mode=block');
    res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
    next();
});

// Routes
app.post('/api/users', validateInput, createUser);
app.post('/api/auth', authenticateUser);
app.post('/api/upload', verifyToken, uploadFile);

// Error handling middleware
app.use((err, req, res, next) => {
    console.error('Error:', err.message);
    
    if (err.type === 'entity.parse.failed') {
        return res.status(400).json({ error: 'Invalid JSON' });
    }
    
    if (err.type === 'entity.too.large') {
        return res.status(413).json({ error: 'Request entity too large' });
    }
    
    res.status(500).json({ error: 'Internal server error' });
});

// 404 handler
app.use('*', (req, res) => {
    res.status(404).json({ error: 'Route not found' });
});

// Graceful shutdown
process.on('SIGTERM', () => {
    console.log('SIGTERM received, shutting down gracefully');
    db.close();
    process.exit(0);
});

process.on('SIGINT', () => {
    console.log('SIGINT received, shutting down gracefully');
    db.close();
    process.exit(0);
});

// Start server
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});

module.exports = app;
