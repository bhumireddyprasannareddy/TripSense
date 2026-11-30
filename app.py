from flask import Flask, render_template, redirect, url_for, flash
from config import Config
from extensions import db, login_manager
from models import User, Destination, Package
from routes.auth import auth_bp
from routes.main import main_bp
from routes.planner import planner_bp
from routes.booking import booking_bp
from routes.admin import admin_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(planner_bp, url_prefix="/planner")
    app.register_blueprint(booking_bp, url_prefix="/booking")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    @app.cli.command("init-db")
    def init_db():
        db.create_all()
        if not Destination.query.first():
            samples = [
                Destination(name="Goa", country="India", description="Golden beaches, forts and lively coastal towns.", image_url="https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=1200", best_time="November–February"),
                Destination(name="Jaipur", country="India", description="Explore royal palaces, colourful markets and historic forts.", image_url="https://images.unsplash.com/photo-1599661046827-dacff0c0f09a?w=1200", best_time="October–March"),
                Destination(name="Munnar", country="India", description="Rolling tea gardens, misty hills and peaceful nature.", image_url="https://images.unsplash.com/photo-1566837497312-7be4a2c6e7c5?w=1200", best_time="September–May"),
                Destination(name="Kerala", country="India", description="Backwaters, green landscapes and relaxed houseboat journeys.", image_url="https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=1200", best_time="October–March"),
            ]
            db.session.add_all(samples)
        if not Package.query.first():
            db.session.add_all([
                Package(title="Goa Coastal Escape", destination="Goa", days=4, price=12999, description="Four days of beaches, heritage and sunset views.", image_url="https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=1200"),
                Package(title="Royal Jaipur Discovery", destination="Jaipur", days=3, price=9999, description="A short cultural break through Rajasthan's Pink City.", image_url="https://images.unsplash.com/photo-1599661046827-dacff0c0f09a?w=1200"),
                Package(title="Munnar Nature Retreat", destination="Munnar", days=5, price=15999, description="Tea estates, viewpoints and tranquil hill scenery.", image_url="https://images.unsplash.com/photo-1566837497312-7be4a2c6e7c5?w=1200"),
            ])
        db.session.commit()
        print("Database initialized and sample data added.")

    return app

app = create_app()
if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])
