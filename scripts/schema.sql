-- Traffic Watch Database Schema

CREATE DATABASE IF NOT EXISTS traffic_watch;
USE traffic_watch;

-- Violations Table
CREATE TABLE IF NOT EXISTS violations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_number VARCHAR(20) NOT NULL,
    violation_type VARCHAR(50) NOT NULL,
    location VARCHAR(255) NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    image_path VARCHAR(500),
    confidence_score DECIMAL(5, 2),
    status ENUM('pending', 'verified', 'dismissed') DEFAULT 'pending',
    fine_amount DECIMAL(10, 2),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_vehicle (vehicle_number),
    INDEX idx_type (violation_type),
    INDEX idx_timestamp (timestamp),
    INDEX idx_status (status)
);

-- Violation Types Table
CREATE TABLE IF NOT EXISTS violation_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    type_name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    default_fine DECIMAL(10, 2),
    severity ENUM('low', 'medium', 'high') DEFAULT 'medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default violation types
INSERT INTO violation_types (type_name, description, default_fine, severity) VALUES
('speeding', 'Exceeding speed limit', 500.00, 'high'),
('red_light', 'Running red light', 1000.00, 'high'),
('wrong_way', 'Driving in wrong direction', 750.00, 'high'),
('no_helmet', 'Not wearing helmet', 300.00, 'medium'),
('triple_riding', 'More than 2 people on two-wheeler', 400.00, 'medium'),
('no_seatbelt', 'Not wearing seatbelt', 500.00, 'medium'),
('illegal_parking', 'Parking in no-parking zone', 200.00, 'low'),
('lane_violation', 'Improper lane usage', 350.00, 'medium'),
('mobile_usage', 'Using mobile while driving', 600.00, 'high'),
('overloading', 'Vehicle overloading', 800.00, 'high')
ON DUPLICATE KEY UPDATE type_name=type_name;

-- Statistics View
CREATE OR REPLACE VIEW violation_statistics AS
SELECT 
    DATE(timestamp) as date,
    violation_type,
    COUNT(*) as count,
    SUM(fine_amount) as total_fines,
    AVG(confidence_score) as avg_confidence
FROM violations
GROUP BY DATE(timestamp), violation_type;

-- Daily Summary View
CREATE OR REPLACE VIEW daily_summary AS
SELECT 
    DATE(timestamp) as date,
    COUNT(*) as total_violations,
    COUNT(DISTINCT vehicle_number) as unique_vehicles,
    SUM(fine_amount) as total_fines,
    AVG(confidence_score) as avg_confidence
FROM violations
GROUP BY DATE(timestamp)
ORDER BY date DESC;
