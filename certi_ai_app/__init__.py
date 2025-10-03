from flask import Flask
import os


def create_app() -> Flask:
	project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
	templates_path = os.path.join(project_root, "templates")
	static_path = os.path.join(project_root, "static")

	app = Flask(
		__name__,
		instance_relative_config=True,
		template_folder=templates_path,
		static_folder=static_path,
	)

	# Basic config placeholder; extend as needed
	app.config.from_mapping(
		SECRET_KEY="dev",
		UPLOAD_FOLDER=os.path.join("data", "raw_uploads"),
	)

	# Ensure upload directory exists (handle case where a file blocks the path)
	upload_path = app.config["UPLOAD_FOLDER"]
	if os.path.isfile(upload_path):
		fallback_path = os.path.join("data", "uploads")
		app.config["UPLOAD_FOLDER"] = fallback_path
		upload_path = fallback_path
	if not os.path.isdir(upload_path):
		os.makedirs(upload_path, exist_ok=True)

	# Register blueprints/routes
	from .routes import bp as main_bp
	app.register_blueprint(main_bp)

	return app


