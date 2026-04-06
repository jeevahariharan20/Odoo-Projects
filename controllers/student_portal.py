from odoo import http, fields
from odoo.http import request
from odoo.exceptions import AccessError


class StudentPortalController(http.Controller):

    @http.route(
        "/my/training/schedule",
        type="http",
        auth="user",
        website=True
    )
    def my_training_schedule(self):

        user = request.env.user
        partner = user.partner_id

        student = request.env["lms.student"].sudo().search(
            [("partner_id", "=", partner.id)],
            limit=1
        )

        if not student:
            raise AccessError("You are not registered as a student.")

        sessions = []
        attendance_map = {}

        if student.batch_id:
            sessions = request.env["lms.batch.session"].sudo().search([
                ("batch_id", "=", student.batch_id.id)
            ])

            attendances = request.env["lms.attendance"].sudo().search([
                ("student_id", "=", student.id),
                ("session_id", "in", sessions.ids),
            ])

            attendance_map = {
                att.session_id.id: att
                for att in attendances
            }

        return request.render(
            "training_academy.portal_my_training_schedule",
            {
                "student": student,
                "batch": student.batch_id,
                "sessions": sessions,
                "attendance_map": attendance_map,
            }
        )
    @http.route(
        "/my/attendance",
        type="http",
        auth="user",
        website=True
    )
    def my_attendance(self):

        partner = request.env.user.partner_id

        student = request.env["lms.student"].sudo().search(
            [("partner_id", "=", partner.id)],
            limit=1
        )

        if not student:
            raise AccessError("You are not registered as a student.")

        attendances = request.env["lms.attendance"].sudo().search(
            [("student_id", "=", student.id)],
            order="session_id.start_datetime desc"
        )

        return request.render(
            "training_academy.portal_my_attendance",
            {
                "student": student,
                "attendances": attendances,
            }
        )
    @http.route(
        "/my/session/checkin/<int:attendance_id>",
        type="http",
        auth="user",
        website=True
    )
    def session_checkin(self, attendance_id):

        attendance = request.env["lms.attendance"].sudo().browse(attendance_id)

        if not attendance.exists():
            return request.not_found()

        student = request.env["lms.student"].sudo().search(
            [("partner_id", "=", request.env.user.partner_id.id)],
            limit=1
        )

        if not student or attendance.student_id.id != student.id:
            raise AccessError("You are not allowed to check in for this session.")

        if attendance.check_in_time:
            return request.redirect("/my/training/schedule")

        attendance.write({
            "check_in_time": fields.Datetime.now(),
            "status": "present",
        })

        return request.redirect("/my/training/schedule")
