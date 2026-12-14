import pyotp
import qrcode
from io import BytesIO


def generate_secret():
    """Generate a unique secret key for a user."""
    return pyotp.random_base32()


def generate_qr_code(username, secret):
    """Generate a QR code for Google Authenticator."""

    totp = pyotp.TOTP(secret)

    uri = totp.provisioning_uri(
        name=username,
        issuer_name="CST1510 Data App"
    )

    qr = qrcode.make(uri)

    image = BytesIO()
    qr.save(image, format="PNG")
    image.seek(0)

    return image


def verify_code(secret, code):
    """Verify the six-digit authentication code."""

    totp = pyotp.TOTP(secret)

    return totp.verify(code, valid_window=1)