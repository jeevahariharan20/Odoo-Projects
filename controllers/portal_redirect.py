from odoo import http
from odoo.http import request
from datetime import datetime
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT


class PortalRedirect(http.Controller):

    @http.route(
        "/portal/redirect",
        type="http",
        auth="user",
        website=True
    )
    def portal_redirect(self):

        user = request.env.user

        employee = request.env["hr.employee"].sudo().search([
            ("user_id", "=", user.id),
            ("is_trainer", "=", True)
        ], limit=1)

        if employee:

            Attendance = request.env["hr.attendance"].sudo()

            open_attendance = Attendance.search([
                ("employee_id", "=", employee.id),
                ("check_out", "=", False),
            ], limit=1)

            if not open_attendance:
                Attendance.create({
                    "employee_id": employee.id,
                    "check_in": datetime.now().strftime(
                        DEFAULT_SERVER_DATETIME_FORMAT
                    ),
                })

            return request.redirect("/trainer/dashboard")

        student = request.env["lms.student"].sudo().search([
            ("partner_id", "=", user.partner_id.id)
        ], limit=1)

        if student:
            return request.redirect("/my/training/schedule")

        return request.redirect("/my")
