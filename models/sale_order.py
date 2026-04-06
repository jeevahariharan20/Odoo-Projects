from odoo import models, fields
from odoo.exceptions import UserError


class SaleOrderLead(models.Model):
    _inherit = "sale.order"

    lead_id = fields.Many2one(
        'crm.lead',
        string="CRM Lead",
        ondelete='set null',
        index=True
    )

    def action_confirm(self):
        res = super().action_confirm()

        SlideChannelPartner = self.env['slide.channel.partner'].sudo()
        Student = self.env['lms.student'].sudo()
        Batch = self.env['lms.batch'].sudo()

        for order in self:
            lead = order.lead_id
            if not lead or not lead.partner_id:
                continue

            won_stage = self.env['crm.stage'].sudo().search(
                [('is_won', '=', True)],
                limit=1
            )
            if won_stage:
                lead.stage_id = won_stage.id

            lead.payment_status = 'paid'

            student_vals = {
                'partner_id': lead.partner_id.id,
                'dob': lead.dob,
                'gender': lead.gender,
                'country_id': lead.country_id.id if lead.country_id else False,
                'qualification': lead.qualification,
                'graduation_year': lead.graduation_year,
                'last_institution': lead.last_institution,
                'gpa': lead.gpa,
                'batch_mode': lead.batch_mode,
            }

            student = Student.search(
                [('partner_id', '=', lead.partner_id.id)],
                limit=1
            )

            if student:
                student.write(student_vals)
            else:
                student = Student.create(student_vals)

            lead.student_id = student.id

            if not lead.course_product_id:
                continue

            channel = self.env['slide.channel'].sudo().search(
                [('course_product_id', '=', lead.course_product_id.id)],
                limit=1
            )

            if not channel:
                continue

            existing = SlideChannelPartner.search([
                ('channel_id', '=', channel.id),
                ('partner_id', '=', lead.partner_id.id),
            ], limit=1)

            if not existing:
                SlideChannelPartner.create({
                    'channel_id': channel.id,
                    'partner_id': lead.partner_id.id,
                })

            if not student.batch_id:
                batch = Batch.search([
                    ('course_id', '=', channel.id),
                    ('batch_mode', '=', student.batch_mode),
                    ('active', '=', True),
                ], limit=1)

                if not batch:
                    raise UserError(
                        "No active batch available for this course "
                        "and training mode. Please contact admin."
                    )

                student.batch_id = batch.id
                batch.student_ids = [(4, student.id)]

        return res
