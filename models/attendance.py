from odoo import models, fields, api
from odoo.exceptions import UserError


class LmsAttendance(models.Model):
    _name = "lms.attendance"
    _description = "Session Attendance"
    _order = "session_id, student_id"

    session_id = fields.Many2one(
        "lms.batch.session",
        required=True,
        ondelete="cascade"
    )

    batch_id = fields.Many2one(
        related="session_id.batch_id",
        store=True
    )

    student_id = fields.Many2one(
        "lms.student",
        string="Student",
        required=True,
        domain="[('batch_id', '=', batch_id)]"
    )

    partner_id = fields.Many2one(
        related="student_id.partner_id",
        store=True
    )

    status = fields.Selection(
        [
            ("present", "Present"),
            ("late", "Late"),
            ("absent", "Absent"),
        ],
        default="absent",
        required=True
    )

    check_in_time = fields.Datetime(string="Check-in Time")
    check_out_time = fields.Datetime(string="Check-out Time")

    marked_by_id = fields.Many2one(
        "res.users",
        string="Marked By",
        default=lambda self: self.env.user
    )

    remarks = fields.Char()

    attendance_type = fields.Selection(
        [
            ("student", "Student"),
            ("trainer", "Trainer"),
        ],
        default="student",
        required=True
    )

    trainer_id = fields.Many2one(
        "lms.trainer",
        string="Trainer"
    )

    duration_hours = fields.Float(
        compute="_compute_duration_hours",
        store=True
    )

    synced_to_hr = fields.Boolean(
        string="Synced to HR",
        default=False
    )

    @api.onchange("check_in_time")
    def _onchange_check_in_time(self):
        for rec in self:
            if rec.check_in_time and rec.session_id.start_datetime:
                if rec.check_in_time > rec.session_id.start_datetime:
                    rec.status = "late"
                else:
                    rec.status = "present"

    @api.depends("check_in_time", "check_out_time")
    def _compute_duration_hours(self):
        for rec in self:
            if rec.check_in_time and rec.check_out_time:
                delta = rec.check_out_time - rec.check_in_time
                rec.duration_hours = delta.total_seconds() / 3600
            else:
                rec.duration_hours = 0.0

    def action_sync_to_hr_attendance(self):
        HrAttendance = self.env["hr.attendance"]

        for rec in self:
            if rec.attendance_type != "trainer":
                continue

            if rec.synced_to_hr:
                continue

            if not rec.trainer_id or not rec.trainer_id.employee_id:
                raise UserError(
                    "Trainer is not linked to an HR Employee."
                )

            HrAttendance.create({
                "employee_id": rec.trainer_id.employee_id.id,
                "check_in": rec.check_in_time,
                "check_out": rec.check_out_time,
            })

            rec.synced_to_hr = True
