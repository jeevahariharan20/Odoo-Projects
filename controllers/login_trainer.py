from odoo import http
from odoo.http import request
from datetime import datetime
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT


class TrainerLoginSuccess(http.Controller):

    @http.route('/web/login_successful', type='http', auth='user', website=True)
    def trainer_after_login(self, **kw):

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

            if not open_attendance:
                Attendance.create({
                    'employee_id': employee.id,
                    'check_in': datetime.now().strftime(
                        DEFAULT_SERVER_DATETIME_FORMAT
                    )
                })

        return request.redirect('/my')
