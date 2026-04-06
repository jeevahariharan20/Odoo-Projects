from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SurveySurvey(models.Model):
    _inherit = "survey.survey"

    course_id = fields.Many2one(
        "slide.channel",
        string="Course",
        required=True,
        ondelete="cascade",
        help="Course for which this assessment is conducted",
    )

    batch_id = fields.Many2one(
        "lms.batch",
        string="Batch",
        help="Optional: restrict this assessment to a specific batch",
    )

    trainer_ids = fields.Many2many(
        "lms.trainer",
        string="Assessors / Trainers",
        help="Trainers who can review and approve this assessment",
    )

    assessment_type = fields.Selection(
        [
            ("mcq", "MCQ"),
            ("descriptive", "Descriptive"),
            ("coding", "Coding"),
            ("practical", "Practical"),
        ],
        string="Assessment Type",
        required=True,
        default="mcq",
    )

    pass_percentage = fields.Float(
        string="Pass Percentage",
        default=60,
        help="Minimum score required to pass the assessment",
    )

    attendance_required = fields.Float(
        string="Attendance Required (%)",
        default=75,
        help="Minimum attendance percentage required to attempt the exam",
    )

    is_certification_exam = fields.Boolean(
        string="Certification Exam",
        default=False,
        help="If enabled, passing this exam can generate a certificate",
    )

    @api.constrains("pass_percentage", "attendance_required")
    def _check_percentages(self):
        for rec in self:
            if not (0 <= rec.pass_percentage <= 100):
                raise ValidationError(
                    "Pass Percentage must be between 0 and 100."
                )
            if not (0 <= rec.attendance_required <= 100):
                raise ValidationError(
                    "Attendance Required must be between 0 and 100."
                )
