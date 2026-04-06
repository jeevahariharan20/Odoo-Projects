from odoo.addons.auth_signup.controllers.main import AuthSignupHome # pyright: ignore[reportMissingImports]
from odoo.addons.web.controllers.home import SIGN_UP_REQUEST_PARAMS # pyright: ignore[reportMissingImports]
from odoo.exceptions import UserError
import re

SIGN_UP_REQUEST_PARAMS.add('phone')
SIGN_UP_REQUEST_PARAMS.add('country_code')


class CustomSignup(AuthSignupHome):

    def _prepare_signup_values(self, qcontext):
        values = super()._prepare_signup_values(qcontext)

        phone = qcontext.get("phone")
        code = qcontext.get("country_code")

        if not phone:
            raise UserError("Phone number is required")

        phone = re.sub(r'\D', '', phone)

        if len(phone) != 10:
            raise UserError("Phone must be exactly 10 digits")

        values["phone"] = f"{code}{phone}"

        return values
