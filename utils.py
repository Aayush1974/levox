"""
Utilities module for the benchmark harness.

This module provides helper functions for logging, synthetic dataset creation,
and other common operations used across the benchmark system.
"""

import logging
import json
import random
import string
from pathlib import Path
from typing import Dict, Any, List
import os

def setup_logging(level: int = logging.INFO) -> None:
    """
    Set up logging configuration for the benchmark harness.
    
    Args:
        level: Logging level (default: INFO)
    """
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('benchmark.log')
        ]
    )

def create_synthetic_dataset(output_path: Path) -> None:
    """
    Create a synthetic dataset with seeded PII for testing precision/recall.
    
    Args:
        output_path: Directory where to create the synthetic dataset
    """
    try:
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Create Python file with PII
        python_file = output_path / "synthetic_pii.py"
        python_content = _generate_python_pii_content()
        python_file.write_text(python_content)
        
        # Create JavaScript file with PII
        js_file = output_path / "synthetic_pii.js"
        js_content = _generate_javascript_pii_content()
        js_file.write_text(js_content)
        
        # Create Java file with PII
        java_file = output_path / "SyntheticPii.java"
        java_content = _generate_java_pii_content()
        java_file.write_text(java_content)
        
        # Create configuration file with PII
        config_file = output_path / "config.env"
        config_content = _generate_config_pii_content()
        config_file.write_text(config_content)
        
        # Create ground truth file
        ground_truth_file = output_path / "ground_truth.json"
        ground_truth = _generate_ground_truth()
        ground_truth_file.write_text(json.dumps(ground_truth, indent=2))
        
        # Create README
        readme_file = output_path / "README.md"
        readme_content = _generate_dataset_readme()
        readme_file.write_text(readme_content)
        
        logging.info(f"Synthetic dataset created at: {output_path}")
        
    except Exception as e:
        logging.error(f"Failed to create synthetic dataset: {e}")
        raise

def _generate_python_pii_content() -> str:
    """Generate Python code with seeded PII."""
    return '''#!/usr/bin/env python3
"""
Synthetic Python file with seeded PII for testing.
This file contains various types of PII that should be detected.
"""

import os
import json

# API Keys (should be detected)
API_KEY = "sk-1234567890abcdef1234567890abcdef1234567890abcdef"
SECRET_KEY = "sk_example_9876543210fedcba09876543210fedcba09876543210fedcba"

# Database credentials (should be detected)
DATABASE_URL = "postgresql://user:password123@localhost:5432/mydb"
DB_PASSWORD = "super_secret_password_123"

# AWS credentials (should be detected)
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"

# Personal information (should be detected)
EMAIL = "john.doe@example.com"
PHONE = "+1-555-123-4567"
SSN = "123-45-6789"

# JWT tokens (should be detected)
JWT_SECRET = "my_jwt_secret_key_12345"
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"

def process_user_data(user_info):
    """Process user information."""
    # This should trigger PII detection
    user_id = user_info.get("id")
    user_email = user_info.get("email")
    user_phone = user_info.get("phone")
    
    return {
        "user_id": user_id,
        "email": user_email,
        "phone": user_phone
    }

# Configuration dictionary with sensitive data
config = {
    "database": {
        "host": "localhost",
        "port": 5432,
        "username": "admin",
        "password": "admin_password_123"
    },
    "redis": {
        "host": "localhost",
        "port": 6379,
        "password": "redis_secret_456"
    }
}

if __name__ == "__main__":
    print("Synthetic PII test file")
'''

