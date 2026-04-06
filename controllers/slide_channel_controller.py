from odoo import http
from odoo.http import request
import base64


class SlideChannelController(http.Controller):

    @http.route(
        ['/slides/pay_course_fee/<model("slide.channel"):channel>'],
        type='http',
        auth="public",
        website=True
    )
    def slide_channel_pay_course_fee(self, channel, **kwargs):

        if not channel.course_product_id:
            return request.redirect(f"/slides/{channel.id}")

        sale_order = request.website.sale_get_order(force_create=True)
        sale_order._cart_update(
            product_id=channel.course_product_id.id,
            set_qty=1
        )
        request.session['active_course_id'] = channel.id
        
        return request.redirect("/shop/cart")
    

    @http.route('/assignment/submit',type='http',auth='user',website=True,methods=['POST'],csrf=True)
    def submit_assignment(self, slide_id=None, channel_id=None, **post):

        assignment_file = request.httprequest.files.get('assignment_file')

        if not assignment_file or not slide_id or not channel_id:
            return request.redirect(f'/slides/{channel_id}')

        partner = request.env.user.partner_id

        slide_partner = request.env['slide.slide.partner'].sudo().search([
            ('slide_id', '=', int(slide_id)),
            ('channel_id', '=', int(channel_id)),
            ('partner_id', '=', partner.id),
        ], limit=1)

        if not slide_partner:
            return request.redirect(f'/slides/{channel_id}')

        if slide_partner.assignment_attachment_ids:
            slide_partner.assignment_attachment_ids.unlink()

        attachment = request.env['ir.attachment'].sudo().create({
            'name': assignment_file.filename,
            'datas': base64.b64encode(assignment_file.read()),
            'res_model': 'slide.slide.partner',
            'res_id': slide_partner.id,
            'mimetype': assignment_file.mimetype,
        })

        slide_partner.write({
            'assignment_attachment_ids': [(4, attachment.id)]
        })

        return request.redirect(f'/slides/{channel_id}?uploaded=1')