from odoo import http
from odoo.http import request
from datetime import datetime
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT


class TrainerPortal(http.Controller):

    @http.route(['/trainer/dashboard'], type='http', auth='user', website=True)
    def trainer_dashboard(self):

        user = request.env.user

        employee = request.env['hr.employee'].sudo().search([
            ('user_id', '=', user.id),
            ('is_trainer', '=', True)
        ], limit=1)

        if not employee:
            return request.redirect('/my')

        trainer = request.env['lms.trainer'].sudo().search([
            ('employee_id', '=', employee.id)
        ], limit=1)

        Attendance = request.env['hr.attendance'].sudo()

        open_att = Attendance.search([
            ('employee_id', '=', employee.id),
            ('check_out', '=', False)
        ], limit=1)

        if not open_att:
            Attendance.create({
                'employee_id': employee.id,
                'check_in': datetime.now().strftime(
                    DEFAULT_SERVER_DATETIME_FORMAT
                )
            })

        return request.render(
            'training_academy.portal_trainer_dashboard',
            {
                'trainer': trainer,
                'employee': employee,
                'batches': trainer.batch_ids if trainer else [],
                'courses': trainer.course_ids if trainer else [],
            }
        )