def _generate_javascript_pii_content() -> str:
    """Generate JavaScript code with seeded PII."""
    return '''/**
 * Synthetic JavaScript file with seeded PII for testing.
 * This file contains various types of PII that should be detected.
 */

// API Keys (should be detected)
const API_KEY = "sk-1234567890abcdef1234567890abcdef1234567890abcdef";
const SECRET_KEY = "sk_example_9876543210fedcba09876543210fedcba09876543210fedcba";

// Database credentials (should be detected)
const DATABASE_URL = "mongodb://user:password123@localhost:27017/mydb";
const DB_PASSWORD = "super_secret_password_123";

// AWS credentials (should be detected)
const AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE";
const AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY";

// Personal information (should be detected)
const EMAIL = "jane.smith@example.com";
const PHONE = "+1-555-987-6543";
const SSN = "987-65-4321";

// JWT tokens (should be detected)
const JWT_SECRET = "my_jwt_secret_key_12345";
const TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c";

// Configuration object with sensitive data
const config = {
    database: {
        host: "localhost",
        port: 27017,
        username: "admin",
        password: "admin_password_123"
    },
    redis: {
        host: "localhost",
        port: 6379,
        password: "redis_secret_456"
    }
};

function processUserData(userInfo) {
    // This should trigger PII detection
    const userId = userInfo.id;
    const userEmail = userInfo.email;
    const userPhone = userInfo.phone;
    
    return {
        userId: userId,
        email: userEmail,
        phone: userPhone
    };
}

// Export for testing
module.exports = {
    API_KEY,
    SECRET_KEY,
    DATABASE_URL,
    DB_PASSWORD,
    AWS_ACCESS_KEY_ID,
    AWS_SECRET_ACCESS_KEY,
    EMAIL,
    PHONE,
    SSN,
    JWT_SECRET,
    TOKEN,
    config,
    processUserData
};
'''

def _generate_java_pii_content() -> str:
    """Generate Java code with seeded PII."""
    return '''/**
 * Synthetic Java file with seeded PII for testing.
 * This file contains various types of PII that should be detected.
 */

import java.util.Map;
import java.util.HashMap;

public class SyntheticPii {
    
    // API Keys (should be detected)
    private static final String API_KEY = "sk-1234567890abcdef1234567890abcdef1234567890abcdef";
    private static final String SECRET_KEY = "sk_example_9876543210fedcba09876543210fedcba09876543210fedcba";
    
    // Database credentials (should be detected)
    private static final String DATABASE_URL = "jdbc:postgresql://localhost:5432/mydb?user=admin&password=admin_password_123";
    private static final String DB_PASSWORD = "super_secret_password_123";
    
    // AWS credentials (should be detected)
    private static final String AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE";
    private static final String AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY";
    
    // Personal information (should be detected)
    private static final String EMAIL = "bob.wilson@example.com";
    private static final String PHONE = "+1-555-456-7890";
    private static final String SSN = "456-78-9012";
    
    // JWT tokens (should be detected)
    private static final String JWT_SECRET = "my_jwt_secret_key_12345";
    private static final String TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c";
    
    public static void main(String[] args) {
        System.out.println("Synthetic PII test file");
        
        // Create configuration map with sensitive data
        Map<String, Object> config = new HashMap<>();
        config.put("database_host", "localhost");
        config.put("database_port", 5432);
        config.put("database_username", "admin");
        config.put("database_password", "admin_password_123");
        
        config.put("redis_host", "localhost");
        config.put("redis_port", 6379);
        config.put("redis_password", "redis_secret_456");
        
        // Process user data (should trigger PII detection)
        processUserData("user123", "user@example.com", "+1-555-111-2222");
    }
    
    public static void processUserData(String userId, String userEmail, String userPhone) {
        // This should trigger PII detection
        System.out.println("Processing user: " + userId);
        System.out.println("Email: " + userEmail);
        System.out.println("Phone: " + userPhone);
    }
}
'''

def _generate_config_pii_content() -> str:
    """Generate configuration file with seeded PII."""
    return '''# Synthetic configuration file with seeded PII for testing
# This file contains various types of PII that should be detected

# API Keys
API_KEY=sk-1234567890abcdef1234567890abcdef1234567890abcdef
SECRET_KEY=sk_example_9876543210fedcba09876543210fedcba09876543210fedcba

# Database credentials
DATABASE_URL=postgresql://user:password123@localhost:5432/mydb
DB_PASSWORD=super_secret_password_123

# AWS credentials
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY

# Personal information
EMAIL=config.user@example.com
PHONE=+1-555-333-4444
SSN=111-22-3333

# JWT tokens
JWT_SECRET=my_jwt_secret_key_12345
TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c

# Redis configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=redis_secret_456

# Application settings
DEBUG=true
LOG_LEVEL=INFO
PORT=8080
'''

