from odoo import models, fields


class LmsTrainer(models.Model):
    _name = "lms.trainer"
    _description = "Trainer"
    _rec_name = "employee_id"

    employee_id = fields.Many2one(
        "hr.employee",
        string="Trainer (Employee)",
        required=True,
        ondelete="cascade"
    )

    email = fields.Char(
        related="employee_id.work_email",
        store=True
    )

    phone = fields.Char(
        related="employee_id.work_phone",
        store=True
    )

    department = fields.Char()
    qualification = fields.Char()

    batch_ids = fields.Many2many(
        "lms.batch",
        string="Batches"
    )

    course_ids = fields.Many2many(
        "slide.channel",
        compute="_compute_courses",
        string="Courses",
        store=False
    )

    student_count = fields.Integer(
        compute="_compute_student_count"
    )

    course_count = fields.Integer(
        compute="_compute_course_count"
    )

    assessment_ids = fields.Many2many(
        "survey.survey",
        string="Assigned Assessments"
    )

    def _compute_courses(self):
        for rec in self:
            rec.course_ids = rec.batch_ids.mapped("course_id")

    def _compute_course_count(self):
        for rec in self:
            rec.course_count = len(rec.course_ids)

    def _compute_student_count(self):
        for rec in self:
            rec.student_count = len(
                rec.batch_ids.mapped("student_ids")
            )

    def action_view_students(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Students",
            "res_model": "lms.student",
            "view_mode": "list,form",
            "domain": [
                ("batch_id", "in", self.batch_ids.ids)
            ],
            "context": {"create": False},
        }

    def action_view_courses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Courses",
            "res_model": "slide.channel",
            "view_mode": "list,form",
            "domain": [
                ("id", "in", self.course_ids.ids)
            ],
            "context": {"create": False},
        }
