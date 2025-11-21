const Joi = require('joi');

const violationSchema = Joi.object({
  vehicle_number: Joi.string().required().trim(),
  violation_type: Joi.string().required().valid(
    'speeding', 'red_light', 'wrong_way', 'no_helmet', 
    'triple_riding', 'no_seatbelt', 'illegal_parking', 
    'lane_violation', 'mobile_usage', 'overloading'
  ),
  location: Joi.string().required().trim(),
  latitude: Joi.number().min(-90).max(90).optional().allow(null, ''),
  longitude: Joi.number().min(-180).max(180).optional().allow(null, ''),
  confidence_score: Joi.number().min(0).max(100).optional().allow(null, ''),
  fine_amount: Joi.number().min(0).required(),
  notes: Joi.string().optional().allow(null, '').max(500)
});

const validateViolation = (req, res, next) => {
  const { error } = violationSchema.validate(req.body, { abortEarly: false });
  
  if (error) {
    error.isJoi = true;
    return next(error);
  }
  
  next();
};

module.exports = { validateViolation };
