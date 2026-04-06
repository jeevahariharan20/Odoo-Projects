from odoo import models, fields, api


class LmsStudent(models.Model):
    _name = "lms.student"
    _description = "Student"
    _rec_name = "name"

    name = fields.Char(
        string="Name",
        compute="_compute_name",
        store=True,
        readonly=True,
    )

    partner_id = fields.Many2one(
        "res.partner",
        string="Student",
        required=True,
        domain=[("is_student", "=", True)],
        ondelete="cascade",
    )

    student_code = fields.Char(
        string="Student ID",
        readonly=True,
        copy=False,
        default="New",
    )

    email = fields.Char(related="partner_id.email", store=True)
    phone = fields.Char(related="partner_id.phone", store=True)

    batch_id = fields.Many2one(
        "lms.batch",
        string="Batch",
        readonly=True,
    )

    batch_mode = fields.Selection(
        [
            ("online", "Online"),
            ("offline", "Offline"),
            ("hybrid", "Hybrid"),
        ],
        string="Training Mode",
        required=True,
        default="online",
    )

    enrolled_course_ids = fields.Many2many(
        "slide.channel",
        compute="_compute_enrolled_courses",
        string="Enrolled Courses",
    )

    course_count = fields.Integer(
        compute="_compute_course_count",
        string="Courses",
    )

    trainer_ids = fields.Many2many(
        "lms.trainer",
        compute="_compute_trainer",
        string="Trainers",
    )

    dob = fields.Date(string="DOB")

    gender = fields.Selection(
        [
            ("male", "Male"),
            ("female", "Female"),
            ("other", "Other"),
        ],
        string="Gender",
    )

    nationality = fields.Char(string="Nationality")

    country_id = fields.Many2one(
        "res.country",
        string="Country Of Residence",
    )

    tz = fields.Selection(
        selection=lambda self: self.env["res.partner"]._fields["tz"].selection,
        string="Time Zone",
    )

    qualification = fields.Selection(
        [
            ("associate", "Associate"),
            ("bachelor", "Bachelor"),
            ("master", "Master"),
            ("phd", "PhD"),
        ],
        string="Highest Qualification",
    )

    graduation_year = fields.Char(string="Graduation Year")
    last_institution = fields.Char(string="Last Institution")
    gpa = fields.Float(string="GPA")

    attendance_percentage = fields.Float(
        compute="_compute_attendance_score",
        string="Attendance %",
        store=True,
    )

    assignment_file = fields.Binary(
        string="Assignment Upload",
        attachment=True,
        tracking=True
    )

    assignment_filename = fields.Char(
        string="Assignment File Name"
    )

    course_completed = fields.Boolean(
        compute="_compute_course_completed",
        string="Course Completed",
        store=True,
    )

    eligible_for_exam = fields.Boolean(
        compute="_compute_exam_eligibility",
        string="Eligible for Assessment",
        store=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("student_code", "New") == "New":
                vals["student_code"] = self.env["ir.sequence"].next_by_code(
                    "lms.student"
                )
        return super().create(vals_list)

    @api.depends("partner_id.name")
    def _compute_name(self):
        for rec in self:
            rec.name = rec.partner_id.name if rec.partner_id else False

    def _compute_course_count(self):
        for rec in self:
            rec.course_count = len(rec.enrolled_course_ids)

    def _compute_enrolled_courses(self):
        SlidePartner = self.env["slide.channel.partner"]
        for rec in self:
            enrollments = SlidePartner.search([
                ("partner_id", "=", rec.partner_id.id)
            ])
            rec.enrolled_course_ids = enrollments.mapped("channel_id")

    def _compute_trainer(self):
        for rec in self:
            rec.trainer_ids = rec.batch_id.trainer_ids if rec.batch_id else False

    @api.depends("batch_id", "batch_id.session_ids")
    def _compute_attendance_score(self):
        Attendance = self.env["lms.attendance"]
        for student in self:
            records = Attendance.search([
                ("student_id", "=", student.id)
            ])
            total = len(records)
            present = len(records.filtered(
                lambda r: r.status in ["present", "late"]
            ))
            student.attendance_percentage = (
                (present / total) * 100 if total else 0.0
            )

    @api.depends("batch_id", "batch_id.course_id")
    def _compute_course_completed(self):
        SlidePartner = self.env["slide.channel.partner"]
        for student in self:
            enrollment = SlidePartner.search([
                ("partner_id", "=", student.partner_id.id),
                ("channel_id", "=", student.batch_id.course_id.id),
            ], limit=1) if student.batch_id else False

            student.course_completed = bool(
                enrollment and enrollment.completion == 100
            )

    @api.depends(
        "batch_id",
        "batch_id.active",
        "attendance_percentage",
        "course_completed",
    )
    def _compute_exam_eligibility(self):
        REQUIRED_ATTENDANCE = 75
        for student in self:
            student.eligible_for_exam = bool(
                student.batch_id
                and student.batch_id.active
                and student.attendance_percentage >= REQUIRED_ATTENDANCE
                and student.course_completed
            )

    def action_view_enrolled_courses(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Enrolled Courses",
            "res_model": "slide.channel.partner",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.partner_id.id)],
            "context": {"create": False},
        }

    @api.model
    def _cron_attendance_compliance_alert(self):
        threshold = 75
        students = self.sudo().search([])
        for student in students:
            if student.attendance_percentage < threshold:
                student.message_post(
                    body=f"Attendance Alert: Attendance below {threshold}%"
                )
