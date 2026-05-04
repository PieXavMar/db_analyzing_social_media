from flask import Flask, render_template, request, redirect, url_for, flash
from db import fetch_all, fetch_one, execute, get_connection
from datetime import datetime

app = Flask(__name__)
app.secret_key = "replace-this-for-local-use"


def friendly_db_error(error):
    text = str(error)
    if "Duplicate entry" in text:
        return "That record already exists. Unique values such as project names, platform names, and username/platform pairs cannot be duplicated."
    if "Check constraint" in text or "CONSTRAINT" in text:
        return "One of the database rules was not satisfied. Check that numbers are non-negative and that the project end date is not earlier than the start date."
    if "foreign key constraint" in text:
        return "This action references another record that does not exist yet, or the record is still being used somewhere else."
    return f"Database error: {error}"

@app.errorhandler(FileNotFoundError)
def missing_config(error):
    return render_template("setup_error.html", message=str(error), detail=None), 500


def checkbox_value(name):
    return 1 if request.form.get(name) == "on" else 0

def empty_to_none(value):
    value = value.strip() if isinstance(value, str) else value
    return value if value != "" else None

def int_or_none(value):
    value = empty_to_none(value)
    return int(value) if value is not None else None

def get_platforms():
    return fetch_all("SELECT * FROM social_media_platform ORDER BY name")

def get_projects():
    return fetch_all("SELECT * FROM project ORDER BY name")

def get_posts():
    return fetch_all("""
        SELECT p.post_id, sm.name AS platform_name, p.username, p.posted_at,
               LEFT(p.text_content, 80) AS preview
        FROM post p
        JOIN social_media_platform sm ON sm.platform_id = p.platform_id
        ORDER BY p.posted_at DESC
    """)

@app.route("/")
def index():
    counts = {
        "platforms": fetch_one("SELECT COUNT(*) AS c FROM social_media_platform")["c"],
        "people": fetch_one("SELECT COUNT(*) AS c FROM person")["c"],
        "accounts": fetch_one("SELECT COUNT(*) AS c FROM social_media_account")["c"],
        "posts": fetch_one("SELECT COUNT(*) AS c FROM post")["c"],
        "projects": fetch_one("SELECT COUNT(*) AS c FROM project")["c"],
        "results": fetch_one("SELECT COUNT(*) AS c FROM analysis_result")["c"],
    }
    recent_posts = fetch_all("""
        SELECT p.post_id, sm.name AS platform_name, p.username, p.posted_at, LEFT(p.text_content, 120) AS preview
        FROM post p
        JOIN social_media_platform sm ON sm.platform_id = p.platform_id
        ORDER BY p.posted_at DESC
        LIMIT 5
    """)
    return render_template("index.html", counts=counts, recent_posts=recent_posts)

@app.route("/platforms", methods=["GET", "POST"])
def platforms():
    if request.method == "POST":
        name = request.form["name"].strip()
        if name:
            execute("INSERT IGNORE INTO social_media_platform(name) VALUES (%s)", (name,))
            flash("Platform saved.")
        return redirect(url_for("platforms"))
    return render_template("platforms.html", platforms=get_platforms())

