from odoo import http
from odoo.http import request
from odoo.exceptions import AccessError

class PortalAssessmentController(http.Controller):

    @http.route(
        '/my/course/<int:course_id>/assessment',
        type='http',
        auth='user',
        website=True
    )
    def start_assessment(self, course_id):

        partner = request.env.user.partner_id
        student = request.env['lms.student'].sudo().search(
            [('partner_id', '=', partner.id)],
            limit=1
        )

        course = request.env['slide.channel'].sudo().browse(course_id)
        assessment = request.env['survey.survey'].sudo().search([
            ('course_id', '=', course.id),
            ('is_certification_exam', '=', True)
        ], limit=1)

        if not student or not student.eligible_for_exam:
            raise AccessError("You are not eligible for this assessment.")

        if not assessment:
            raise AccessError("Assessment not configured.")

        return request.redirect(
            f"/survey/start/{assessment.access_token}"
        )
