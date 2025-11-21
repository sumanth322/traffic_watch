const express = require('express');
const router = express.Router();
const multer = require('multer');
const path = require('path');
const db = require('../config/database');
const { validateViolation } = require('../middleware/validation');

// Configure multer for file uploads
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, 'uploads/');
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    cb(null, 'violation-' + uniqueSuffix + path.extname(file.originalname));
  }
});

const upload = multer({ 
  storage: storage,
  limits: { fileSize: parseInt(process.env.MAX_FILE_SIZE) || 10485760 },
  fileFilter: (req, file, cb) => {
    const filetypes = /jpeg|jpg|png|gif/;
    const extname = filetypes.test(path.extname(file.originalname).toLowerCase());
    const mimetype = filetypes.test(file.mimetype);
    
    if (mimetype && extname) {
      return cb(null, true);
    } else {
      cb(new Error('Only image files are allowed!'));
    }
  }
});

// GET all violations with pagination and filters
router.get('/', async (req, res, next) => {
  try {
    const { 
      page = 1, 
      limit = 20, 
      status, 
      violation_type, 
      vehicle_number,
      start_date,
      end_date,
      sort_by = 'timestamp',
      order = 'DESC'
    } = req.query;

    const offset = (page - 1) * limit;
    let whereClause = [];
    let params = [];

    if (status) {
      whereClause.push('status = ?');
      params.push(status);
    }
    if (violation_type) {
      whereClause.push('violation_type = ?');
      params.push(violation_type);
    }
    if (vehicle_number) {
      whereClause.push('vehicle_number LIKE ?');
      params.push(`%${vehicle_number}%`);
    }
    if (start_date) {
      whereClause.push('timestamp >= ?');
      params.push(start_date);
    }
    if (end_date) {
      whereClause.push('timestamp <= ?');
      params.push(end_date);
    }

    const whereSQL = whereClause.length > 0 ? 'WHERE ' + whereClause.join(' AND ') : '';
    
    // Get total count
    const [countResult] = await db.query(
      `SELECT COUNT(*) as total FROM violations ${whereSQL}`,
      params
    );
    
    const total = countResult[0].total;

    // Get paginated results
    const [violations] = await db.query(
      `SELECT * FROM violations ${whereSQL} 
       ORDER BY ${sort_by} ${order} 
       LIMIT ? OFFSET ?`,
      [...params, parseInt(limit), parseInt(offset)]
    );

    res.json({
      success: true,
      data: violations,
      pagination: {
        total,
        page: parseInt(page),
        limit: parseInt(limit),
        pages: Math.ceil(total / limit)
      }
    });
  } catch (error) {
    next(error);
  }
});

// GET single violation by ID
router.get('/:id', async (req, res, next) => {
  try {
    const [violations] = await db.query(
      'SELECT * FROM violations WHERE id = ?',
      [req.params.id]
    );

    if (violations.length === 0) {
      return res.status(404).json({
        success: false,
        message: 'Violation not found'
      });
    }

    res.json({
      success: true,
      data: violations[0]
    });
  } catch (error) {
    next(error);
  }
});

// POST create new violation
router.post('/', upload.single('image'), validateViolation, async (req, res, next) => {
  try {
    const {
      vehicle_number,
      violation_type,
      location,
      latitude,
      longitude,
      confidence_score,
      fine_amount,
      notes
    } = req.body;

    const image_path = req.file ? `/uploads/${req.file.filename}` : null;

    const [result] = await db.query(
      `INSERT INTO violations 
       (vehicle_number, violation_type, location, latitude, longitude, 
        image_path, confidence_score, fine_amount, notes) 
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      [vehicle_number, violation_type, location, latitude, longitude, 
       image_path, confidence_score, fine_amount, notes]
    );

    const [newViolation] = await db.query(
      'SELECT * FROM violations WHERE id = ?',
      [result.insertId]
    );

    res.status(201).json({
      success: true,
      message: 'Violation created successfully',
      data: newViolation[0]
    });
  } catch (error) {
    next(error);
  }
});

// PUT update violation
router.put('/:id', async (req, res, next) => {
  try {
    const { status, fine_amount, notes } = req.body;
    const updates = [];
    const params = [];

    if (status) {
      updates.push('status = ?');
      params.push(status);
    }
    if (fine_amount !== undefined) {
      updates.push('fine_amount = ?');
      params.push(fine_amount);
    }
    if (notes !== undefined) {
      updates.push('notes = ?');
      params.push(notes);
    }

    if (updates.length === 0) {
      return res.status(400).json({
        success: false,
        message: 'No fields to update'
      });
    }

    params.push(req.params.id);

    const [result] = await db.query(
      `UPDATE violations SET ${updates.join(', ')} WHERE id = ?`,
      params
    );

    if (result.affectedRows === 0) {
      return res.status(404).json({
        success: false,
        message: 'Violation not found'
      });
    }

    const [updated] = await db.query(
      'SELECT * FROM violations WHERE id = ?',
      [req.params.id]
    );

    res.json({
      success: true,
      message: 'Violation updated successfully',
      data: updated[0]
    });
  } catch (error) {
    next(error);
  }
});

// DELETE violation
router.delete('/:id', async (req, res, next) => {
  try {
    const [result] = await db.query(
      'DELETE FROM violations WHERE id = ?',
      [req.params.id]
    );

    if (result.affectedRows === 0) {
      return res.status(404).json({
        success: false,
        message: 'Violation not found'
      });
    }

    res.json({
      success: true,
      message: 'Violation deleted successfully'
    });
  } catch (error) {
    next(error);
  }
});

// GET violations by vehicle number
router.get('/vehicle/:vehicle_number', async (req, res, next) => {
  try {
    const [violations] = await db.query(
      'SELECT * FROM violations WHERE vehicle_number = ? ORDER BY timestamp DESC',
      [req.params.vehicle_number]
    );

    res.json({
      success: true,
      data: violations,
      count: violations.length
    });
  } catch (error) {
    next(error);
  }
});

module.exports = router;