@app.route("/people", methods=["GET", "POST"])
def people():
    if request.method == "POST":
        execute("""
            INSERT INTO person(first_name, last_name, country_of_birth, country_of_residence, age, gender)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            empty_to_none(request.form.get("first_name", "")),
            empty_to_none(request.form.get("last_name", "")),
            empty_to_none(request.form.get("country_of_birth", "")),
            empty_to_none(request.form.get("country_of_residence", "")),
            int_or_none(request.form.get("age", "")),
            empty_to_none(request.form.get("gender", "")),
        ))
        flash("Person saved.")
        return redirect(url_for("people"))

    people = fetch_all("SELECT * FROM person ORDER BY person_id DESC")
    return render_template("people.html", people=people)

@app.route("/accounts", methods=["GET", "POST"])
def accounts():
    if request.method == "POST":
        execute("""
            INSERT INTO social_media_account(
                platform_id, username, person_id, first_name, last_name,
                country_of_birth, country_of_residence, age, gender, verified
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                person_id = VALUES(person_id),
                first_name = VALUES(first_name),
                last_name = VALUES(last_name),
                country_of_birth = VALUES(country_of_birth),
                country_of_residence = VALUES(country_of_residence),
                age = VALUES(age),
                gender = VALUES(gender),
                verified = VALUES(verified)
        """, (
            int(request.form["platform_id"]),
            request.form["username"].strip(),
            int_or_none(request.form.get("person_id", "")),
            empty_to_none(request.form.get("first_name", "")),
            empty_to_none(request.form.get("last_name", "")),
            empty_to_none(request.form.get("country_of_birth", "")),
            empty_to_none(request.form.get("country_of_residence", "")),
            int_or_none(request.form.get("age", "")),
            empty_to_none(request.form.get("gender", "")),
            checkbox_value("verified"),
        ))
        flash("Account saved or updated.")
        return redirect(url_for("accounts"))

    people = fetch_all("SELECT person_id, first_name, last_name FROM person ORDER BY person_id DESC")
    accounts = fetch_all("""
        SELECT a.*, sm.name AS platform_name, p.first_name AS person_first, p.last_name AS person_last
        FROM social_media_account a
        JOIN social_media_platform sm ON sm.platform_id = a.platform_id
        LEFT JOIN person p ON p.person_id = a.person_id
        ORDER BY sm.name, a.username
    """)
    return render_template("accounts.html", platforms=get_platforms(), people=people, accounts=accounts)

@app.route("/projects", methods=["GET", "POST"])
def projects():
    if request.method == "POST":
        if request.form["end_date"] < request.form["start_date"]:
            flash("End date must be the same as or later than the start date.")
            return redirect(url_for("projects"))
        institute_name = request.form["institute_name"].strip()
        execute("INSERT IGNORE INTO institute(name) VALUES (%s)", (institute_name,))
        institute = fetch_one("SELECT institute_id FROM institute WHERE name=%s", (institute_name,))

        try:
            execute("""
                INSERT INTO project(name, manager_first_name, manager_last_name, institute_id, start_date, end_date)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                request.form["name"].strip(),
                request.form["manager_first_name"].strip(),
                request.form["manager_last_name"].strip(),
                institute["institute_id"],
                request.form["start_date"],
                request.form["end_date"],
            ))
            flash("Project / experiment saved.")
        except Exception as e:
            flash(f"Could not save project: {e}")
        return redirect(url_for("projects"))

    projects = fetch_all("""
        SELECT p.*, i.name AS institute_name
        FROM project p
        JOIN institute i ON i.institute_id = p.institute_id
        ORDER BY p.start_date DESC
    """)
    return render_template("projects.html", projects=projects)

@app.route("/fields", methods=["GET", "POST"])
def fields():
    if request.method == "POST":
        project_id = int(request.form["project_id"])
        raw_fields = request.form["field_names"].splitlines()
        for field in raw_fields:
            field = field.strip()
            if field:
                execute(
                    "INSERT IGNORE INTO project_field(project_id, field_name) VALUES (%s, %s)",
                    (project_id, field),
                )
        flash("Field(s) saved.")
        return redirect(url_for("fields"))

    fields = fetch_all("""
        SELECT pf.*, p.name AS project_name
        FROM project_field pf
        JOIN project p ON p.project_id = pf.project_id
        ORDER BY p.name, pf.field_name
    """)
    return render_template("fields.html", projects=get_projects(), fields=fields)

@app.route("/posts", methods=["GET", "POST"])
def posts():
    if request.method == "POST":
        posted_at = datetime.strptime(request.form["posted_at"], "%Y-%m-%dT%H:%M").strftime("%Y-%m-%d %H:%M:%S")
        platform_id = int(request.form["platform_id"])
        username = request.form["username"].strip()

        account_exists = fetch_one(
            "SELECT account_id FROM social_media_account WHERE platform_id=%s AND username=%s",
            (platform_id, username),
        )
        if not account_exists:
            execute("""
                INSERT INTO social_media_account(platform_id, username, verified)
                VALUES (%s, %s, 0)
            """, (platform_id, username))

        repost_id = int_or_none(request.form.get("repost_of_post_id", ""))
        if repost_id:
            repost = fetch_one("SELECT post_id FROM post WHERE post_id=%s", (repost_id,))
            if not repost:
                flash("The repost source ID does not exist. Save the original post first, then use its post ID.")
                return redirect(url_for("posts"))

        execute("""
            INSERT INTO post(
                platform_id, username, text_content, posted_at, city, state, country,
                likes, dislikes, has_multimedia, multimedia_url, repost_of_post_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                text_content = VALUES(text_content),
                city = VALUES(city),
                state = VALUES(state),
                country = VALUES(country),
                likes = VALUES(likes),
                dislikes = VALUES(dislikes),
                has_multimedia = VALUES(has_multimedia),
                multimedia_url = VALUES(multimedia_url),
                repost_of_post_id = VALUES(repost_of_post_id)
        """, (
            platform_id,
            username,
            request.form["text_content"],
            posted_at,
            empty_to_none(request.form.get("city", "")),
            empty_to_none(request.form.get("state", "")),
            empty_to_none(request.form.get("country", "")),
            int_or_none(request.form.get("likes", "")),
            int_or_none(request.form.get("dislikes", "")),
            checkbox_value("has_multimedia"),
            empty_to_none(request.form.get("multimedia_url", "")),
            repost_id,
        ))
        flash("Post saved. If the same platform/user/time already existed, it was updated instead of duplicated.")
        return redirect(url_for("posts"))

    return render_template("posts.html", platforms=get_platforms(), posts=get_posts())

