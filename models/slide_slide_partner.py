from odoo import models, fields, api


class SlideSlidePartner(models.Model):
    _inherit = 'slide.slide.partner'

    assignment_attachment_ids = fields.Many2many(
        'ir.attachment',
        string='Assignment Upload'
    )

   