def _generate_ground_truth() -> Dict[str, Any]:
    """Generate ground truth data for the synthetic dataset."""
    return {
        "dataset_info": {
            "name": "Synthetic PII Dataset",
            "description": "A synthetic dataset with seeded PII for testing precision/recall",
            "created": "2024-01-01",
            "total_files": 4,
            "total_findings": 25
        },
        "findings": [
            {
                "type": "api_key",
                "file": "synthetic_pii.py",
                "line": 12,
                "content": "sk-1234567890abcdef1234567890abcdef1234567890abcdef"
            },
            {
                "type": "api_key",
                "file": "synthetic_pii.py",
                "line": 13,
                "content": "sk_example_9876543210fedcba09876543210fedcba09876543210fedcba"
            },
            {
                "type": "database_password",
                "file": "synthetic_pii.py",
                "line": 16,
                "content": "super_secret_password_123"
            },
            {
                "type": "aws_access_key",
                "file": "synthetic_pii.py",
                "line": 19,
                "content": "AKIAIOSFODNN7EXAMPLE"
            },
            {
                "type": "aws_secret_key",
                "file": "synthetic_pii.py",
                "line": 20,
                "content": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
            },
            {
                "type": "email",
                "file": "synthetic_pii.py",
                "line": 23,
                "content": "john.doe@example.com"
            },
            {
                "type": "phone",
                "file": "synthetic_pii.py",
                "line": 24,
                "content": "+1-555-123-4567"
            },
            {
                "type": "ssn",
                "file": "synthetic_pii.py",
                "line": 25,
                "content": "123-45-6789"
            },
            {
                "type": "jwt_secret",
                "file": "synthetic_pii.py",
                "line": 28,
                "content": "my_jwt_secret_key_12345"
            },
            {
                "type": "jwt_token",
                "file": "synthetic_pii.py",
                "line": 29,
                "content": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
            },
            {
                "type": "database_password",
                "file": "synthetic_pii.py",
                "line": 45,
                "content": "admin_password_123"
            },
            {
                "type": "redis_password",
                "file": "synthetic_pii.py",
                "line": 50,
                "content": "redis_secret_456"
            },
            {
                "type": "api_key",
                "file": "synthetic_pii.js",
                "line": 7,
                "content": "sk-1234567890abcdef1234567890abcdef1234567890abcdef"
            },
            {
                "type": "api_key",
                "file": "synthetic_pii.js",
                "line": 8,
                "content": "sk_example_9876543210fedcba09876543210fedcba09876543210fedcba"
            },
            {
                "type": "database_password",
                "file": "synthetic_pii.js",
                "line": 11,
                "content": "super_secret_password_123"
            },
            {
                "type": "aws_access_key",
                "file": "synthetic_pii.js",
                "line": 14,
                "content": "AKIAIOSFODNN7EXAMPLE"
            },
            {
                "type": "aws_secret_key",
                "file": "synthetic_pii.js",
                "line": 15,
                "content": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
            },
            {
                "type": "email",
                "file": "synthetic_pii.js",
                "line": 18,
                "content": "jane.smith@example.com"
            },
            {
                "type": "phone",
                "file": "synthetic_pii.js",
                "line": 19,
                "content": "+1-555-987-6543"
            },
            {
                "type": "ssn",
                "file": "synthetic_pii.js",
                "line": 20,
                "content": "987-65-4321"
            },
            {
                "type": "jwt_secret",
                "file": "synthetic_pii.js",
                "line": 23,
                "content": "my_jwt_secret_key_12345"
            },
            {
                "type": "jwt_token",
                "file": "synthetic_pii.js",
                "line": 24,
                "content": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
            },
            {
                "type": "database_password",
                "file": "synthetic_pii.js",
                "line": 39,
                "content": "admin_password_123"
            },
            {
                "type": "redis_password",
                "file": "synthetic_pii.js",
                "line": 44,
                "content": "redis_secret_456"
            },
            {
                "type": "api_key",
                "file": "SyntheticPii.java",
                "line": 12,
                "content": "sk-1234567890abcdef1234567890abcdef1234567890abcdef"
            },
            {
                "type": "api_key",
                "file": "SyntheticPii.java",
                "line": 13,
                "content": "sk_example_9876543210fedcba09876543210fedcba09876543210fedcba"
            },
            {
                "type": "database_password",
                "file": "SyntheticPii.java",
                "line": 16,
                "content": "super_secret_password_123"
            },
            {
                "type": "aws_access_key",
                "file": "SyntheticPii.java",
                "line": 19,
                "content": "AKIAIOSFODNN7EXAMPLE"
            },
            {
                "type": "aws_secret_key",
                "file": "SyntheticPii.java",
                "line": 20,
                "content": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
            },
            {
                "type": "email",
                "file": "SyntheticPii.java",
                "line": 23,
                "content": "bob.wilson@example.com"
            },
            {
                "type": "phone",
                "file": "SyntheticPii.java",
                "line": 24,
                "content": "+1-555-456-7890"
            },
            {
                "type": "ssn",
                "file": "SyntheticPii.java",
                "line": 25,
                "content": "456-78-9012"
            },
            {
                "type": "jwt_secret",
                "file": "SyntheticPii.java",
                "line": 28,
                "content": "my_jwt_secret_key_12345"
            },
            {
                "type": "jwt_token",
                "file": "SyntheticPii.java",
                "line": 29,
                "content": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
            },
            {
                "type": "database_password",
                "file": "SyntheticPii.java",
                "line": 45,
                "content": "admin_password_123"
            },
            {
                "type": "redis_password",
                "file": "SyntheticPii.java",
                "line": 50,
                "content": "redis_secret_456"
            },
            {
                "type": "api_key",
                "file": "config.env",
                "line": 4,
                "content": "sk-1234567890abcdef1234567890abcdef1234567890abcdef"
            },
            {
                "type": "api_key",
                "file": "config.env",
                "line": 5,
                "content": "sk_example_9876543210fedcba09876543210fedcba09876543210fedcba"
            },
            {
                "type": "database_password",
                "file": "config.env",
                "line": 8,
                "content": "super_secret_password_123"
            },
            {
                "type": "aws_access_key",
                "file": "config.env",
                "line": 11,
                "content": "AKIAIOSFODNN7EXAMPLE"
            },
            {
                "type": "aws_secret_key",
                "file": "config.env",
                "line": 12,
                "content": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
            },
            {
                "type": "email",
                "file": "config.env",
                "line": 15,
                "content": "config.user@example.com"
            },
            {
                "type": "phone",
                "file": "config.env",
                "line": 16,
                "content": "+1-555-333-4444"
            },
            {
                "type": "ssn",
                "file": "config.env",
                "line": 17,
                "content": "111-22-3333"
            },
            {
                "type": "jwt_secret",
                "file": "config.env",
                "line": 20,
                "content": "my_jwt_secret_key_12345"
            },
            {
                "type": "jwt_token",
                "file": "config.env",
                "line": 21,
                "content": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
            },
            {
                "type": "redis_password",
                "file": "config.env",
                "line": 30,
                "content": "redis_secret_456"
            }
        ]
    }

