from odoo import models, fields, api


class SlideChannelPartner(models.Model):
    _inherit = "slide.channel.partner"

    batch_id = fields.Many2one(
        "lms.batch",
        string="Batch",
        ondelete="set null",
        index=True,
    )

    trainer_id = fields.Many2one(
        "lms.trainer",
        string="Assigned Trainer",
        domain="[('id', 'in', available_trainer_ids)]",
        index=True,
    )

    available_trainer_ids = fields.Many2many(
        "lms.trainer",
        compute="_compute_available_trainer_ids",
        store=False,
    )

    show_assessment = fields.Boolean(
        compute="_compute_show_assessment",
        store=False
    )

    def _compute_available_trainer_ids(self):
        for rec in self:
            rec.available_trainer_ids = rec.batch_id.trainer_ids if rec.batch_id else False

    state = fields.Selection(
        [
            ("not_started", "Not Started"),
            ("ongoing", "Ongoing"),
            ("completed", "Completed"),
        ],
        string="Status",
        compute="_compute_state",
        store=True,
    )

    completion_rate = fields.Float(
        string="Completion (%)",
        compute="_compute_completion_rate",
        store=True,
    )

    @api.depends("completion")
    def _compute_completion_rate(self):
        for rec in self:
            rec.completion_rate = rec.completion or 0.0

    @api.depends("completion")
    def _compute_state(self):
        for rec in self:
            if rec.completion == 100:
                rec.state = "completed"
            elif rec.completion > 0:
                rec.state = "ongoing"
            else:
                rec.state = "not_started"

    assignment_attachment_ids = fields.Many2many(
        "ir.attachment",
        string="Assignment Upload"
    )

    assignment_marks = fields.Float(string="Assignment Marks")
    attendance_marks = fields.Float(string="Attendance Marks")

    total_marks = fields.Float(
        string="Total Marks",
        compute="_compute_total_marks",
        store=True,
    )

    overall_grade = fields.Selection(
        [
            ("A", "A"),
            ("B", "B"),
            ("C", "C"),
            ("D", "D"),
            ("F", "F"),
        ],
        string="Overall Grade",
        compute="_compute_overall_grade",
        store=True,
    )

    def _compute_total_marks(self):
        for rec in self:
            rec.total_marks = (rec.assignment_marks or 0.0) + (rec.attendance_marks or 0.0)

    def _compute_overall_grade(self):
        for rec in self:
            if rec.total_marks >= 75:
                rec.overall_grade = "A"
            elif rec.total_marks >= 60:
                rec.overall_grade = "B"
            elif rec.total_marks >= 50:
                rec.overall_grade = "C"
            elif rec.total_marks >= 40:
                rec.overall_grade = "D"
            else:
                rec.overall_grade = "F"

    student_email = fields.Char(
        string="Email",
        related="partner_id.email",
        store=True,
        readonly=True,
    )

    course_responsible_id = fields.Many2one(
        "res.users",
        string="Responsible",
        related="channel_id.user_id",
        store=True,
        readonly=True,
    )

    lesson_progress_ids = fields.One2many(
        comodel_name="slide.slide.partner",
        compute="_compute_lesson_progress_ids",
        string="Lessons and Points",
        readonly=True,
    )

    def _compute_lesson_progress_ids(self):
        SlidePartner = self.env["slide.slide.partner"]
        for rec in self:
            rec.lesson_progress_ids = SlidePartner.search([
                ("partner_id", "=", rec.partner_id.id),
                ("channel_id", "=", rec.channel_id.id),
            ])

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)

        Student = self.env["lms.student"].sudo()
        Batch = self.env["lms.batch"].sudo()

        for rec in records:
            if not rec.batch_id:
                student = Student.search(
                    [("partner_id", "=", rec.partner_id.id)],
                    limit=1,
                )
                if not student:
                    continue

                batch = Batch.search([
                    ("course_id", "=", rec.channel_id.id),
                    ("batch_mode", "=", student.batch_mode),
                    ("active", "=", True),
                ], limit=1)

                if batch:
                    rec.batch_id = batch.id

                    if not student.batch_id:
                        student.batch_id = batch.id

                    batch.student_ids = [(4, student.id)]

            if not rec.trainer_id and rec.batch_id and rec.batch_id.trainer_ids:
                rec.trainer_id = rec.batch_id.trainer_ids[0]

        return records
    
    def _compute_show_assessment(self):
        SlidePartner = self.env['slide.slide.partner']

        for rec in self:

            slides = self.env['slide.slide'].search([
                ('channel_id', '=', rec.channel_id.id),
                ('slide_type', 'in', ['video', 'document', 'quiz']),
                ('is_published', '=', True),
            ])

            total = len(slides)

            completed = SlidePartner.search_count([
                ('slide_id', 'in', slides.ids),
                ('partner_id', '=', rec.partner_id.id),
                ('completed', '=', True),
            ])

            rec.show_assessment = bool(
                total > 0 and completed == total
            )
