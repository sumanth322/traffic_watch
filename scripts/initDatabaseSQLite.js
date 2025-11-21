const Database = require('better-sqlite3');
const path = require('path');
const fs = require('fs');

async function initializeDatabase() {
  try {
    const dbPath = path.join(__dirname, '..', 'traffic_watch.db');
    
    // Remove existing database
    if (fs.existsSync(dbPath)) {
      fs.unlinkSync(dbPath);
      console.log('🗑️  Removed existing database');
    }

    const db = new Database(dbPath);
    console.log('🔌 Connected to SQLite database');

    // Create violations table
    db.exec(`
      CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vehicle_number TEXT NOT NULL,
        violation_type TEXT NOT NULL,
        location TEXT NOT NULL,
        latitude REAL,
        longitude REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        image_path TEXT,
        confidence_score REAL,
        status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'verified', 'dismissed')),
        fine_amount REAL,
        notes TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
      );
    `);

    db.exec(`
      CREATE INDEX IF NOT EXISTS idx_vehicle ON violations(vehicle_number);
      CREATE INDEX IF NOT EXISTS idx_type ON violations(violation_type);
      CREATE INDEX IF NOT EXISTS idx_timestamp ON violations(timestamp);
      CREATE INDEX IF NOT EXISTS idx_status ON violations(status);
    `);

    // Create violation types table
    db.exec(`
      CREATE TABLE IF NOT EXISTS violation_types (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type_name TEXT NOT NULL UNIQUE,
        description TEXT,
        default_fine REAL,
        severity TEXT DEFAULT 'medium' CHECK(severity IN ('low', 'medium', 'high')),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
      );
    `);

    // Insert default violation types
    const insertType = db.prepare(`
      INSERT OR IGNORE INTO violation_types (type_name, description, default_fine, severity)
      VALUES (?, ?, ?, ?)
    `);

    const types = [
      ['speeding', 'Exceeding speed limit', 500.00, 'high'],
      ['red_light', 'Running red light', 1000.00, 'high'],
      ['wrong_way', 'Driving in wrong direction', 750.00, 'high'],
      ['no_helmet', 'Not wearing helmet', 300.00, 'medium'],
      ['triple_riding', 'More than 2 people on two-wheeler', 400.00, 'medium'],
      ['no_seatbelt', 'Not wearing seatbelt', 500.00, 'medium'],
      ['illegal_parking', 'Parking in no-parking zone', 200.00, 'low'],
      ['lane_violation', 'Improper lane usage', 350.00, 'medium'],
      ['mobile_usage', 'Using mobile while driving', 600.00, 'high'],
      ['overloading', 'Vehicle overloading', 800.00, 'high']
    ];

    for (const type of types) {
      insertType.run(type);
    }

    console.log('✅ Database schema created successfully');

    // Insert sample data
    const insertViolation = db.prepare(`
      INSERT INTO violations (vehicle_number, violation_type, location, latitude, longitude, confidence_score, fine_amount, status)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    `);

    const sampleData = [
      ['MH12AB1234', 'speeding', 'Mumbai Highway', 19.0760, 72.8777, 94.5, 500, 'verified'],
      ['DL10CD5678', 'red_light', 'Connaught Place', 28.6139, 77.2090, 92.3, 1000, 'pending'],
      ['KA03EF9012', 'no_helmet', 'MG Road', 12.9716, 77.5946, 89.7, 300, 'verified'],
      ['TN09GH3456', 'triple_riding', 'Anna Salai', 13.0827, 80.2707, 91.2, 400, 'pending'],
      ['GJ01IJ7890', 'illegal_parking', 'CG Road', 23.0225, 72.5714, 88.4, 200, 'dismissed'],
      ['UP16KL2345', 'mobile_usage', 'Mall Road', 28.4595, 77.0266, 95.1, 600, 'verified'],
      ['RJ14MN6789', 'wrong_way', 'MI Road', 26.9124, 75.7873, 93.8, 750, 'pending'],
      ['WB12OP0123', 'lane_violation', 'Park Street', 22.5726, 88.3639, 87.6, 350, 'verified'],
      ['MP09QR4567', 'no_seatbelt', 'Main Road', 23.2599, 77.4126, 90.3, 500, 'pending'],
      ['HR26ST8901', 'overloading', 'NH1', 28.9845, 77.7064, 96.2, 800, 'verified']
    ];

    for (const data of sampleData) {
      insertViolation.run(data);
    }

    console.log('✅ Sample data inserted successfully');

    // Create uploads directory
    const uploadsDir = path.join(__dirname, '..', 'uploads');
    if (!fs.existsSync(uploadsDir)) {
      fs.mkdirSync(uploadsDir, { recursive: true });
      console.log('📁 Uploads directory created');
    }

    console.log('🎉 Database initialization complete!');
    console.log(`📊 Database location: ${dbPath}`);
    
    db.close();
  } catch (error) {
    console.error('❌ Database initialization failed:', error.message);
    process.exit(1);
  }
}

initializeDatabase();
