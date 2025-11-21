const Database = require('better-sqlite3');
const path = require('path');
require('dotenv').config();

// Create SQLite database
const dbPath = path.join(__dirname, '..', 'traffic_watch.db');
const db = new Database(dbPath);

// Enable foreign keys
db.pragma('foreign_keys = ON');

console.log('✅ Database connected successfully (SQLite)');

// Wrapper to make it compatible with async/await syntax
const query = (sql, params = []) => {
  return new Promise((resolve, reject) => {
    try {
      if (sql.trim().toUpperCase().startsWith('SELECT')) {
        const stmt = db.prepare(sql);
        const rows = params.length > 0 ? stmt.all(...params) : stmt.all();
        resolve([rows]);
      } else {
        const stmt = db.prepare(sql);
        const info = params.length > 0 ? stmt.run(...params) : stmt.run();
        resolve([{ insertId: info.lastInsertRowid, affectedRows: info.changes }]);
      }
    } catch (error) {
      reject(error);
    }
  });
};

module.exports = { query, db };
