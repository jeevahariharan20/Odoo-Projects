from odoo import http
from odoo.http import request
import base64


class LMSAssignmentUpload(http.Controller):

    @http.route(
        '/lms/upload/assignment',
        type='http',
        auth='user',
        website=True,
        methods=['POST']
    )
    def upload_assignment(self, **post):

        file = post.get('assignment_file')
        channel_id = int(post.get('channel_id'))

        if not file:
            return request.redirect(request.httprequest.referrer)

        enrollment = request.env['slide.channel.partner'].sudo().search([
            ('partner_id', '=', request.env.user.partner_id.id),
            ('channel_id', '=', channel_id)
        ], limit=1)

        if enrollment:

            attachment = request.env['ir.attachment'].sudo().create({
                'name': file.filename,
                'datas': base64.b64encode(file.read()),
                'res_model': 'slide.channel.partner',
                'res_id': enrollment.id,
                'mimetype': file.content_type,
            })

            enrollment.assignment_attachment_ids = [(4, attachment.id)]

        return request.redirect(
            request.httprequest.referrer + "?uploaded=1"
        )
