import pyotp
import qrcode
from io import BytesIO


def generate_secret():
    """Generate a unique secret key for a user."""
    return pyotp.random_base32() 


def generate_qr_code(username, secret):
    """Generate a QR code for Google Authenticator."""

    totp = pyotp.TOTP(secret) #generate a TOTP(time-Based One Time Password) using the user' secret key

    uri = totp.provisioning_uri(
        name=username,
        issuer_name="CST1510 Data App"
    ) #this uri allows google authenticator to configure this account

    qr = qrcode.make(uri) #converts uri into a qr code

    image = BytesIO()  #stores qr code image into a in memory file
    
    qr.save(image, format="PNG") #saves qr code as a pnj image
    
    image.seek(0) #moves reading position back to the beggining of the image

    return image


def verify_code(secret, code):
    """Verify the six-digit authentication code."""

    totp = pyotp.TOTP(secret)

    return totp.verify(code, valid_window=1) #checks whether enterd code is valid