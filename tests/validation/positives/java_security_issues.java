/**
 * Test file with Java security vulnerabilities.
 * Expected: Should detect security issues like hardcoded credentials, unsafe deserialization, etc.
 */

import java.io.*;
import java.net.*;
import java.sql.*;
import java.util.*;
import javax.crypto.*;
import javax.crypto.spec.*;
import java.security.*;

public class SecurityVulnerabilities {
    
    // Hardcoded credentials
    private static final String DB_PASSWORD = "admin123";
    private static final String API_KEY = "sk_live_1234567890abcdef";
    private static final String SECRET_KEY = "my_secret_key_12345";
    
    // Hardcoded connection strings
    private static final String DB_URL = "jdbc:mysql://localhost:3306/db?user=admin&password=admin123";
    private static final String REDIS_URL = "redis://:password123@localhost:6379";
    
    public void hardcodedCredentials() {
        // Hardcoded username and password
        String username = "admin";
        String password = "password123";
        
        // Hardcoded in method
        String apiSecret = "secret_api_key_123";
        
        // Hardcoded in constructor
        this.secretKey = "constructor_secret_key";
    }
    
    public void unsafeDeserialization() throws Exception {
        // Unsafe deserialization from user input
        String userInput = getUserInput();
        ObjectInputStream ois = new ObjectInputStream(new ByteArrayInputStream(userInput.getBytes()));
        Object obj = ois.readObject(); // Unsafe deserialization
        
        // Another unsafe pattern
        byte[] data = Base64.getDecoder().decode(userInput);
        ObjectInputStream ois2 = new ObjectInputStream(new ByteArrayInputStream(data));
        Object obj2 = ois2.readObject(); // Unsafe deserialization
    }
    
    public void sqlInjection(String userInput) throws SQLException {
        // SQL injection vulnerability
        String query = "SELECT * FROM users WHERE id = " + userInput;
        Statement stmt = connection.createStatement();
        ResultSet rs = stmt.executeQuery(query); // SQL injection
        
        // Another SQL injection pattern
        String query2 = String.format("SELECT * FROM users WHERE name = '%s'", userInput);
        ResultSet rs2 = stmt.executeQuery(query2); // SQL injection
        
        // Dynamic table name (extremely dangerous)
        String tableName = userInput;
        String query3 = "SELECT * FROM " + tableName;
        ResultSet rs3 = stmt.executeQuery(query3); // SQL injection
    }
    
    public void weakCryptography() throws Exception {
        // Using weak MD5 hash
        MessageDigest md5 = MessageDigest.getInstance("MD5");
        byte[] hash = md5.digest("password".getBytes());
        
        // Using weak SHA1 hash
        MessageDigest sha1 = MessageDigest.getInstance("SHA1");
        byte[] hash2 = sha1.digest("password".getBytes());
        
        // Using weak DES encryption
        SecretKeySpec desKey = new SecretKeySpec("12345678".getBytes(), "DES");
        Cipher cipher = Cipher.getInstance("DES");
        cipher.init(Cipher.ENCRYPT_MODE, desKey);
        byte[] encrypted = cipher.doFinal("sensitive_data".getBytes());
        
        // Using weak RC4
        Cipher rc4Cipher = Cipher.getInstance("RC4");
        SecretKeySpec rc4Key = new SecretKeySpec("key123".getBytes(), "RC4");
        rc4Cipher.init(Cipher.ENCRYPT_MODE, rc4Key);
        byte[] rc4Encrypted = rc4Cipher.doFinal("data".getBytes());
    }
    
    public void unsafeRandom() {
        // Using predictable Random instead of SecureRandom
        Random random = new Random();
        int randomNumber = random.nextInt(1000);
        
        // Using current time as seed (predictable)
        Random seededRandom = new Random(System.currentTimeMillis());
        int seededNumber = seededRandom.nextInt(1000);
        
        // Using SecureRandom correctly (this is secure)
        SecureRandom secureRandom = new SecureRandom();
        int secureNumber = secureRandom.nextInt(1000);
    }
    
    public void pathTraversal(String userInput) throws IOException {
        // Path traversal vulnerability
        File file = new File("/var/www/uploads/" + userInput);
        FileInputStream fis = new FileInputStream(file); // Path traversal
        
        // Another path traversal pattern
        String path = "/var/www/uploads/" + userInput;
        File file2 = new File(path);
        FileReader reader = new FileReader(file2); // Path traversal
    }
    
    public void commandInjection(String userInput) throws IOException {
        // Command injection vulnerability
        String command = "ping " + userInput;
        Process process = Runtime.getRuntime().exec(command); // Command injection
        
        // Another command injection pattern
        String[] cmd = {"ping", userInput};
        Process process2 = Runtime.getRuntime().exec(cmd); // Command injection
    }
    
    public void unsafeReflection(String className) throws Exception {
        // Unsafe reflection usage
        Class<?> clazz = Class.forName(className);
        Object instance = clazz.newInstance(); // Unsafe reflection
        
        // Another reflection pattern
        String methodName = getUserInput();
        Method method = clazz.getMethod(methodName);
        method.invoke(instance); // Unsafe reflection
    }
    
    public void unsafeFileUpload(String fileName, byte[] fileContent) throws IOException {
        // Unsafe file upload (no validation)
        File uploadDir = new File("/var/www/uploads/");
        File uploadedFile = new File(uploadDir, fileName);
        
        FileOutputStream fos = new FileOutputStream(uploadedFile);
        fos.write(fileContent);
        fos.close();
        
        // No file type validation
        // No file size validation
        // No path validation
    }
    
    public void unsafeLogging(String userInput) {
        // Logging sensitive information
        logger.info("User login attempt: " + userInput); // Could log passwords
        
        // Logging in exception
        try {
            // Some operation
        } catch (Exception e) {
            logger.error("Error processing user data: " + userInput, e); // Could log PII
        }
    }
    
    public void unsafeNetwork() throws Exception {
        // Trusting all certificates
        TrustManager[] trustAllCerts = new TrustManager[] {
            new X509TrustManager() {
                public X509Certificate[] getAcceptedIssuers() { return null; }
                public void checkClientTrusted(X509Certificate[] certs, String authType) {}
                public void checkServerTrusted(X509Certificate[] certs, String authType) {}
            }
        };
        
        SSLContext sc = SSLContext.getInstance("SSL");
        sc.init(null, trustAllCerts, new SecureRandom());
        
        // Using HTTP instead of HTTPS
        URL url = new URL("http://example.com/api/data");
        HttpURLConnection conn = (HttpURLConnection) url.openConnection();
    }
    
    // Helper methods
    private String getUserInput() {
        // Simulate user input
        return "user_provided_input";
    }
    
    private Connection connection;
    private String secretKey;
    private Logger logger;
}
