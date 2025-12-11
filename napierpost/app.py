# sikandar@napier.com
# sikandar

import os
import re
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

from config import Config
from models import db, User, Post, Comment

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "signin"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))


    def slugify(text):
        text = text.lower().strip()
        text = re.sub(r"[^\w\s-]", "", text)
        text = re.sub(r"[\s_-]+", "-", text)
        return text.strip("-")

    def unique_slug(title):
        base = slugify(title)
        slug = base
        i = 1
        while Post.query.filter_by(slug=slug).first():
            slug = f"{base}-{i}"
            i += 1
        return slug

    def allowed_image(filename):
        if "." not in filename:
            return False
        ext = filename.rsplit(".", 1)[1].lower()
        return ext in app.config["ALLOWED_IMAGE_EXTENSIONS"]


    @app.route("/")
    def index():
        posts = (
            Post.query
            .filter_by(status="published")
            .order_by(Post.created_at.desc())
            .limit(3)
            .all()
        )
        return render_template("index.html", posts=posts)


    @app.route("/signup", methods=["GET", "POST"])
    def signup():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")

            if not username or not email or not password:
                flash("Please fill in all required fields.", "danger")
                return redirect(url_for("signup"))

            if password != confirm:
                flash("Passwords do not match.", "danger")
                return redirect(url_for("signup"))

            if User.query.filter((User.username == username) | (User.email == email)).first():
                flash("That username or email already exists.", "danger")
                return redirect(url_for("signup"))

            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()

            flash("Account created. Please sign in.", "success")
            return redirect(url_for("signin"))

        return render_template("signup.html")


    @app.route("/signin", methods=["GET", "POST"])
    def signin():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            user = User.query.filter_by(email=email).first()
            if not user or not user.check_password(password):
                flash("Invalid email or password.", "danger")
                return redirect(url_for("signin"))

            if user.is_blocked:
                flash("Your account is blocked.", "danger")
                return redirect(url_for("signin"))

            login_user(user)
            flash("Signed in successfully.", "success")
            return redirect(url_for("index"))

        return render_template("signin.html")


    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "success")
        return redirect(url_for("index"))


    @app.route("/add_post", methods=["GET", "POST"])
    @login_required
    def add_post():
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            content = request.form.get("content", "").strip()
            category = request.form.get("category", "").strip()
            tags = request.form.get("tags", "").strip()
            publish_date = request.form.get("publish_date")
            action = request.form.get("action", "draft")

            if not title or not content or not category:
                flash("Title, content, and category are required.", "danger")
                return redirect(url_for("add_post"))

            slug = unique_slug(title)

            image_path = ""
            file = request.files.get("image")
            if file and file.filename:
                if not allowed_image(file.filename):
                    flash("Image type not supported.", "danger")
                    return redirect(url_for("add_post"))

                safe_name = secure_filename(file.filename)
                save_path = os.path.join(app.config["UPLOAD_FOLDER"], safe_name)
                file.save(save_path)
                image_path = f"images/uploads/{safe_name}"

            post = Post(
                user_id=current_user.id,
                title=title,
                slug=slug,
                content=content,
                category=category,
                tags=tags,
                image_path=image_path,
                updated_at=datetime.utcnow()
            )

            if action == "publish":
                post.status = "published"
                post.published_at = datetime.utcnow()
            else:
                post.status = "draft"

            if publish_date:
                try:
                    post.published_at = datetime.fromisoformat(publish_date)
                except ValueError:
                    pass

            db.session.add(post)
            db.session.commit()

            flash("Post saved.", "success")
            return redirect(url_for("dashboard"))

        return render_template("add_post.html")


    @app.route("/posts")
    def posts():
        title_q = request.args.get("title", "").strip()
        category_q = request.args.get("category", "").strip()
        date_q = request.args.get("date", "").strip()

        query = Post.query.filter_by(status="published")

        if title_q:
            query = query.filter(Post.title.ilike(f"%{title_q}%"))

        if category_q:
            query = query.filter_by(category=category_q)

        if date_q:
            try:
                d = datetime.fromisoformat(date_q).date()
                query = query.filter(Post.created_at >= datetime.combine(d, datetime.min.time()))
            except ValueError:
                pass

        posts_list = query.order_by(Post.created_at.desc()).all()
        return render_template("posts.html", posts=posts_list)


    @app.route("/post/<int:id>", methods=["GET", "POST"])
    def single_post(id):
        post = Post.query.get_or_404(id)

        if post.status != "published" and not (current_user.is_authenticated and current_user.is_admin):
            abort(404)

        if request.method == "POST":
            if not current_user.is_authenticated:
                flash("Please sign in to comment.", "warning")
                return redirect(url_for("signin"))

            body = request.form.get("comment", "").strip()
            if not body:
                flash("Comment cannot be empty.", "danger")
                return redirect(url_for("single_post", id=id))

            comment = Comment(post_id=post.id, user_id=current_user.id, body=body)
            db.session.add(comment)
            db.session.commit()

            flash("Comment added.", "success")
            return redirect(url_for("single_post", id=id))

        comments = (
            Comment.query
            .filter_by(post_id=post.id, status="visible")
            .order_by(Comment.created_at.desc())
            .all()
        )

        return render_template("single_post.html", post=post, comments=comments)


    @app.route("/dashboard")
    @login_required
    def dashboard():
        if current_user.is_admin:
            total_users = User.query.count()
            total_posts = Post.query.count()
            blocked_users = User.query.filter_by(status="blocked").count()
            blocked_posts = Post.query.filter_by(status="blocked").count()
            my_posts = Post.query.order_by(Post.created_at.desc()).all()

            return render_template(
                "dashboard.html",
                total_users=total_users,
                total_posts=total_posts,
                blocked_users=blocked_users,
                blocked_posts=blocked_posts,
                posts=my_posts
            )

        my_posts = (
            Post.query
            .filter_by(user_id=current_user.id)
            .order_by(Post.created_at.desc())
            .all()
        )

        return render_template(
            "dashboard.html",
            total_users=None,
            total_posts=None,
            blocked_users=None,
            blocked_posts=None,
            posts=my_posts
        )


    @app.route("/dashboard/delete/<int:post_id>", methods=["POST"])
    @login_required
    def delete_post(post_id):
        post = Post.query.get_or_404(post_id)

        if not current_user.is_admin and post.user_id != current_user.id:
            abort(403)

        db.session.delete(post)
        db.session.commit()
        flash("Post deleted.", "success")
        return redirect(url_for("dashboard"))


    @app.route("/dashboard/block_post/<int:post_id>", methods=["POST"])
    @login_required
    def block_post(post_id):
        if not current_user.is_admin:
            abort(403)

        post = Post.query.get_or_404(post_id)
        post.status = "blocked"
        post.updated_at = datetime.utcnow()
        db.session.commit()

        flash("Post blocked.", "warning")
        return redirect(url_for("dashboard"))


    @app.route("/dashboard/block_user/<int:user_id>", methods=["POST"])
    @login_required
    def block_user(user_id):
        if not current_user.is_admin:
            abort(403)

        user = User.query.get_or_404(user_id)
        if user.is_admin:
            flash("Admin accounts cannot be blocked here.", "danger")
            return redirect(url_for("dashboard"))

        user.status = "blocked"
        db.session.commit()

        flash("User blocked.", "warning")
        return redirect(url_for("dashboard"))


    @app.cli.command("init-db")
    def init_db():
        db.create_all()
        print("Database initialized.")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
