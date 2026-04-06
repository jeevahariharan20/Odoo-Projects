from odoo import http
from odoo.http import request


class TrainingAcademyWebsite(http.Controller):

    @http.route("/", type="http", auth="public", website=True)
    def academy_home(self):
        courses = request.env["slide.channel"].sudo().search([
            ("is_published", "=", True)
        ])
        return request.render(
            "training_academy.website_home",
            {"courses": courses}
        )

    @http.route("/course/register", type="http", auth="user", website=True)
    def course_register(self, **kw):

        course_id = kw.get("course_id")

        if not course_id:
            course_id = request.session.get("active_course_id")

        if not course_id:
            return request.redirect("/")

        request.session["active_course_id"] = int(course_id)

        course = request.env["slide.channel"].sudo().browse(int(course_id))

        if not course.exists():
            return request.redirect("/")

        return request.render(
            "training_academy.website_register",
            {
                "course": course,
            }
        )

    @http.route("/course/register/success", type="http", auth="user", website=True)
    def course_register_success(self, **kw):
        course_id = request.session.get("last_course_id")

        course = False
        if course_id:
            course = request.env["slide.channel"].sudo().browse(int(course_id))

        return request.render(
            "training_academy.website_success",
            {"course": course}
        )
