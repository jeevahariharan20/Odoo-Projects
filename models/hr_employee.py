from odoo import models, fields, api

class HrEmployee(models.Model):
    _inherit = "hr.employee"

    has_subscribed_courses = fields.Boolean(
        string="Has Subscribed Courses",
        default=False
    )

    courses_completion_text = fields.Char(
        string="Courses Completion",
        default="0%"
    )

    is_trainer = fields.Boolean(
        string="Is Trainer"
    )

    trainer_profile_id = fields.One2many(
        "lms.trainer",
        "employee_id",
        string="Trainer Profile"
    )

    @api.onchange("is_trainer")
    def _onchange_is_trainer(self):
        for emp in self:
            if emp.is_trainer and not emp.trainer_profile_id:
                self.env["lms.trainer"].create({
                    "employee_id": emp.id
                })

class HrResumeLine(models.Model):
    _inherit = "hr.resume.line"

    course_url = fields.Char(
        string="Course URL"
    )
