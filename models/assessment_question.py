from odoo import models, fields

class SurveyQuestion(models.Model):
    _inherit = "survey.question"

    difficulty = fields.Selection([
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ], default='medium'
    ,string="Difficulty Level")

    skill_tag = fields.Char(string="Skill Area")
    weight = fields.Float(default=1.0)
