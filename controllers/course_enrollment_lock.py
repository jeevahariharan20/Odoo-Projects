from odoo import http
from odoo.http import request
from odoo.addons.website_slides.controllers.main import WebsiteSlides # pyright: ignore[reportMissingImports]


class WebsiteSlidesInherit(WebsiteSlides):
    
    @http.route()
    def slide_view(self, slide=None, channel=None, **kwargs):

        if self._blocked(slide, channel):
            return self._redirect(channel)

        return super().slide_view(slide=slide, channel=channel, **kwargs)

    @http.route()
    def slide_view_fullscreen(self, slide=None, channel=None, **kwargs):

        if self._blocked(slide, channel):
            return self._redirect(channel)

        return super().slide_view_fullscreen(
            slide=slide,
            channel=channel,
            **kwargs
        )

    def _blocked(self, slide, channel):

        if not slide or not channel:
            return False

        user = request.env.user
        if user._is_public():
            return True

        enrolled = request.env['slide.channel.partner'].sudo().search([
            ('channel_id', '=', channel.id),
            ('partner_id', '=', user.partner_id.id)
        ], limit=1)

        return not bool(enrolled)

    def _redirect(self, channel):
        return request.redirect('/slides/%s?not_enrolled=1' % channel.id)