import os
import uuid
from typing import Tuple
from PIL import Image, ImageDraw, ImageFont, ImageOps
import qrcode


OUTPUT_DIR = os.path.join("static", "generated")


def ensure_output_dir() -> None:
	os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_token() -> str:
	return uuid.uuid4().hex[:12]


def generate_certificate_image(
	participant_name: str,
	event_name: str,
	event_date: str,
	organizer: str,
	verify_url: str,
	participant_email: str = None,
	participant_phone: str = None,
	template_path: str = None,
) -> Tuple[str, str]:
	"""Create a professional certificate PNG with branding, border, seal, and QR.

	Returns (file_path, token).
	"""
	ensure_output_dir()
	token = generate_token()
	filename = f"cert_{token}.png"
	file_path = os.path.join(OUTPUT_DIR, filename)

	# Background
	width, height = 1654, 1169  # ~A3 @150dpi-ish
	if template_path and os.path.isfile(template_path):
		img = Image.open(template_path).convert("RGBA").resize((width, height))
	else:
		# Gradient background with subtle vignette
		img = Image.new("RGB", (width, height), color=(245, 245, 245))
		gradient = Image.new("L", (1, height))
		for y in range(height):
			gradient.putpixel((0, y), int(235 - 35 * (y / height)))
		grad = gradient.resize((width, height))
		img = Image.merge("RGB", (ImageOps.colorize(grad, (245,247,252), (232,238,255)).split()))

	# Draw context
	draw = ImageDraw.Draw(img)

	# Decorative double border
	outer_pad = 40
	inner_pad = 80
	border_color = (210, 184, 120)  # gold
	secondary_border = (230, 210, 160)
	draw.rectangle([outer_pad, outer_pad, width - outer_pad, height - outer_pad], outline=border_color, width=6)
	draw.rectangle([inner_pad, inner_pad, width - inner_pad, height - inner_pad], outline=secondary_border, width=2)

	# Attempt to place logo (top-left)
	logo_path = os.path.join("static", "css", "img", "eventeye_logo.png")
	if not os.path.isfile(logo_path):
		# fallback to static/img if css path differs
		logo_path = os.path.join("static", "img", "eventeye_logo.png")
	if os.path.isfile(logo_path):
		try:
			logo = Image.open(logo_path).convert("RGBA")
			max_w, max_h = 220, 80
			logo.thumbnail((max_w, max_h))
			img.paste(logo, (inner_pad + 10, inner_pad + 10), logo)
		except Exception:
			pass

	# Fonts (fallback to default if not found)
	def load_font(name: str, size: int):
		for candidate in [name, "arial.ttf", "DejaVuSans.ttf"]:
			try:
				return ImageFont.truetype(candidate, size)
			except Exception:
				continue
		return ImageFont.load_default()

	font_title = load_font("Cinzel-Bold.ttf", 76)
	font_name = load_font("Cinzel-Bold.ttf", 66)
	font_meta = load_font("DejaVuSans.ttf", 34)
	font_small = load_font("DejaVuSans.ttf", 24)

	# Headline
	center_x = width // 2
	draw.text((center_x, inner_pad + 80), "Certificate of Achievement", fill=(25, 32, 48), anchor="mm", font=font_title)

	# Horizontal divider
	y_div = inner_pad + 140
	draw.line([(inner_pad + 60, y_div), (width - inner_pad - 60, y_div)], fill=secondary_border, width=2)

	# Presented to
	draw.text((center_x, y_div + 70), "Presented to", fill=(70, 80, 100), anchor="mm", font=font_small)
	draw.text((center_x, y_div + 140), participant_name, fill=(20, 24, 38), anchor="mm", font=font_name)

	# Another divider under name
	draw.line([(inner_pad + 260, y_div + 178), (width - inner_pad - 260, y_div + 178)], fill=(200, 206, 230), width=2)

	# Meta block
	meta = f"For successfully participating in {event_name}"
	draw.text((center_x, y_div + 230), meta, fill=(60, 70, 90), anchor="mm", font=font_meta)

	# Participant contact details (if available)
	if participant_email or participant_phone:
		contact_y = y_div + 300
		if participant_email:
			draw.text((center_x, contact_y), f"Email: {participant_email}", fill=(80, 90, 110), anchor="mm", font=font_small)
			contact_y += 35
		if participant_phone:
			draw.text((center_x, contact_y), f"Phone: {participant_phone}", fill=(80, 90, 110), anchor="mm", font=font_small)

	# Footer meta (date, organizer)
	draw.text((center_x, height - inner_pad - 180), f"Date: {event_date}", fill=(60, 70, 90), anchor="mm", font=font_small)
	draw.text((center_x, height - inner_pad - 140), f"Organizer: {organizer}", fill=(60, 70, 90), anchor="mm", font=font_small)

	# Gold seal (bottom-left)
	seal_r = 70
	seal_x, seal_y = inner_pad + 60, height - inner_pad - 160
	draw.ellipse([seal_x - seal_r, seal_y - seal_r, seal_x + seal_r, seal_y + seal_r], fill=(227, 190, 92), outline=(196, 160, 62), width=6)
	draw.text((seal_x, seal_y), "EventEye", fill=(40, 30, 10), anchor="mm", font=font_small)

	# Signature lines (bottom area)
	line_y = height - inner_pad - 70
	left_sig_x = center_x - 300
	right_sig_x = center_x + 300
	
	# Add dummy signature image (if available)
	signature_path = os.path.join("static", "img", "signature.png")
	if os.path.isfile(signature_path):
		try:
			signature = Image.open(signature_path).convert("RGBA")
			sig_w, sig_h = 200, 60
			signature.thumbnail((sig_w, sig_h))
			# Place signature above the left signature line
			sig_pos = (left_sig_x - sig_w//2, line_y - sig_h - 10)
			img.paste(signature, sig_pos, signature)
		except Exception:
			pass
	
	draw.line([(left_sig_x - 180, line_y), (left_sig_x + 180, line_y)], fill=(180, 190, 210), width=2)
	draw.text((left_sig_x, line_y + 28), "Authorized Signatory", fill=(90, 100, 120), anchor="mm", font=font_small)
	draw.line([(right_sig_x - 180, line_y), (right_sig_x + 180, line_y)], fill=(180, 190, 210), width=2)
	draw.text((right_sig_x, line_y + 28), organizer, fill=(90, 100, 120), anchor="mm", font=font_small)

	# QR code (bottom-right)
	qr = qrcode.QRCode(box_size=6, border=2)
	qr.add_data(verify_url or "https://eventeye.example/verify")
	qr.make(fit=True)
	qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
	qr_size = 260
	qr_img = qr_img.resize((qr_size, qr_size))
	qr_pos = (width - inner_pad - qr_size, height - inner_pad - qr_size)
	img.paste(qr_img, qr_pos)

	img.save(file_path)
	return file_path, token

