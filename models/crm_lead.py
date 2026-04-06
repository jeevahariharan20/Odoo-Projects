from odoo import models, fields, api
from odoo.exceptions import UserError


class CrmLead(models.Model):
    _inherit = "crm.lead"
    
    student_id = fields.Many2one(
        "lms.student",
        string="Student",
        readonly=True
    )

    course_id = fields.Many2one(
        "slide.channel",
        string="Course"
    )

    course_product_id = fields.Many2one(
        'product.product',
        string="Course Applied For",
        tracking=True,
    )
    batch_mode = fields.Selection(
        [
            ('online', 'Online'),
            ('offline', 'Offline'),
            ('hybrid', 'Hybrid'),
        ],
        string="Training Mode",
        tracking=True
    )
    payment_link = fields.Char(
        string="Payment Link",
        help="Share this link with the customer to complete payment"
    )

    payment_status = fields.Selection(
        [
            ('not_paid', 'Not Paid'),
            ('paid', 'Paid'),
        ],
        string="Payment Status",
        default='not_paid'
    )

    passport_photo = fields.Binary(
        string="Passport Size Photograph",
        attachment=True
    )

    certificates = fields.Binary(
        string="Certificates",
        attachment=True
    )

    id_proof = fields.Binary(
        string="Government ID",
        attachment=True
    )

    experience_certificate = fields.Binary(
        string="Experience Certificate",
        attachment=True
    )
    dob = fields.Date()
    gender = fields.Selection([
    ('male', 'Male'),
    ('female', 'Female'),
    ('other', 'Other'),
    ])
    country_id = fields.Many2one('res.country')
    qualification = fields.Selection([
    ('associate', 'Associate'),
    ('bachelor', 'Bachelor'),
    ('master', 'Master'),
    ('phd', 'PhD'),
     ])
    graduation_year = fields.Char()
    last_institution = fields.Char()
    gpa = fields.Float()

    @api.onchange('course_product_id')
    def _onchange_course_id_set_expected_revenue(self):
        for lead in self:
            if lead.course_product_id:
                lead.expected_revenue = lead.course_product_id.list_price

    def action_approve_send(self):
        self.ensure_one()

        stage = self.env['crm.stage'].sudo().search(
            [('name', '=', 'Qualified')], limit=1
        )
        if stage:
            self.stage_id = stage.id

        if not self.course_product_id:
            raise UserError("No course product linked to this application.")

        if not self.course_id:
            raise UserError("No course linked to this application.")

        if not self.partner_id:
            raise UserError("Customer is missing on this lead.")

        order = self.env['sale.order'].sudo().create({
            'partner_id': self.partner_id.id,
            'lead_id': self.id,
        })

        self.env['sale.order.line'].sudo().create({
            'order_id': order.id,
            'product_id': self.course_product_id.id,
            'product_uom_qty': 1,
            'price_unit': self.course_product_id.list_price,
        })

        if not order.access_token:
            order.access_token = self.env['ir.config_parameter'].sudo().get_param(
                'database.uuid'
            )

        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')

        payment_link = (
            f"{base_url}/shop/payment"
            f"?order_id={order.id}"
            f"&access_token={order.access_token}"
            f"&return_url={base_url}/slides/{self.course_id.id}"
        )

        self.write({
            'payment_link': payment_link,
            'expected_revenue': self.course_product_id.list_price,
        })

        template = self.env.ref(
            'training_academy.mail_template_course_payment',
            raise_if_not_found=False
        )
        if template:
            template.sudo().send_mail(self.id, force_send=True)

        return True
