from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LmsBatchSession(models.Model):
    _name = "lms.batch.session"
    _description = "Training Session"
    _order = "start_datetime"

    name = fields.Char(
        string="Session Topic",
        required=True
    )

    batch_id = fields.Many2one(
        "lms.batch",
        string="Batch",
        required=True,
        ondelete="cascade"
    )

    trainer_id = fields.Many2one(
        "lms.trainer",
        string="Trainer",
        required=True
    )

    start_datetime = fields.Datetime(
        string="Start Time",
        required=True
    )

    end_datetime = fields.Datetime(
        string="End Time",
        required=True
    )
    attendance_ids = fields.One2many(
        "lms.attendance",
        "session_id",
        string="Attendance"
    )

    session_type = fields.Selection(
        [
            ("lecture", "Lecture"),
            ("lab", "Lab"),
            ("revision", "Revision"),
            ("assessment", "Assessment"),
        ],
        required=True,
        default="lecture"
    )

    training_mode = fields.Selection(
        related="batch_id.batch_mode",
        store=True,
        readonly=True
    )

    meeting_link = fields.Char(
        string="Meeting Link / Location"
    )

    description = fields.Text()

    @api.constrains("start_datetime", "end_datetime")
    def _check_time(self):
        for rec in self:
            if rec.end_datetime <= rec.start_datetime:
                raise ValidationError(
                    "End time must be after start time."
                )

    @api.model_create_multi
    def create(self, vals_list):
        sessions = super().create(vals_list)

        Attendance = self.env["lms.attendance"]

        for session in sessions:
            for student in session.batch_id.student_ids:
                Attendance.create({
                    "session_id": session.id,
                    "student_id": student.id,
                })

        return sessions        
