/**
 * Test file with prototype pollution vulnerabilities.
 * Based on OWASP Prototype Pollution examples.
 * Expected: Should detect prototype pollution patterns.
 */

// Vulnerable object merge function
function vulnerableMerge(target, source) {
    for (let key in source) {
        if (source.hasOwnProperty(key)) {
            if (typeof source[key] === 'object' && source[key] !== null) {
                if (!target[key]) {
                    target[key] = {};
                }
                target[key] = vulnerableMerge(target[key], source[key]); // Vulnerable
            } else {
                target[key] = source[key]; // Vulnerable
            }
        }
    }
    return target;
}

// Vulnerable object assignment
function vulnerableAssign(target, source) {
    for (let key in source) {
        target[key] = source[key]; // Vulnerable
    }
    return target;
}

// Vulnerable property access
function vulnerablePropertyAccess(obj, path) {
    const keys = path.split('.');
    let current = obj;
    
    for (let key of keys) {
        if (current[key] === undefined) {
            current[key] = {}; // Vulnerable
        }
        current = current[key];
    }
    
    return current;
}

// Vulnerable object creation
function vulnerableObjectCreate(proto) {
    return Object.create(proto); // Vulnerable
}

// Vulnerable property setting
function vulnerableSetProperty(obj, path, value) {
    const keys = path.split('.');
    let current = obj;
    
    for (let i = 0; i < keys.length - 1; i++) {
        const key = keys[i];
        if (!current[key] || typeof current[key] !== 'object') {
            current[key] = {}; // Vulnerable
        }
        current = current[key];
    }
    
    current[keys[keys.length - 1]] = value; // Vulnerable
}

// Vulnerable object spread
function vulnerableObjectSpread(obj1, obj2) {
    return { ...obj1, ...obj2 }; // Vulnerable
}

// Vulnerable object assign
function vulnerableObjectAssign(target, ...sources) {
    return Object.assign(target, ...sources); // Vulnerable
}

// Vulnerable property enumeration
function vulnerablePropertyEnumeration(obj) {
    const result = {};
    for (let prop in obj) {
        result[prop] = obj[prop]; // Vulnerable
    }
    return result;
}

// Vulnerable object cloning
function vulnerableClone(obj) {
    if (obj === null || typeof obj !== 'object') {
        return obj;
    }
    
    if (obj instanceof Date) {
        return new Date(obj.getTime());
    }
    
    if (obj instanceof Array) {
        return obj.map(item => vulnerableClone(item)); // Vulnerable
    }
    
    if (typeof obj === 'object') {
        const cloned = {};
        for (let key in obj) {
            if (obj.hasOwnProperty(key)) {
                cloned[key] = vulnerableClone(obj[key]); // Vulnerable
            }
        }
        return cloned;
    }
}

// Vulnerable property deletion
function vulnerablePropertyDeletion(obj, path) {
    const keys = path.split('.');
    let current = obj;
    
    for (let i = 0; i < keys.length - 1; i++) {
        current = current[keys[i]];
        if (!current) return false;
    }
    
    delete current[keys[keys.length - 1]]; // Vulnerable
    return true;
}

// Vulnerable object validation
function vulnerableObjectValidation(obj, schema) {
    for (let key in schema) {
        if (schema.hasOwnProperty(key)) {
            if (typeof schema[key] === 'object' && schema[key] !== null) {
                if (!obj[key] || typeof obj[key] !== 'object') {
                    obj[key] = {}; // Vulnerable
                }
                vulnerableObjectValidation(obj[key], schema[key]); // Vulnerable
            }
        }
    }
}

// Vulnerable property access with default
function vulnerablePropertyAccessWithDefault(obj, path, defaultValue) {
    const keys = path.split('.');
    let current = obj;
    
    for (let key of keys) {
        if (current[key] === undefined) {
            current[key] = defaultValue; // Vulnerable
        }
        current = current[key];
    }
    
    return current;
}

// Vulnerable object merge with arrays
function vulnerableMergeWithArrays(target, source) {
    for (let key in source) {
        if (source.hasOwnProperty(key)) {
            if (Array.isArray(source[key])) {
                target[key] = source[key].map(item => 
                    typeof item === 'object' ? vulnerableMergeWithArrays({}, item) : item // Vulnerable
                );
            } else if (typeof source[key] === 'object' && source[key] !== null) {
                if (!target[key]) {
                    target[key] = {};
                }
                target[key] = vulnerableMergeWithArrays(target[key], source[key]); // Vulnerable
            } else {
                target[key] = source[key]; // Vulnerable
            }
        }
    }
    return target;
}

// Vulnerable property access with path array
function vulnerablePropertyAccessWithPathArray(obj, pathArray) {
    let current = obj;
    
    for (let key of pathArray) {
        if (current[key] === undefined) {
            current[key] = {}; // Vulnerable
        }
        current = current[key];
    }
    
    return current;
}

// Vulnerable object creation with prototype
function vulnerableObjectCreationWithPrototype(proto) {
    const obj = {};
    Object.setPrototypeOf(obj, proto); // Vulnerable
    return obj;
}

// Vulnerable property setting with array notation
function vulnerablePropertySettingWithArray(obj, pathArray, value) {
    let current = obj;
    
    for (let i = 0; i < pathArray.length - 1; i++) {
        const key = pathArray[i];
        if (!current[key] || typeof current[key] !== 'object') {
            current[key] = {}; // Vulnerable
        }
        current = current[key];
    }
    
    current[pathArray[pathArray.length - 1]] = value; // Vulnerable
}

// Example usage
function demonstratePrototypePollution() {
    const user = {};
    
    // These calls can lead to prototype pollution
    vulnerableMerge(user, JSON.parse('{"__proto__": {"isAdmin": true}}'));
    vulnerableAssign(user, JSON.parse('{"constructor": {"prototype": {"isAdmin": true}}}'));
    vulnerablePropertyAccess(user, '__proto__.isAdmin');
    vulnerableSetProperty(user, '__proto__.isAdmin', true);
    
    console.log('User is admin:', user.isAdmin);
    console.log('All objects are now admin:', ({}).isAdmin);
}

// Export for testing
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        vulnerableMerge,
        vulnerableAssign,
        vulnerablePropertyAccess,
        vulnerableObjectCreate,
        vulnerableSetProperty,
        vulnerableObjectSpread,
        vulnerableObjectAssign,
        vulnerablePropertyEnumeration,
        vulnerableClone,
        vulnerablePropertyDeletion,
        vulnerableObjectValidation,
        vulnerablePropertyAccessWithDefault,
        vulnerableMergeWithArrays,
        vulnerablePropertyAccessWithPathArray,
        vulnerableObjectCreationWithPrototype,
        vulnerablePropertySettingWithArray,
        demonstratePrototypePollution
    };
}
