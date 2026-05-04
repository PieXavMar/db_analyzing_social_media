# Social Media Text Database App

This is a demo-ready Flask + MySQL/MariaDB implementation for the social media text database project.

The application uses Flask for the local web GUI, MySQL or MariaDB for the database backend, PyMySQL for database access, and `config.json` for the database username, password, host, port, and database name. SQLite is not used.

## Features

### Data entry

- Enter social media platforms
- Enter people
- Link multiple social media accounts to the same person
- Enter or update social media posts
- Record optional post metadata such as location, likes, dislikes, multimedia, multimedia URL, and repost source
- Enter basic project / experiment information
- Define analysis fields for each project
- Associate posts with projects
- Enter partial analysis results

### Querying

- Query posts by social media platform
- Query posts between a time period
- Query posts by username and social media platform
- Query posts by poster first and/or last name
- Combine query criteria with AND logic
- Query a project / experiment and show all associated posts, entered analysis results, and field completion percentages

## Setup

### 1. Install MySQL or MariaDB

On Mac with Homebrew:

```bash
brew install mysql
brew services start mysql
```

Check that MySQL works:

```bash
mysql --version
```

If your local MySQL has no password, log in with:

```bash
mysql -u root
```

If your local MySQL has a password, use:

```bash
mysql -u root -p
```

### 2. Create the database and tables

From inside this project folder, if your MySQL root user has no password:

```bash
mysql -u root < schema.sql
```

If your MySQL root user has a password:

```bash
mysql -u root -p < schema.sql
```

### 3. Optional but recommended: load sample demo data

If your MySQL root user has no password:

```bash
mysql -u root social_media_analysis < seed.sql
```

If your MySQL root user has a password:

```bash
mysql -u root -p social_media_analysis < seed.sql
```

This gives you ready-made platforms, people, accounts, posts, projects, fields, partial results, and repost data for the professor demo.

### 4. Create your config file

```bash
cp config.example.json config.json
```

If you have no MySQL password, leave the password as an empty string:

```json
{
  "host": "localhost",
  "port": 3306,
  "user": "root",
  "password": "",
  "database": "social_media_analysis"
}
```

If you set a MySQL password, put it in the password field.

### 5. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 6. Run the app

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Suggested professor demo path

1. Open the dashboard and explain that the GUI talks to a local MySQL database.
2. Go to Platforms and show that social media names are stored uniquely.
3. Go to People and Accounts. Show that one real person can be linked to multiple accounts.
4. Go to Posts. Show that posts store text, timestamp, poster, media, optional location, likes, dislikes, multimedia, and repost information.
5. Go to Projects / Experiments. Show the project manager, institute, start date, and end date.
6. Go to Fields. Show that fields are unique within a project.
7. Go to Project Posts. Show that projects analyze selected posts instead of every post.
8. Go to Analysis. Enter or view partial results for one post.
9. Go to Query Posts. Search using an AND combination, such as platform plus time range.
10. Go to Query Project / Experiment. Pick a project and show field completion percentages.

## Demo notes

The app treats “project” and “experiment” as the same concept because the handout describes texts as being analyzed by projects, then later asks for querying an experiment. In this implementation, each project is the container for the analysis fields and analysis results.

Duplicate post storage is prevented by the rule that one user cannot post more than once on the same platform at the same exact minute. The database enforces this with a unique key on `platform_id, username, posted_at`. If the same post identity is entered again, the app updates the existing post instead of creating a duplicate.
# db_analyzing_social_media
# db_analyzing_social_media
