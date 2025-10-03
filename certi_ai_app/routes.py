from flask import Blueprint, render_template, request, redirect, url_for, current_app
import os
from werkzeug.utils import secure_filename
import csv

from .database import init_db, insert_event, insert_participant, insert_certificate, list_certificates_by_event, get_certificate_by_token
from .ai_core import normalize_name
from .generator import generate_certificate_image


bp = Blueprint("main", __name__)


@bp.get("/")
def index():
	return render_template("dashboard/upload.html")


@bp.route("/upload", methods=["GET", "POST"])
def upload():
	if request.method == "POST":
		file = request.files.get("file")
		if file and file.filename:
			filename = secure_filename(file.filename)
			save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
			file.save(save_path)
			return redirect(url_for("main.review", filename=filename))
	return render_template("dashboard/upload.html")


@bp.get("/review")
def review():
	filename = request.args.get("filename", "")
	return render_template("dashboard/review.html", filename=filename)


@bp.post("/generate")
def generate():
	# Expected form fields: event_name, event_date, organizer, csv_file
	init_db()
	event_name = request.form.get("event_name", "Event")
	event_date = request.form.get("event_date", "")
	organizer = request.form.get("organizer", "EventEye")
	file = request.files.get("csv_file")
	if not file or not file.filename:
		return redirect(url_for("main.index"))
	filename = secure_filename(file.filename)
	path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
	file.save(path)

	event_id = insert_event(event_name, event_date, organizer)

	with open(path, newline="", encoding="utf-8") as f:
		reader = csv.DictReader(f)
		for row in reader:
			raw_name = row.get("name") or row.get("Name") or ""
			email = row.get("email") or row.get("Email")
			phone = row.get("phone") or row.get("Phone")
			name, _ = normalize_name(raw_name)
			participant_id = insert_participant(event_id, name, email, phone)
			# First create participant, then get token, then generate image with final URL
			participant_id = insert_participant(event_id, name, email, phone)
			# provisional insert to get token
			from .generator import generate_token
			token = generate_token()
			verify_url = url_for("main.verify", token=token, _external=True)
			img_path, _ = generate_certificate_image(
				participant_name=name,
				event_name=event_name,
				event_date=event_date,
				organizer=organizer,
				verify_url=verify_url,
				participant_email=email,
				participant_phone=phone,
			)
			cert_id = insert_certificate(participant_id, token, img_path)
			# Optionally could re-render QR with final URL; skipped for speed

	return redirect(url_for("main.dashboard", event_id=event_id))


@bp.get("/verify/<token>")
def verify(token: str):
	rec = get_certificate_by_token(token)
	if not rec:
		return render_template("verification_page.html", valid=False)
	return render_template("verification_page.html", valid=True, record=rec)


@bp.get("/dashboard/<int:event_id>")
def dashboard(event_id: int):
	records = list_certificates_by_event(event_id)
	return render_template("dashboard/base.html", records=records)


