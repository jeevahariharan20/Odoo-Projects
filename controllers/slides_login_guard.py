from odoo import http
from odoo.http import request


class SlidesLoginGuard(http.Controller):

    @http.route(['/slides'], type='http', auth='public', website=True)
    def slides_guard(self, **kw):

        if not request.session.uid:
            return request.redirect('/web/login?redirect=/slides')

        return request.redirect('/slides/all')
