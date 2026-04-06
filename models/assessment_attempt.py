from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SurveyUserInput(models.Model):
    _inherit = "survey.user_input"

    student_id = fields.Many2one(
        "lms.student",
        string="Student",
        index=True,
        ondelete="set null",
    )

    course_id = fields.Many2one(
        related="survey_id.course_id",
        store=True,
        readonly=True,
    )

    batch_id = fields.Many2one(
        related="student_id.batch_id",
        store=True,
        readonly=True,
    )

    score_percentage = fields.Float(
        related="scoring_percentage",
        store=True,
        readonly=True,
    )

    eligible = fields.Boolean(
        compute="_compute_eligibility",
        store=True,
        string="Eligible for Exam",
    )

    passed = fields.Boolean(
        compute="_compute_passed",
        store=True,
        string="Passed",
    )

    manually_reviewed = fields.Boolean(
        string="Manually Reviewed",
        default=False,
    )

    reviewed_by_id = fields.Many2one(
        "res.users",
        string="Reviewed By",
        readonly=True,
    )

    @api.depends(
        "student_id",
        "student_id.attendance_percentage",
        "student_id.course_completed",
        "student_id.batch_id.active",
        "survey_id.attendance_required",
    )
    def _compute_eligibility(self):
        for rec in self:
            student = rec.student_id
            survey = rec.survey_id

            rec.eligible = bool(
                student
                and student.batch_id
                and student.batch_id.active
                and student.attendance_percentage >= (survey.attendance_required or 0)
                and student.course_completed
            )

    @api.depends(
        "eligible",
        "score_percentage",
        "survey_id.pass_percentage",
    )
    def _compute_passed(self):
        for rec in self:
            rec.passed = bool(
                rec.eligible
                and rec.score_percentage >= (rec.survey_id.pass_percentage or 0)
            )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)

        for rec in records:
            if not rec.student_id and rec.partner_id:
                student = self.env["lms.student"].sudo().search(
                    [("partner_id", "=", rec.partner_id.id)],
                    limit=1,
                )
                if student:
                    rec.student_id = student.id

        return records

    def action_submit(self):
        for rec in self:
            if (
                rec.survey_id.is_certification_exam
                and not rec.eligible
            ):
                raise ValidationError(
                    "You are not eligible to take this assessment.\n\n"
                    "Eligibility requires:\n"
                    "• Minimum attendance\n"
                    "• Course completion\n"
                    "• Active batch"
                )
        return super().action_submit()


    def action_mark_reviewed(self):
        if not self.env.user.has_group("base.group_user"):
            raise ValidationError("Only internal users can review assessments.")

        self.write({
            "manually_reviewed": True,
            "reviewed_by_id": self.env.user.id,
        })
    
    