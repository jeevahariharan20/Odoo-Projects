from odoo import models, api
from datetime import datetime
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT
import re


class ResUsers(models.Model):
    _inherit = "res.users"


    @api.model
    def _get_login_domain(self, login):

        if login:
            cleaned = re.sub(r'\D', '', login)

            if cleaned:
                return [
                    '|',
                    ('login', '=', login),
                    ('partner_id.phone', 'like', cleaned[-10:])
                ]

        return [('login', '=', login)]

    def _update_last_login(self):
        res = super()._update_last_login()

        for user in self:
            if user.has_group("base.group_user"):
                user._trainer_auto_hr_checkin()

        return res

    def _trainer_auto_hr_checkin(self):
        self.ensure_one()

        employee = self.env["hr.employee"].sudo().search([
            ("user_id", "=", self.id),
            ("is_trainer", "=", True)
        ], limit=1)

        if not employee:
            return

        Attendance = self.env["hr.attendance"].sudo()

        open_attendance = Attendance.search([
            ("employee_id", "=", employee.id),
            ("check_out", "=", False)
        ], limit=1)

        if open_attendance:
            return

        Attendance.create({
            "employee_id": employee.id,
            "check_in": datetime.now().strftime(
                DEFAULT_SERVER_DATETIME_FORMAT
            )
        })
