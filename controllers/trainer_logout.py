from odoo import http
from odoo.http import request
from datetime import datetime


class TrainerLogout(http.Controller):

    @http.route('/web/logout', type='http', auth='user', website=True)
    def trainer_logout(self, redirect='/web'):

        user = request.env.user

        employee = request.env['hr.employee'].sudo().search([
            ('user_id', '=', user.id),
            ('is_trainer', '=', True)
        ], limit=1)

        if employee:
            Attendance = request.env['hr.attendance'].sudo()

            open_attendance = Attendance.search([
                ('employee_id', '=', employee.id),
                ('check_out', '=', False)
            ], limit=1)

            if open_attendance:
                open_attendance.write({
                    'check_out': datetime.now()
                })

        return request.redirect(redirect)
