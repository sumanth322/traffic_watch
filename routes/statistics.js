const express = require('express');
const router = express.Router();
const db = require('../config/database');

// GET overall statistics
router.get('/overview', async (req, res, next) => {
  try {
    const [stats] = await db.query(`
      SELECT 
        COUNT(*) as total_violations,
        COUNT(DISTINCT vehicle_number) as unique_vehicles,
        SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending,
        SUM(CASE WHEN status = 'verified' THEN 1 ELSE 0 END) as verified,
        SUM(CASE WHEN status = 'dismissed' THEN 1 ELSE 0 END) as dismissed,
        SUM(fine_amount) as total_fines,
        AVG(confidence_score) as avg_confidence
      FROM violations
    `);

    res.json({
      success: true,
      data: stats[0]
    });
  } catch (error) {
    next(error);
  }
});

// GET violations by type
router.get('/by-type', async (req, res, next) => {
  try {
    const { days = 30 } = req.query;
    
    const [violationsByType] = await db.query(`
      SELECT 
        violation_type,
        COUNT(*) as count,
        SUM(fine_amount) as total_fines,
        AVG(confidence_score) as avg_confidence
      FROM violations
      WHERE timestamp >= datetime('now', '-' || ? || ' days')
      GROUP BY violation_type
      ORDER BY count DESC
    `, [days]);

    res.json({
      success: true,
      data: violationsByType
    });
  } catch (error) {
    next(error);
  }
});

// GET daily trends
router.get('/daily-trend', async (req, res, next) => {
  try {
    const { days = 7 } = req.query;
    
    const [dailyTrend] = await db.query(`
      SELECT 
        DATE(timestamp) as date,
        COUNT(*) as violations,
        SUM(fine_amount) as fines,
        COUNT(DISTINCT vehicle_number) as unique_vehicles
      FROM violations
      WHERE timestamp >= datetime('now', '-' || ? || ' days')
      GROUP BY DATE(timestamp)
      ORDER BY date ASC
    `, [days]);

    res.json({
      success: true,
      data: dailyTrend
    });
  } catch (error) {
    next(error);
  }
});

// GET hourly distribution
router.get('/hourly-distribution', async (req, res, next) => {
  try {
    const [hourlyDist] = await db.query(`
      SELECT 
        CAST(strftime('%H', timestamp) AS INTEGER) as hour,
        COUNT(*) as count
      FROM violations
      WHERE timestamp >= datetime('now', '-7 days')
      GROUP BY strftime('%H', timestamp)
      ORDER BY hour ASC
    `);

    res.json({
      success: true,
      data: hourlyDist
    });
  } catch (error) {
    next(error);
  }
});

// GET location-based statistics
router.get('/by-location', async (req, res, next) => {
  try {
    const [locationStats] = await db.query(`
      SELECT 
        location,
        COUNT(*) as count,
        SUM(fine_amount) as total_fines
      FROM violations
      WHERE timestamp >= datetime('now', '-30 days')
      GROUP BY location
      ORDER BY count DESC
      LIMIT 10
    `);

    res.json({
      success: true,
      data: locationStats
    });
  } catch (error) {
    next(error);
  }
});

// GET top violators
router.get('/top-violators', async (req, res, next) => {
  try {
    const { limit = 10 } = req.query;
    
    const [topViolators] = await db.query(`
      SELECT 
        vehicle_number,
        COUNT(*) as violation_count,
        SUM(fine_amount) as total_fines,
        MAX(timestamp) as last_violation
      FROM violations
      GROUP BY vehicle_number
      ORDER BY violation_count DESC
      LIMIT ?
    `, [parseInt(limit)]);

    res.json({
      success: true,
      data: topViolators
    });
  } catch (error) {
    next(error);
  }
});

// GET recent violations
router.get('/recent', async (req, res, next) => {
  try {
    const { limit = 5 } = req.query;
    
    const [recent] = await db.query(`
      SELECT * FROM violations
      ORDER BY timestamp DESC
      LIMIT ?
    `, [parseInt(limit)]);

    res.json({
      success: true,
      data: recent
    });
  } catch (error) {
    next(error);
  }
});

module.exports = router;