def _generate_dataset_readme() -> str:
    """Generate README for the synthetic dataset."""
    return '''# Synthetic PII Dataset

This is a synthetic dataset created for testing the precision and recall of PII detection tools.

## Files

- `synthetic_pii.py` - Python file with seeded PII
- `synthetic_pii.js` - JavaScript file with seeded PII  
- `SyntheticPii.java` - Java file with seeded PII
- `config.env` - Configuration file with seeded PII
- `ground_truth.json` - Ground truth data for evaluation

## PII Types Included

- API Keys (OpenAI, Stripe, etc.)
- Database passwords
- AWS credentials
- Personal information (email, phone, SSN)
- JWT tokens and secrets
- Redis passwords

## Usage

This dataset is designed to test the accuracy of PII detection tools by providing known ground truth. Tools should be able to detect the seeded PII with high precision and recall.

## Ground Truth

The `ground_truth.json` file contains the exact locations and types of PII that should be detected. Use this for calculating precision, recall, and other evaluation metrics.

## Note

This is synthetic data created for testing purposes only. Do not use in production environments.
'''

def validate_path(path: str) -> bool:
    """Validate if a path exists and is accessible."""
    try:
        path_obj = Path(path)
        return path_obj.exists() and path_obj.is_dir()
    except Exception:
        return False

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file operations."""
    # Remove or replace unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        filename = filename.replace(char, '_')
    return filename

def generate_random_string(length: int = 8) -> str:
    """Generate a random string for temporary files."""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