@app.route("/project-posts", methods=["GET", "POST"])
def project_posts():
    if request.method == "POST":
        execute("""
            INSERT IGNORE INTO project_post(project_id, post_id)
            VALUES (%s, %s)
        """, (int(request.form["project_id"]), int(request.form["post_id"])))
        flash("Post associated with project.")
        return redirect(url_for("project_posts"))

    associations = fetch_all("""
        SELECT pp.project_id, pp.post_id, pr.name AS project_name,
               sm.name AS platform_name, po.username, po.posted_at, LEFT(po.text_content, 80) AS preview
        FROM project_post pp
        JOIN project pr ON pr.project_id = pp.project_id
        JOIN post po ON po.post_id = pp.post_id
        JOIN social_media_platform sm ON sm.platform_id = po.platform_id
        ORDER BY pr.name, po.posted_at DESC
    """)
    return render_template("project_posts.html", projects=get_projects(), posts=get_posts(), associations=associations)

@app.route("/analysis", methods=["GET", "POST"])
def analysis():
    selected_project_id = request.args.get("project_id") or request.form.get("project_id")
    selected_post_id = request.args.get("post_id") or request.form.get("post_id")

    if request.method == "POST" and selected_project_id and selected_post_id:
        fields = fetch_all(
            "SELECT * FROM project_field WHERE project_id=%s ORDER BY field_name",
            (int(selected_project_id),),
        )
        for field in fields:
            value = request.form.get(f"field_{field['field_id']}", "").strip()
            if value:
                execute("""
                    INSERT INTO analysis_result(project_id, post_id, field_id, value)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE value = VALUES(value)
                """, (int(selected_project_id), int(selected_post_id), field["field_id"], value))
        flash("Analysis result saved. Partial values are allowed.")
        return redirect(url_for("analysis", project_id=selected_project_id, post_id=selected_post_id))

    associated_posts = []
    fields = []
    current_values = {}
    if selected_project_id:
        associated_posts = fetch_all("""
            SELECT po.post_id, sm.name AS platform_name, po.username, po.posted_at, LEFT(po.text_content, 80) AS preview
            FROM project_post pp
            JOIN post po ON po.post_id = pp.post_id
            JOIN social_media_platform sm ON sm.platform_id = po.platform_id
            WHERE pp.project_id=%s
            ORDER BY po.posted_at DESC
        """, (int(selected_project_id),))
        fields = fetch_all(
            "SELECT * FROM project_field WHERE project_id=%s ORDER BY field_name",
            (int(selected_project_id),),
        )

    if selected_project_id and selected_post_id:
        existing = fetch_all("""
            SELECT field_id, value
            FROM analysis_result
            WHERE project_id=%s AND post_id=%s
        """, (int(selected_project_id), int(selected_post_id)))
        current_values = {row["field_id"]: row["value"] for row in existing}

    return render_template(
        "analysis.html",
        projects=get_projects(),
        selected_project_id=int(selected_project_id) if selected_project_id else None,
        selected_post_id=int(selected_post_id) if selected_post_id else None,
        associated_posts=associated_posts,
        fields=fields,
        current_values=current_values,
    )

