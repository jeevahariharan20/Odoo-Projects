from odoo import models, fields

class SlideChannel(models.Model):
    _inherit = "slide.channel"

    course_fee = fields.Monetary(
        string="Pay & Enroll",
        currency_field="currency_id"
    )
    currency_id = fields.Many2one(
        'res.currency',
        string="Currency",
        default=lambda self: self.env.company.currency_id,
        readonly=True
    )
    trainer_id = fields.Many2one(
        'lms.trainer',
        string="Trainer",
        help="Trainer responsible for this course"
    )
    course_product_id = fields.Many2one(
        'product.product',
        string="Course Product",
        domain="[('sale_ok', '=', True)]",
        help="Product used as the course enrollment fee for this course"
    )

    