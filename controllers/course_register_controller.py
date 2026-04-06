from odoo import http
from odoo.http import request
import base64


class CourseRegisterController(http.Controller):

    @http.route('/course/register/submit', type='http', auth='public', website=True, csrf=True)
    def course_register_submit(self, **post):

        stage = request.env['crm.stage'].sudo().search(
            [('name', '=', 'New')],
            limit=1
        )

        course_product = False
        expected_revenue = 0.0
        channel = False 

        if post.get('course_id'):
            channel = request.env['slide.channel'].sudo().browse(
                int(post.get('course_id'))
            )
            if channel and channel.course_product_id:
                course_product = channel.course_product_id
                expected_revenue = course_product.list_price or 0.0

        country_name = '-'
        if post.get('country_id'):
            country = request.env['res.country'].sudo().browse(
                int(post.get('country_id'))
            )
            if country.exists():
                country_name = country.name

        description = f"""
        <h3>Admission Form Submission</h3>

        <h4>Contact Information</h4>
        <ul>
            <li><b>Name:</b> {post.get('name')}</li>
            <li><b>Email:</b> {post.get('email')}</li>
            <li><b>Phone:</b> {post.get('phone')}</li>
        </ul>

        <h4>Personal Details</h4>
        <ul>
            <li><b>Date of Birth:</b> {post.get('dob') or '-'}</li>
            <li><b>Gender:</b> {post.get('gender') or '-'}</li>
            <li><b>Nationality:</b> {post.get('nationality') or '-'}</li>
            <li><b>Country:</b> {country_name}</li>
            <li><b>Training Mode:</b> {post.get('batch_mode') or '-'}</li>
        </ul>

        <h4>Academic Information</h4>
        <ul>
            <li><b>Highest Qualification:</b> {post.get('qualification') or '-'}</li>
            <li><b>Graduation Year:</b> {post.get('graduation_year') or '-'}</li>
            <li><b>Institution:</b> {post.get('last_institution') or '-'}</li>
            <li><b>GPA:</b> {post.get('gpa') or '-'}</li>
        </ul>
        """

        binary_values = {}

        for field in ['passport_photo', 'id_proof', 'experience_certificate']:
            file = request.httprequest.files.get(field)
            if file:
                binary_values[field] = base64.b64encode(file.read())

        cert_files = request.httprequest.files.getlist('certificates')
        if cert_files:
            binary_values['certificates'] = base64.b64encode(
                cert_files[0].read()
            )

        Partner = request.env['res.partner'].sudo()
        partner = Partner.search(
            [('email', '=', post.get('email'))],
            limit=1
        )

        if not partner:
            partner = Partner.create({
                'name': post.get('name'),
                'email': post.get('email'),
                'phone': post.get('phone'),
                'customer_rank': 1,
            })

        lead = request.env['crm.lead'].sudo().create({
            'name': f"Course Application - {partner.name}",
            'type': 'opportunity',
            'partner_id': partner.id,
            'contact_name': partner.name,
            'email_from': partner.email,
            'phone': partner.phone,
            'description': description,
            'stage_id': stage.id if stage else False,

            'course_id': channel.id if channel else False, 
            'course_product_id': course_product.id if course_product else False,
            'expected_revenue': expected_revenue,
            'batch_mode': post.get('batch_mode'),
            'dob': post.get('dob') or False,
            'gender': post.get('gender') or False,
            'country_id': int(post.get('country_id')) if post.get('country_id') else False,
            'qualification': post.get('qualification') or False,
            'graduation_year': post.get('graduation_year') or False,
            'last_institution': post.get('last_institution') or False,
            'gpa': float(post.get('gpa')) if post.get('gpa') else 0.0,

            **binary_values,
        })

        sale_order = request.website.sale_get_order(force_create=True)
        sale_order.write({
            'partner_id': partner.id,
            'lead_id': lead.id
        })

        sale_order._cart_update(
            product_id=course_product.id,
            set_qty=1
        )

        request.session['last_course_id'] = post.get('course_id')

        return request.redirect('/course/register/success')
    
    @http.route(['/shop/confirmation'], type='http', auth="public", website=True)
    def shop_confirmation(self, **post):

        response = super().shop_confirmation(**post)

        order = request.website.sale_get_order()

        if order and order.lead_id and order.lead_id.course_id:
            course = order.lead_id.course_id

            request.session['sale_order_id'] = None

            return request.redirect(f"/slides/{course.id}")

        return response