@app.route("/query-posts", methods=["GET", "POST"])
def query_posts():
    results = []
    if request.method == "POST":
        conditions = []
        params = []

        if request.form.get("platform_id"):
            conditions.append("po.platform_id = %s")
            params.append(int(request.form["platform_id"]))

        if request.form.get("start_time"):
            conditions.append("po.posted_at >= %s")
            params.append(datetime.strptime(request.form["start_time"], "%Y-%m-%dT%H:%M").strftime("%Y-%m-%d %H:%M:%S"))

        if request.form.get("end_time"):
            conditions.append("po.posted_at <= %s")
            params.append(datetime.strptime(request.form["end_time"], "%Y-%m-%dT%H:%M").strftime("%Y-%m-%d %H:%M:%S"))

        if request.form.get("username"):
            if not request.form.get("username_platform_id"):
                flash("To search by username, choose the social media platform too, because usernames are only unique within a platform.")
                return redirect(url_for("query_posts"))
            conditions.append("po.username = %s AND po.platform_id = %s")
            params.append(request.form["username"].strip())
            params.append(int(request.form["username_platform_id"]))

        if request.form.get("poster_first_name"):
            conditions.append("(a.first_name = %s OR pe.first_name = %s)")
            params.extend([request.form["poster_first_name"].strip(), request.form["poster_first_name"].strip()])

        if request.form.get("poster_last_name"):
            conditions.append("(a.last_name = %s OR pe.last_name = %s)")
            params.extend([request.form["poster_last_name"].strip(), request.form["poster_last_name"].strip()])

        where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""

        results = fetch_all(f"""
            SELECT po.post_id, po.text_content, po.posted_at, sm.name AS platform_name, po.username,
                   GROUP_CONCAT(DISTINCT pr.name ORDER BY pr.name SEPARATOR ', ') AS project_names
            FROM post po
            JOIN social_media_platform sm ON sm.platform_id = po.platform_id
            JOIN social_media_account a ON a.platform_id = po.platform_id AND a.username = po.username
            LEFT JOIN person pe ON pe.person_id = a.person_id
            LEFT JOIN project_post pp ON pp.post_id = po.post_id
            LEFT JOIN project pr ON pr.project_id = pp.project_id
            {where_clause}
            GROUP BY po.post_id, po.text_content, po.posted_at, sm.name, po.username
            ORDER BY po.posted_at DESC
        """, tuple(params))

    return render_template("query_posts.html", platforms=get_platforms(), results=results)

@app.route("/query-project", methods=["GET", "POST"])
def query_project():
    project = None
    posts = []
    field_percentages = []
    selected_project_id = request.form.get("project_id") if request.method == "POST" else request.args.get("project_id")

    if selected_project_id:
        project = fetch_one("SELECT * FROM project WHERE project_id=%s", (int(selected_project_id),))
        if project:
            field_names = fetch_all(
                "SELECT field_id, field_name FROM project_field WHERE project_id=%s ORDER BY field_name",
                (project["project_id"],),
            )
            posts = fetch_all("""
                SELECT po.post_id, po.text_content, po.posted_at, sm.name AS platform_name, po.username
                FROM project_post pp
                JOIN post po ON po.post_id = pp.post_id
                JOIN social_media_platform sm ON sm.platform_id = po.platform_id
                WHERE pp.project_id=%s
                ORDER BY po.posted_at DESC
            """, (project["project_id"],))

            for post in posts:
                values = fetch_all("""
                    SELECT pf.field_name, ar.value
                    FROM analysis_result ar
                    JOIN project_field pf ON pf.field_id = ar.field_id
                    WHERE ar.project_id=%s AND ar.post_id=%s
                    ORDER BY pf.field_name
                """, (project["project_id"], post["post_id"]))
                post["results"] = values

            total_posts = len(posts)
            for field in field_names:
                filled = fetch_one("""
                    SELECT COUNT(*) AS c
                    FROM analysis_result
                    WHERE project_id=%s AND field_id=%s AND value IS NOT NULL AND value <> ''
                """, (project["project_id"], field["field_id"]))["c"]
                percentage = round((filled / total_posts) * 100, 2) if total_posts else 0
                field_percentages.append({
                    "field_name": field["field_name"],
                    "filled": filled,
                    "total": total_posts,
                    "percentage": percentage,
                })
        else:
            flash("No project found with that ID.")

    return render_template(
        "query_project.html",
        projects=get_projects(),
        selected_project_id=int(selected_project_id) if selected_project_id else None,
        project=project,
        posts=posts,
        field_percentages=field_percentages,
    )

if __name__ == "__main__":
    app.run(debug=True)
