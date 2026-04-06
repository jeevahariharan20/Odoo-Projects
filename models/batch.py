from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LmsBatch(models.Model):
    _name = "lms.batch"
    _description = "Batch"
    _rec_name = "name"
    _order = "course_id, name"

    name = fields.Char(
        string="Batch Name",
        required=True
    )

    course_id = fields.Many2one(
        "slide.channel",
        string="Course",
        required=True,
        ondelete="cascade"
    )

    batch_mode = fields.Selection(
        [
            ("online", "Online"),
            ("offline", "Offline"),
            ("hybrid", "Hybrid"),
        ],
        string="Training Mode",
        required=True
    )

    active = fields.Boolean(default=True)

    trainer_ids = fields.Many2many(
        "lms.trainer",
        string="Trainers"
    )

    student_ids = fields.Many2many(
        "lms.student",
        string="Students",
        readonly=True
    )

    student_count = fields.Integer(
        compute="_compute_student_count",
        string="Students"
    )

    trainer_count = fields.Integer(
        compute="_compute_trainer_count",
        string="Trainers"
    )

    session_ids = fields.One2many(
        "lms.batch.session",
        "batch_id",
        string="Sessions"
    )

    attendance_percentage = fields.Float(
        string="Attendance %",
        compute="_compute_batch_attendance"
    )

    total_sessions = fields.Integer(
        string="Total Sessions",
        compute="_compute_batch_attendance"
    )

    def _compute_student_count(self):
        for rec in self:
            rec.student_count = len(rec.student_ids)

    def _compute_trainer_count(self):
        for rec in self:
            rec.trainer_count = len(rec.trainer_ids)

    def _compute_batch_attendance(self):
        Attendance = self.env["lms.attendance"]

        for batch in self:
            students = batch.student_ids
            sessions = batch.session_ids

            batch.total_sessions = len(sessions)

            if not students or not sessions:
                batch.attendance_percentage = 0.0
                continue

            attendance_records = Attendance.search([
                ("batch_id", "=", batch.id),
                ("attendance_type", "=", "student"),
            ])

            present_count = len(
                attendance_records.filtered(
                    lambda a: a.status in ("present", "late")
                )
            )

            total_possible = len(students) * len(sessions)
            batch.attendance_percentage = (
                (present_count / total_possible) * 100
                if total_possible else 0.0
            )
    def action_view_batch_attendance(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Batch Attendance Report",
            "res_model": "lms.attendance",
            "view_mode": "list,graph",
            "domain": [
                ("batch_id", "=", self.id),
                ("attendance_type", "=", "student"),
            ],
            "context": {
                "group_by": ["student_id", "status"],
            },
        }

    @api.constrains("course_id", "batch_mode", "active")
    def _check_unique_active_batch(self):
        for rec in self:
            if not rec.active:
                continue
            domain = [
                ("course_id", "=", rec.course_id.id),
                ("batch_mode", "=", rec.batch_mode),
                ("active", "=", True),
                ("id", "!=", rec.id),
            ]
            if self.search_count(domain):
                raise ValidationError(
                    "Only one active batch per course and training mode is allowed."
                )
